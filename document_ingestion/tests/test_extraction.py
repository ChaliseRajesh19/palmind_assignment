import pytest
from app.services.extraction import ExtractionError, extract_text

def test_txt_extraction():
    assert extract_text("note.txt", "text/plain", b"hello world") == "hello world"

def test_empty_txt_rejected():
    with pytest.raises(ExtractionError):
        extract_text("empty.txt", "text/plain", b"  ")
