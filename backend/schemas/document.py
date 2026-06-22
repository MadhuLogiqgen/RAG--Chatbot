import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from backend.models import DocumentStatus


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    filename: str
    original_filename: str
    file_size: int
    status: DocumentStatus
    page_count: int | None
    created_at: datetime
    updated_at: datetime


class DocumentRenameRequest(BaseModel):
    original_filename: str = Field(min_length=1, max_length=255)


class MessageResponse(BaseModel):
    message: str
