from functools import lru_cache
from sentence_transformers import SentenceTransformer
from app.core.config import get_settings

@lru_cache
def _model() -> SentenceTransformer:
    settings = get_settings()
    model = SentenceTransformer(settings.embedding_model)
    dimension = model.get_sentence_embedding_dimension()
    if dimension != settings.embedding_dimension:
        raise ValueError(f"Configured embedding_dimension={settings.embedding_dimension}, model dimension={dimension}")
    return model

def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    vectors = _model().encode(texts, normalize_embeddings=True, convert_to_numpy=True)
    return vectors.tolist()
