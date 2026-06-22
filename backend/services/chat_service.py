import json
import uuid
from collections.abc import Iterator

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from backend.models import User
from backend.rag.llm import generate_answer, stream_answer
from backend.rag.retriever import build_context, retrieve_relevant_chunks
from backend.repositories.chat_repository import ChatRepository
from backend.repositories.document_repository import DocumentRepository
from backend.schemas.chat import ChatQueryResponse, ChatSource


class ChatService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.chats = ChatRepository(db)
        self.documents = DocumentRepository(db)

    def query(
        self,
        user: User,
        question: str,
        session_id: uuid.UUID | None = None,
        document_ids: list[uuid.UUID] | None = None,
    ) -> ChatQueryResponse:
        session = self._get_or_create_session(user.id, question, session_id)
        retrieved, sources = self._retrieve(user, question, document_ids)
        context = build_context(retrieved)

        if not context.strip():
            answer = "I could not find this information in the uploaded documents."
        else:
            answer = generate_answer(context, question)

        self.chats.add_message(session.id, "user", question)
        assistant_message = self.chats.add_message(
            session.id,
            "assistant",
            answer,
            sources=[source.model_dump(mode="json") for source in sources],
        )

        return ChatQueryResponse(
            session_id=session.id,
            answer=answer,
            sources=sources,
            message=assistant_message,
        )

    def stream_query(
        self,
        user: User,
        question: str,
        session_id: uuid.UUID | None = None,
        document_ids: list[uuid.UUID] | None = None,
    ) -> Iterator[str]:
        session = self._get_or_create_session(user.id, question, session_id)
        retrieved, sources = self._retrieve(user, question, document_ids)
        context = build_context(retrieved)

        self.chats.add_message(session.id, "user", question)

        if not context.strip():
            answer = "I could not find this information in the uploaded documents."
            self.chats.add_message(
                session.id,
                "assistant",
                answer,
                sources=[source.model_dump(mode="json") for source in sources],
            )
            yield json.dumps({"type": "meta", "session_id": str(session.id), "sources": [s.model_dump(mode="json") for s in sources]})
            yield json.dumps({"type": "token", "content": answer})
            yield json.dumps({"type": "done"})
            return

        yield json.dumps({"type": "meta", "session_id": str(session.id), "sources": [s.model_dump(mode="json") for s in sources]})

        collected: list[str] = []
        for token in stream_answer(context, question):
            collected.append(token)
            yield json.dumps({"type": "token", "content": token})

        answer = "".join(collected)
        self.chats.add_message(
            session.id,
            "assistant",
            answer,
            sources=[source.model_dump(mode="json") for source in sources],
        )
        yield json.dumps({"type": "done"})

    def list_history(self, user: User, session_id: uuid.UUID | None = None):
        if session_id:
            session = self.chats.get_session(session_id, user.id)
            if session is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
            return self.chats.list_sessions(user.id), self.chats.get_messages(session.id)

        return self.chats.list_sessions(user.id), None

    def delete_session(self, user: User, session_id: uuid.UUID) -> None:
        session = self.chats.get_session(session_id, user.id)
        if session is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
        self.chats.delete_session(session)

    def _get_or_create_session(
        self,
        user_id: uuid.UUID,
        question: str,
        session_id: uuid.UUID | None,
    ):
        if session_id:
            session = self.chats.get_session(session_id, user_id)
            if session is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
            return session

        title = question.strip()[:60] or "New Chat"
        return self.chats.create_session(user_id, title=title)

    def _retrieve(
        self,
        user: User,
        question: str,
        document_ids: list[uuid.UUID] | None,
    ) -> tuple[list, list[ChatSource]]:
        ready_documents = self.documents.get_ready_documents(user.id, document_ids)
        if not ready_documents:
            return [], []

        chunks = self.documents.get_chunks_for_documents([doc.id for doc in ready_documents])
        retrieved = retrieve_relevant_chunks(question, ready_documents, chunks)
        sources = [
            ChatSource(
                document_id=item.document.id,
                document_name=item.document.original_filename,
                chunk_index=item.chunk.chunk_index,
                score=round(item.score, 4),
            )
            for item in retrieved
        ]
        return retrieved, sources
