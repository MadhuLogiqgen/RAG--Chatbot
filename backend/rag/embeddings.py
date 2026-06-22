from backend.config import get_settings


def embed_texts(texts: list[str]) -> list[list[float]] | None:
    settings = get_settings()
    if not settings.openai_api_key or not texts:
        return None

    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    response = client.embeddings.create(model=settings.embedding_model, input=texts)
    return [item.embedding for item in response.data]


def embed_query(text: str) -> list[float] | None:
    embeddings = embed_texts([text])
    return embeddings[0] if embeddings else None
