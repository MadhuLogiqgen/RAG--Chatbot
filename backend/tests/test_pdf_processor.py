from backend.workers.pdf_processor import chunk_text, clean_text


def test_clean_text_normalizes_whitespace() -> None:
    assert clean_text("hello   world\n\nfoo") == "hello world foo"


def test_chunk_text_respects_overlap() -> None:
    text = "a" * 2500
    chunks = chunk_text(text, chunk_size=1000, overlap=200)
    assert len(chunks) >= 2
    assert all(len(chunk) <= 1000 for chunk in chunks)
