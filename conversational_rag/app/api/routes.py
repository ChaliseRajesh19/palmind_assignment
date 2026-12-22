from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.models import InterviewBooking
from app.db.session import Base, engine, get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.booking import BookingService
from app.services.embeddings import embed_query
from app.services.memory import ConversationMemory
from app.services.rag import RAGAnswerer
from app.services.retrieval import Retriever

router = APIRouter()
Base.metadata.create_all(bind=engine)

def _missing_prompt(missing: list[str]) -> str:
    labels = {"candidate_name": "your full name", "email": "a valid email address",
              "interview_date": "your preferred interview date (YYYY-MM-DD)", "interview_time": "your preferred interview time (HH:MM, 24-hour)"}
    return "To collect the interview request, please provide " + ", ".join(labels[item] for item in missing) + "."

@router.post("/api/v1/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    memory = ConversationMemory()
    history = memory.history(request.session_id)
    booking_status: str | None = None
    message_lower = request.message.lower()
    booking_intent = any(term in message_lower for term in ("interview", "schedule", "book an", "booking"))
    state = memory.get_booking_state(request.session_id)

    if booking_intent or state:
        try:
            booking_service = BookingService()
            state = booking_service.extract(request.message, state)
            memory.set_booking_state(request.session_id, state)
            missing = booking_service.missing_fields(state)
            if missing:
                answer = _missing_prompt(missing)
                booking_status = "collecting"
            else:
                booking = booking_service.persist(request.session_id, state, db)
                memory.clear_booking_state(request.session_id)
                answer = (f"Your interview request details have been saved (booking ID: {booking.id}). "
                          "No calendar event has been created.")
                booking_status = "collected"
            memory.append_turn(request.session_id, request.message, answer)
            return ChatResponse(session_id=request.session_id, answer=answer, booking_status=booking_status)
        except Exception as exc:
            db.rollback()
            raise HTTPException(status_code=502, detail="Interview details could not be processed or saved") from exc

    try:
        vector = embed_query(request.message)
        chunks = Retriever().retrieve(vector)
        answer = RAGAnswerer().answer(request.message, history, chunks)
        memory.append_turn(request.session_id, request.message, answer)
        return ChatResponse(session_id=request.session_id, answer=answer)
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Chat processing failed due to an upstream service error") from exc
