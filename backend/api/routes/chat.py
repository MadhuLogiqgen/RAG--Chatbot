import uuid

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from backend.auth.dependencies import get_current_user
from backend.database.session import get_db
from backend.models import User
from backend.schemas.auth import MessageResponse
from backend.schemas.chat import ChatHistoryResponse, ChatQueryRequest, ChatQueryResponse
from backend.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/query")
def chat_query(
    payload: ChatQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = ChatService(db)
    if payload.stream:
        stream = service.stream_query(
            current_user,
            payload.question,
            payload.session_id,
            payload.document_ids,
        )
        return StreamingResponse(stream, media_type="text/event-stream")

    return service.query(
        current_user,
        payload.question,
        payload.session_id,
        payload.document_ids,
    )


@router.get("/history", response_model=ChatHistoryResponse)
def chat_history(
    session_id: uuid.UUID | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChatHistoryResponse:
    sessions, messages = ChatService(db).list_history(current_user, session_id)
    return ChatHistoryResponse(sessions=sessions, messages=messages)


@router.delete("/history/{session_id}", response_model=MessageResponse)
def delete_chat_session(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    ChatService(db).delete_session(current_user, session_id)
    return MessageResponse(message="Chat session deleted successfully")
