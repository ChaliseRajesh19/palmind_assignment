from fastapi import FastAPI
from app.api.routes import router
from app.core.config import get_settings

settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.0.0", description="Standalone conversational RAG and interview booking API")
app.include_router(router)

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
