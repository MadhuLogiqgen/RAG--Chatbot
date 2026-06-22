import uuid

from backend.models import Document, DocumentChunk, DocumentStatus
from backend.rag.retriever import retrieve_relevant_chunks


def test_keyword_retrieval_without_embeddings() -> None:
    document = Document(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        filename="test.pdf",
        original_filename="Biology Notes.pdf",
        file_path="/tmp/test.pdf",
        file_size=100,
        status=DocumentStatus.READY,
    )
    chunks = [
        DocumentChunk(
            id=uuid.uuid4(),
            document_id=document.id,
            content="Photosynthesis converts light energy into chemical energy.",
            chunk_index=0,
            embedding=None,
        ),
        DocumentChunk(
            id=uuid.uuid4(),
            document_id=document.id,
            content="The mitochondria is the powerhouse of the cell.",
            chunk_index=1,
            embedding=None,
        ),
    ]

    results = retrieve_relevant_chunks("What is photosynthesis?", [document], chunks)
    assert results
    assert "Photosynthesis" in results[0].chunk.content
