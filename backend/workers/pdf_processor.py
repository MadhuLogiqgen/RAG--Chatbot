import re
import uuid
from pathlib import Path

from pypdf import PdfReader

from backend.config import get_settings

settings = get_settings()


def clean_text(text: str) -> str:
    text = text.replace("\x00", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_text_from_pdf(file_path: Path) -> tuple[str, int]:
    reader = PdfReader(str(file_path))
    pages = [page.extract_text() or "" for page in reader.pages]
    combined = clean_text(" ".join(pages))
    return combined, len(reader.pages)


def chunk_text(text: str, chunk_size: int | None = None, overlap: int | None = None) -> list[str]:
    size = chunk_size or settings.chunk_size
    step = size - (overlap or settings.chunk_overlap)
    if step <= 0:
        raise ValueError("Chunk overlap must be smaller than chunk size")

    chunks: list[str] = []
    start = 0
    while start < len(text):
        chunk = text[start : start + size].strip()
        if chunk:
            chunks.append(chunk)
        if start + size >= len(text):
            break
        start += step
    return chunks


def save_upload_file(content: bytes, user_id: uuid.UUID, document_id: uuid.UUID) -> Path:
    upload_root = Path(settings.upload_dir) / str(user_id)
    upload_root.mkdir(parents=True, exist_ok=True)
    destination = upload_root / f"{document_id}.pdf"
    destination.write_bytes(content)
    return destination
