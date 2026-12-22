# PalmMind Part 1 — Document Ingestion API

Standalone FastAPI service that extracts PDF/TXT text, chunks it, embeds it, stores chunk payloads in Qdrant, and stores document metadata in PostgreSQL. It does not contain a frontend.

## Architecture
`Upload → extraction → selectable chunking → Sentence Transformers embeddings → Qdrant`
Metadata is persisted separately in SQLAlchemy/PostgreSQL.

## Requirements and setup
Python 3.11+ recommended. Start PostgreSQL and Qdrant (Qdrant's local default is port 6333).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```
Edit `.env` to match service credentials. PostgreSQL database `palmind_ingestion` must exist. Qdrant collection is created automatically after dimension validation. The embedding model downloads on first use.

Run:
```bash
uvicorn app.main:app --reload
```
Open `http://localhost:8000/docs` for interactive OpenAPI docs.

## API
- `GET /health`
- `POST /api/v1/documents/ingest` multipart `file`; query parameters `strategy=recursive|token`, `chunk_size` (default 800), `chunk_overlap` (default 120)
- `GET /api/v1/documents/{document_id}`
- `DELETE /api/v1/documents/{document_id}`

Example:
```bash
curl -X POST 'http://localhost:8000/api/v1/documents/ingest?strategy=recursive&chunk_size=800&chunk_overlap=120' \
  -F 'file=@sample.pdf'
```
Response example:
```json
{"document_id":"<uuid>","filename":"sample.pdf","number_of_chunks":12,"chunking_strategy":"recursive","uploaded_at":"2026-12-22T12:00:00Z"}
```

## Design notes
- Recursive chunking uses character windows and prefers paragraph/newline/sentence/space separators.
- Token chunking uses `cl100k_base` via tiktoken. Chunk size and overlap are measured in tokens for this strategy.
- `all-MiniLM-L6-v2` emits 384-dimensional vectors. Both RAG projects use collection `palmind_documents` and the same model/dimension defaults.
- SQL and Qdrant are separate systems; the API performs the vector write before metadata commit. For production-grade atomicity, add an outbox/reconciliation process.
- Upload size is bounded; parser, validation, and service errors are mapped to HTTP responses.

## Tests
```bash
pytest -q
```
Tests cover chunking validation and TXT extraction. They are unit tests; PostgreSQL/Qdrant integration is not assumed.
