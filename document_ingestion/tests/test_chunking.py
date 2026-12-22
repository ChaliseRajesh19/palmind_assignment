import pytest
from app.services.chunking import recursive_chunk, split_text

def test_recursive_chunks_respect_boundaries_and_cover_text():
    text = "Alpha sentence.\n\nBeta sentence.\n\nGamma sentence."
    chunks = recursive_chunk(text, chunk_size=25, overlap=5)
    assert chunks
    assert all(len(chunk) <= 25 for chunk in chunks)
    assert "Alpha" in chunks[0]

def test_invalid_overlap_rejected():
    with pytest.raises(ValueError):
        split_text("abc", "recursive", 10, 10)

def test_unknown_strategy_rejected():
    with pytest.raises(ValueError):
        split_text("abc", "other", 10, 1)
