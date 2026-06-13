import numpy as np
from app import db


class BookEmbedding(db.Model):
    """Stores the pre-computed sentence-transformer embedding for each book."""
    __tablename__ = 'book_embeddings'

    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), unique=True, nullable=False)
    # Store the embedding vector as a binary blob (numpy float32 array)
    embedding_blob = db.Column(db.LargeBinary, nullable=False)
    model_name = db.Column(db.String(100), nullable=False, default='all-MiniLM-L6-v2')

    book = db.relationship('Book', back_populates='embedding')

    # --- helpers to convert between numpy array <-> blob ---

    @staticmethod
    def to_blob(vector: np.ndarray) -> bytes:
        return vector.astype(np.float32).tobytes()

    @staticmethod
    def from_blob(blob: bytes) -> np.ndarray:
        return np.frombuffer(blob, dtype=np.float32)

    def get_vector(self) -> np.ndarray:
        return self.from_blob(self.embedding_blob)
