"""
NLP Recommendation Engine — EmbeddingService
Uses sentence-transformers to encode text and cosine similarity to rank books.
"""
import logging
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

# Model is loaded once at module level (lazy singleton pattern below)
_model: SentenceTransformer | None = None
MODEL_NAME = 'all-MiniLM-L6-v2'


def get_model() -> SentenceTransformer:
    """Lazy-load the sentence-transformer model (singleton)."""
    global _model
    if _model is None:
        logger.info(f'Loading sentence-transformer model: {MODEL_NAME}')
        _model = SentenceTransformer(MODEL_NAME)
        logger.info('Model loaded.')
    return _model


def encode(text: str) -> np.ndarray:
    """Encode a single string to a float32 embedding vector."""
    model = get_model()
    return model.encode(text, convert_to_numpy=True).astype(np.float32)


def encode_batch(texts: list[str]) -> np.ndarray:
    """Encode a list of strings — more efficient than calling encode() in a loop."""
    model = get_model()
    return model.encode(texts, convert_to_numpy=True, batch_size=32, show_progress_bar=False).astype(np.float32)


def cosine_scores(query_vec: np.ndarray, candidate_vecs: np.ndarray) -> np.ndarray:
    """
    Return cosine similarity scores between one query vector and N candidates.
    query_vec  : shape (dim,)
    candidate_vecs : shape (N, dim)
    Returns    : shape (N,)
    """
    q = query_vec.reshape(1, -1)
    return cosine_similarity(q, candidate_vecs)[0]
