from datetime import date, datetime, time as time_type, timezone
from uuid import uuid4
from sqlalchemy import Date, DateTime, String, Time
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class InterviewBooking(Base):
    __tablename__ = "interview_bookings"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    session_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    candidate_name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    interview_date: Mapped[date] = mapped_column(Date, nullable=False)
    interview_time: Mapped[time_type] = mapped_column(Time, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="collected", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
