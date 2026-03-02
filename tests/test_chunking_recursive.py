from src.indexing.chunking_recursive import chunk_text


def test_chunk_text_splits_long_text():
    text = ("mot " * 120).strip()

    chunks = chunk_text(text, chunk_size=80, chunk_overlap=20)

    assert len(chunks) > 1
    assert all(len(c) <= 80 for c in chunks)


def test_chunk_text_keeps_short_text_as_single_chunk():
    text = "Ceci est un petit texte."

    chunks = chunk_text(text, chunk_size=200, chunk_overlap=20)

    assert chunks == [text]
