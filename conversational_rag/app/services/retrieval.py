from qdrant_client import QdrantClient
from app.core.config import get_settings

class RetrievedChunk:
    def __init__(self, text: str, filename: str, score: float) -> None:
        self.text = text
        self.filename = filename
        self.score = score

class Retriever:
    def __init__(self) -> None:
        settings = get_settings()
        self.client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
        self.collection = settings.qdrant_collection
        self.top_k = settings.retrieval_top_k
        self.threshold = settings.relevance_score_threshold

    def retrieve(self, vector: list[float]) -> list[RetrievedChunk]:
        results = self.client.query_points(
            collection_name=self.collection, query=vector, limit=self.top_k, with_payload=True
        ).points
        chunks: list[RetrievedChunk] = []
        for point in results:
            payload = point.payload or {}
            score = float(point.score or 0)
            text = payload.get("text")
            if isinstance(text, str) and text.strip() and score >= self.threshold:
                chunks.append(RetrievedChunk(text, str(payload.get("filename", "unknown")), score))
        return chunks
