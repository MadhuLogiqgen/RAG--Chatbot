import math
import re
from dataclasses import dataclass

from backend.config import get_settings
from backend.models import Document, DocumentChunk
from backend.rag.embeddings import embed_query


@dataclass
class RetrievedChunk:
    chunk: DocumentChunk
    document: Document
    score: float


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def _keyword_score(query: str, content: str) -> float:
    terms = [term for term in re.findall(r"\w+", query.lower()) if len(term) > 2]
    if not terms:
        return 0.0
    content_lower = content.lower()
    hits = sum(1 for term in terms if term in content_lower)
    return hits / len(terms)


def retrieve_relevant_chunks(
    question: str,
    documents: list[Document],
    chunks: list[DocumentChunk],
) -> list[RetrievedChunk]:
    settings = get_settings()
    document_map = {document.id: document for document in documents}
    query_embedding = embed_query(question)

    scored: list[RetrievedChunk] = []
    for chunk in chunks:
        document = document_map.get(chunk.document_id)
        if document is None:
            continue

        if query_embedding and chunk.embedding:
            score = _cosine_similarity(query_embedding, chunk.embedding)
        else:
            score = _keyword_score(question, chunk.content)

        scored.append(RetrievedChunk(chunk=chunk, document=document, score=score))

    scored.sort(key=lambda item: item.score, reverse=True)
    return scored[: settings.rag_top_k]


def build_context(retrieved: list[RetrievedChunk]) -> str:
    if not retrieved:
        return ""

    sections: list[str] = []
    for index, item in enumerate(retrieved, start=1):
        sections.append(
            f"[Source {index}] Document: {item.document.original_filename}\n{item.chunk.content}"
        )
    return "\n\n".join(sections)
