from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class IngestResponse(BaseModel):
    document_id: str
    filename: str
    number_of_chunks: int
    chunking_strategy: str
    uploaded_at: datetime

class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    filename: str
    content_type: str
    number_of_chunks: int
    chunking_strategy: str
    uploaded_at: datetime

class IngestOptions(BaseModel):
    strategy: str = Field(default="recursive", pattern="^(recursive|token)$")
    chunk_size: int = Field(default=800, ge=50, le=10000)
    chunk_overlap: int = Field(default=120, ge=0, le=2000)
