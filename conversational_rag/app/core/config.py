from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "PalmMind Conversational RAG API"
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str | None = None
    qdrant_collection: str = "palmind_documents"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    redis_url: str = "redis://localhost:6379/0"
    redis_ttl_seconds: int = 86400
    history_limit: int = 12
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/palmind_bookings"
    openai_api_key: str
    llm_model: str = "gpt-4o-mini"
    retrieval_top_k: int = 5
    relevance_score_threshold: float = 0.25
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

@lru_cache
def get_settings() -> Settings:
    return Settings()
