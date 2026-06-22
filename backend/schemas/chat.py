import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChatSource(BaseModel):
    document_id: uuid.UUID
    document_name: str
    chunk_index: int
    score: float


class ChatQueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    session_id: uuid.UUID | None = None
    document_ids: list[uuid.UUID] | None = None
    stream: bool = False


class ChatMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    role: str
    content: str
    sources: list[ChatSource] | None
    created_at: datetime


class ChatSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


class ChatQueryResponse(BaseModel):
    session_id: uuid.UUID
    answer: str
    sources: list[ChatSource]
    message: ChatMessageResponse


class ChatHistoryResponse(BaseModel):
    sessions: list[ChatSessionResponse]
    messages: list[ChatMessageResponse] | None = None
