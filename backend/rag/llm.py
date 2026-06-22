from collections.abc import Iterator

from backend.config import get_settings
from backend.rag.prompts import RAG_SYSTEM_PROMPT, RAG_USER_PROMPT


def _build_messages(context: str, question: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": RAG_SYSTEM_PROMPT.format(context=context)},
        {"role": "user", "content": RAG_USER_PROMPT.format(question=question)},
    ]


def generate_answer(context: str, question: str) -> str:
    settings = get_settings()
    messages = _build_messages(context, question)

    if settings.llm_provider == "groq" and settings.groq_api_key:
        from groq import Groq

        client = Groq(api_key=settings.groq_api_key)
        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    if settings.llm_provider == "openrouter" and settings.openrouter_api_key:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openrouter_api_key, base_url="https://openrouter.ai/api/v1")
        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    if settings.openai_api_key:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    if not context.strip():
        return "I could not find this information in the uploaded documents."

    return (
        "LLM provider is not configured. Here is the most relevant context from your documents:\n\n"
        + context
    )


def stream_answer(context: str, question: str) -> Iterator[str]:
    settings = get_settings()
    messages = _build_messages(context, question)

    if settings.llm_provider == "groq" and settings.groq_api_key:
        from groq import Groq

        client = Groq(api_key=settings.groq_api_key)
        stream = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=0.2,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
        return

    if settings.llm_provider == "openrouter" and settings.openrouter_api_key:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openrouter_api_key, base_url="https://openrouter.ai/api/v1")
        stream = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=0.2,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
        return

    if settings.openai_api_key:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)
        stream = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=0.2,
            stream=True,
        )
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
        return

    yield generate_answer(context, question)
