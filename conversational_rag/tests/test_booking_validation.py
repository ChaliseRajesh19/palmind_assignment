from app.services.booking_validation import missing_fields

def test_missing_fields_lists_all_required():
    assert set(missing_fields({})) == {"candidate_name", "email", "interview_date", "interview_time"}

def test_valid_fields_have_no_missing():
    state = {"candidate_name": "Rajesh", "email": "rajesh@example.com",
             "interview_date": "2099-01-01", "interview_time": "14:30"}
    assert missing_fields(state) == []

def test_invalid_email_is_missing():
    state = {"candidate_name": "Rajesh", "email": "bad-email",
             "interview_date": "2099-01-01", "interview_time": "14:30"}
    assert "email" in missing_fields(state)
