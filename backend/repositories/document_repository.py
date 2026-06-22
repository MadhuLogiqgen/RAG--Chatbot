import uuid
from pathlib import Path

from sqlalchemy.orm import Session

from backend.models import Document, DocumentChunk, DocumentStatus


class DocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        user_id: uuid.UUID,
        filename: str,
        original_filename: str,
        file_path: str,
        file_size: int,
    ) -> Document:
        document = Document(
            user_id=user_id,
            filename=filename,
            original_filename=original_filename,
            file_path=file_path,
            file_size=file_size,
            status=DocumentStatus.PENDING,
        )
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        return document

    def get_by_id(self, document_id: uuid.UUID, user_id: uuid.UUID) -> Document | None:
        return (
            self.db.query(Document)
            .filter(Document.id == document_id, Document.user_id == user_id)
            .first()
        )

    def list_for_user(self, user_id: uuid.UUID) -> list[Document]:
        return (
            self.db.query(Document)
            .filter(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
            .all()
        )

    def update_status(
        self,
        document: Document,
        status: DocumentStatus,
        page_count: int | None = None,
    ) -> Document:
        document.status = status
        if page_count is not None:
            document.page_count = page_count
        self.db.commit()
        self.db.refresh(document)
        return document

    def rename(self, document: Document, original_filename: str) -> Document:
        document.original_filename = original_filename
        self.db.commit()
        self.db.refresh(document)
        return document

    def delete(self, document: Document) -> None:
        self.db.delete(document)
        self.db.commit()

    def add_chunks(self, document_id: uuid.UUID, chunks: list[tuple[int, str, list[float] | None]]) -> None:
        for index, content, embedding in chunks:
            self.db.add(
                DocumentChunk(
                    document_id=document_id,
                    chunk_index=index,
                    content=content,
                    embedding=embedding,
                )
            )
        self.db.commit()

    def get_ready_documents(self, user_id: uuid.UUID, document_ids: list[uuid.UUID] | None = None) -> list[Document]:
        query = self.db.query(Document).filter(
            Document.user_id == user_id,
            Document.status == DocumentStatus.READY,
        )
        if document_ids:
            query = query.filter(Document.id.in_(document_ids))
        return query.all()

    def get_chunks_for_documents(self, document_ids: list[uuid.UUID]) -> list[DocumentChunk]:
        if not document_ids:
            return []
        return (
            self.db.query(DocumentChunk)
            .filter(DocumentChunk.document_id.in_(document_ids))
            .order_by(DocumentChunk.document_id, DocumentChunk.chunk_index)
            .all()
        )

    def delete_file_if_exists(self, file_path: str) -> None:
        path = Path(file_path)
        if path.exists():
            path.unlink()
