from io import BytesIO
import fitz

class ExtractionError(ValueError):
    """Raised when a supported document cannot be parsed or has no text."""

def extract_text(filename: str, content_type: str, raw: bytes) -> str:
    suffix = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if suffix == "txt" or content_type == "text/plain":
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ExtractionError("TXT file must be UTF-8 encoded.") from exc
    elif suffix == "pdf" or content_type == "application/pdf":
        try:
            with fitz.open(stream=BytesIO(raw), filetype="pdf") as document:
                text = "\n".join(page.get_text("text") for page in document)
        except Exception as exc:
            raise ExtractionError("PDF is unreadable or malformed.") from exc
    else:
        raise ExtractionError("Only PDF and TXT files are supported.")
    cleaned = text.strip()
    if not cleaned:
        raise ExtractionError("The document contains no extractable text.")
    return cleaned
