import json
from datetime import date, time
from openai import OpenAI
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.models import InterviewBooking
from app.services.booking_validation import REQUIRED, missing_fields

class BookingService:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.llm_model

    def extract(self, message: str, prior: dict[str, str]) -> dict[str, str]:
        prompt = (
            "Extract interview booking fields from this user message. Use prior fields when not contradicted. "
            "Return ONLY JSON object with keys candidate_name,email,interview_date (YYYY-MM-DD), "
            "interview_time (24-hour HH:MM). Use empty string for unknown. Do not invent values.\n"
            f"Prior fields: {json.dumps(prior)}\nMessage: {message}"
        )
        response = self.client.chat.completions.create(
            model=self.model, temperature=0,
            messages=[{"role": "system", "content": "You extract structured booking details accurately."},
                      {"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content or "{}"
        try:
            extracted = json.loads(raw)
        except json.JSONDecodeError:
            return prior.copy()
        merged = prior.copy()
        for field in REQUIRED:
            value = extracted.get(field)
            if isinstance(value, str) and value.strip():
                merged[field] = value.strip()
        return merged

    def missing_fields(self, state: dict[str, str]) -> list[str]:
        return missing_fields(state)

    def persist(self, session_id: str, state: dict[str, str], db: Session) -> InterviewBooking:
        missing = self.missing_fields(state)
        if missing:
            raise ValueError(f"Booking fields invalid or missing: {', '.join(missing)}")
        booking = InterviewBooking(
            session_id=session_id, candidate_name=state["candidate_name"], email=state["email"],
            interview_date=date.fromisoformat(state["interview_date"]),
            interview_time=time.fromisoformat(state["interview_time"]), status="collected",
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking
