import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from backend.models import Document, DocumentStatus, User
from backend.rag.embeddings import embed_texts
from backend.repositories.document_repository import DocumentRepository
from backend.workers.pdf_processor import chunk_text, extract_text_from_pdf, save_upload_file


class DocumentService:
    ALLOWED_CONTENT_TYPES = {"application/pdf"}

    def __init__(self, db: Session) -> None:
        self.db = db
        self.documents = DocumentRepository(db)

    def upload(self, user: User, file: UploadFile) -> Document:
        if file.content_type not in self.ALLOWED_CONTENT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are supported",
            )

        content = file.file.read()
        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file")

        from backend.config import get_settings

        settings = get_settings()
        if len(content) > settings.max_upload_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File exceeds {settings.max_upload_size_mb}MB limit",
            )

        original_filename = file.filename or "document.pdf"
        document = self.documents.create(
            user_id=user.id,
            filename=f"{uuid.uuid4()}.pdf",
            original_filename=original_filename,
            file_path="",
            file_size=len(content),
        )

        try:
            file_path = save_upload_file(content, user.id, document.id)
            document.file_path = str(file_path)
            self.db.commit()
            self.db.refresh(document)

            self.documents.update_status(document, DocumentStatus.PROCESSING)
            self._process_document(document)
            return document
        except Exception as exc:
            self.documents.update_status(document, DocumentStatus.FAILED)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to process PDF",
            ) from exc

    def _process_document(self, document: Document) -> None:
        text, page_count = extract_text_from_pdf(Path(document.file_path))
        if not text:
            raise ValueError("No extractable text found in PDF")

        chunks = chunk_text(text)
        embeddings = embed_texts(chunks)
        chunk_rows = [
            (index, chunk, embeddings[index] if embeddings else None)
            for index, chunk in enumerate(chunks)
        ]
        self.documents.add_chunks(document.id, chunk_rows)
        self.documents.update_status(document, DocumentStatus.READY, page_count=page_count)

    def list_documents(self, user: User) -> list[Document]:
        return self.documents.list_for_user(user.id)

    def rename(self, user: User, document_id: uuid.UUID, original_filename: str) -> Document:
        document = self._get_owned_document(user.id, document_id)
        return self.documents.rename(document, original_filename)

    def delete(self, user: User, document_id: uuid.UUID) -> None:
        document = self._get_owned_document(user.id, document_id)
        self.documents.delete_file_if_exists(document.file_path)
        self.documents.delete(document)

    def _get_owned_document(self, user_id: uuid.UUID, document_id: uuid.UUID) -> Document:
        document = self.documents.get_by_id(document_id, user_id)
        if document is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
        return document
