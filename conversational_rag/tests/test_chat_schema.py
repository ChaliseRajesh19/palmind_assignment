import pytest
from pydantic import ValidationError
from app.schemas.chat import ChatRequest

def test_chat_request_valid():
    request = ChatRequest(session_id="candidate-001", message="Hello")
    assert request.session_id == "candidate-001"

def test_empty_message_rejected():
    with pytest.raises(ValidationError):
        ChatRequest(session_id="candidate-001", message="")
