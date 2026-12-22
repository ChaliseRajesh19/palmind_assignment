# PalmMind Part 2 — Conversational RAG API

A separate FastAPI application for chat over an existing Qdrant collection, Redis-backed session memory, and SQL interview-request persistence. It intentionally contains no upload/ingestion feature and does not import Part 1 modules.

## Architecture
- RAG: message → embed query → Qdrant top-k → threshold filtering → context/history prompt → OpenAI chat completion.
- Memory: Redis stores bounded conversation history and temporary booking fields with expiration.
- Booking: LLM extracts fields from natural-language turns; deterministic validation checks email/date/time; SQL persists only complete valid records. This records a request only, not a calendar event.

## Services
Run Qdrant (existing `palmind_documents` collection), Redis, PostgreSQL, and provide an OpenAI API key. The collection must contain payload keys `text`, `filename`, `document_id`, `chunk_index` and vectors produced by the shared embedding model.

## Setup
Python 3.11+ recommended:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Set credentials/URLs and create PostgreSQL database `palmind_bookings`. Defaults match Part 1: `sentence-transformers/all-MiniLM-L6-v2`, dimension 384, collection `palmind_documents`.

Run:
```bash
uvicorn app.main:app --reload
```
Docs at `http://localhost:8000/docs`.

## API
- `GET /health`
- `POST /api/v1/chat`

Request:
```json
{"session_id":"candidate-001","message":"I want to schedule an interview."}
```
Follow-up:
```json
{"session_id":"candidate-001","message":"My name is Rajesh and my email is rajesh@example.com."}
```
The assistant asks for remaining date/time (and other missing or invalid fields). Example RAG request:
```json
{"session_id":"candidate-001","message":"What does the document say about the topic?"}
```

## Separate apps, shared collection
Part 1 creates/writes the collection. Part 2 independently points to the same Qdrant URL/collection and embeds queries with the exact same model and dimension. There is no Python import or service-to-service dependency between them; they share only a storage contract and configuration convention.

## Interview considerations
- Embedding model/dimension must match; collection setup validates dimensions in Part 1.
- RAG is manual: retrieve, filter by relevance, construct prompt, call LLM.
- Redis TTL and history cap limit stored context.
- The database is the source of truth for completed booking records; Redis state is temporary.
- Cross-store writes are not distributed transactions. Production systems could add retry/outbox and idempotency.
- Date/time are parsed and validated; user timezone is not modeled in this starter assignment. Clarify timezone if the hiring task expects it.
- Intent detection is intentionally simple lexical matching; improve with an intent classifier or LLM intent routing for production.

## Tests
```bash
pytest -q
```
Tests exercise Pydantic request validation and booking field validation. They are unit tests and do not claim Redis/Qdrant/PostgreSQL/OpenAI integration testing.
