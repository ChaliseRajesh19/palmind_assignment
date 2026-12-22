from uuid import NAMESPACE_URL, uuid5
from qdrant_client import QdrantClient, models
from app.core.config import get_settings

class QdrantStore:
    def __init__(self) -> None:
        settings = get_settings()
        self.collection = settings.qdrant_collection
        self.client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)

    def ensure_collection(self, dimension: int) -> None:
        if self.client.collection_exists(self.collection):
            info = self.client.get_collection(self.collection)
            size = info.config.params.vectors.size
            if size != dimension:
                raise ValueError(f"Qdrant collection dimension {size} does not match model dimension {dimension}")
            return
        self.client.create_collection(
            collection_name=self.collection,
            vectors_config=models.VectorParams(size=dimension, distance=models.Distance.COSINE),
        )

    def upsert_chunks(self, document_id: str, filename: str, chunks: list[str], vectors: list[list[float]]) -> None:
        points = [
            models.PointStruct(
                id=str(uuid5(NAMESPACE_URL, f"{document_id}:{index}")),
                vector=vector,
                payload={"text": chunk, "document_id": document_id, "filename": filename, "chunk_index": index},
            )
            for index, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True))
        ]
        if points:
            self.client.upsert(collection_name=self.collection, points=points, wait=True)

    def delete_document(self, document_id: str) -> None:
        self.client.delete(
            collection_name=self.collection,
            points_selector=models.FilterSelector(
                filter=models.Filter(must=[models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))])
            ),
            wait=True,
        )
