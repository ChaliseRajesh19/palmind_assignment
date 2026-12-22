from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.db.models import Document
from app.db.session import Base, engine, get_db
from app.schemas.documents import DocumentResponse, IngestResponse
from app.services.chunking import split_text
from app.services.embeddings import embed_texts
from app.services.extraction import ExtractionError, extract_text
from app.services.vector_store import QdrantStore

router = APIRouter()
settings = get_settings()
Base.metadata.create_all(bind=engine)

@router.post("/api/v1/documents/ingest", response_model=IngestResponse, status_code=201)
async def ingest_document(
    file: UploadFile = File(...),
    strategy: str = Query("recursive", pattern="^(recursive|token)$"),
    chunk_size: int = Query(settings.default_chunk_size, ge=50, le=10000),
    chunk_overlap: int = Query(settings.default_chunk_overlap, ge=0, le=2000),
    db: Session = Depends(get_db),
) -> IngestResponse:
    if chunk_overlap >= chunk_size:
        raise HTTPException(status_code=422, detail="chunk_overlap must be smaller than chunk_size")
    filename = file.filename or "upload"
    if not filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(status_code=415, detail="Only PDF and TXT files are supported")
    raw = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(raw) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.max_upload_mb} MB limit")
    try:
        text = extract_text(filename, file.content_type or "", raw)
        chunks = split_text(text, strategy, chunk_size, chunk_overlap)
        vectors = embed_texts(chunks)
        store = QdrantStore()
        store.ensure_collection(settings.embedding_dimension)
        document_id = str(uuid4())
        store.upsert_chunks(document_id, filename, chunks, vectors)
        record = Document(
            id=document_id, filename=filename, content_type=file.content_type or "application/octet-stream",
            number_of_chunks=len(chunks), chunking_strategy=strategy, uploaded_at=datetime.now(timezone.utc),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return IngestResponse(document_id=record.id, filename=record.filename, number_of_chunks=record.number_of_chunks,
                              chunking_strategy=record.chunking_strategy, uploaded_at=record.uploaded_at)
    except ExtractionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=502, detail="Ingestion failed due to a storage or embedding service error") from exc
    finally:
        await file.close()

@router.get("/api/v1/documents/{document_id}", response_model=DocumentResponse)
def get_document(document_id: str, db: Session = Depends(get_db)) -> DocumentResponse:
    record = db.get(Document, document_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentResponse.model_validate(record)

@router.delete("/api/v1/documents/{document_id}", status_code=204)
def delete_document(document_id: str, db: Session = Depends(get_db)) -> None:
    record = db.get(Document, document_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        QdrantStore().delete_document(document_id)
        db.delete(record)
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=502, detail="Could not delete document from storage") from exc
