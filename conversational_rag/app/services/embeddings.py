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

def embed_query(text: str) -> list[float]:
    vector = _model().encode([text], normalize_embeddings=True, convert_to_numpy=True)[0]
    return vector.tolist()
