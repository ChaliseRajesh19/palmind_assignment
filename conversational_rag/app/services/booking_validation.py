from datetime import date, time
from email_validator import validate_email, EmailNotValidError

REQUIRED = ("candidate_name", "email", "interview_date", "interview_time")

def missing_fields(state: dict[str, str]) -> list[str]:
    missing = [field for field in REQUIRED if not state.get(field)]
    if state.get("email"):
        try:
            state["email"] = validate_email(state["email"], check_deliverability=False).normalized
        except EmailNotValidError:
            if "email" not in missing:
                missing.append("email")
    if state.get("interview_date"):
        try:
            parsed = date.fromisoformat(state["interview_date"])
            if parsed < date.today() and "interview_date" not in missing:
                missing.append("interview_date")
        except ValueError:
            if "interview_date" not in missing:
                missing.append("interview_date")
    if state.get("interview_time"):
        try:
            time.fromisoformat(state["interview_time"])
        except ValueError:
            if "interview_time" not in missing:
                missing.append("interview_time")
    return missing
