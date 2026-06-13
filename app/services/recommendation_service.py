"""
Recommendation logic: build/refresh embeddings, semantic search.
"""
import logging
import numpy as np

from app import db
from app.models.book import Book
from app.models.book_embedding import BookEmbedding
from app.services import embedding_service as emb

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Embedding management
# ---------------------------------------------------------------------------

def build_embedding_for_book(book: Book) -> BookEmbedding:
    """Compute and persist an embedding for one book (upsert)."""
    text = _book_text(book)
    vector = emb.encode(text)

    record = BookEmbedding.query.filter_by(book_id=book.id).first()
    if record is None:
        record = BookEmbedding(book_id=book.id, model_name=emb.MODEL_NAME)
        db.session.add(record)

    record.embedding_blob = BookEmbedding.to_blob(vector)
    record.model_name = emb.MODEL_NAME
    db.session.commit()
    logger.info(f'Embedding built for book id={book.id}')
    return record


def build_all_embeddings() -> int:
    """(Re)build embeddings for every book that lacks one. Returns count processed."""
    books_without = (
        db.session.query(Book)
        .outerjoin(BookEmbedding, Book.id == BookEmbedding.book_id)
        .filter(BookEmbedding.id.is_(None))
        .all()
    )

    if not books_without:
        return 0

    texts = [_book_text(b) for b in books_without]
    vectors = emb.encode_batch(texts)

    for book, vector in zip(books_without, vectors):
        record = BookEmbedding(
            book_id=book.id,
            embedding_blob=BookEmbedding.to_blob(vector),
            model_name=emb.MODEL_NAME,
        )
        db.session.add(record)

    db.session.commit()
    logger.info(f'Built embeddings for {len(books_without)} books.')
    return len(books_without)


def rebuild_all_embeddings() -> int:
    """Force-rebuild embeddings for ALL books (useful after model change)."""
    BookEmbedding.query.delete()
    db.session.commit()
    books = Book.query.all()
    if not books:
        return 0

    texts = [_book_text(b) for b in books]
    vectors = emb.encode_batch(texts)

    for book, vector in zip(books, vectors):
        db.session.add(BookEmbedding(
            book_id=book.id,
            embedding_blob=BookEmbedding.to_blob(vector),
            model_name=emb.MODEL_NAME,
        ))

    db.session.commit()
    logger.info(f'Rebuilt embeddings for {len(books)} books.')
    return len(books)


# ---------------------------------------------------------------------------
# Semantic recommendation
# ---------------------------------------------------------------------------

def recommend_by_mood(mood_text: str, top_k: int = 10, min_score: float = 0.0) -> list[dict]:
    """
    Given a free-text mood/vibe description, return the top_k most semantically
    similar books ranked by cosine similarity.

    Returns a list of dicts: {book: Book, score: float}
    """
    query_vec = emb.encode(mood_text)
    return _rank_books(query_vec, top_k, min_score)


def recommend_similar_to_book(book_id: int, top_k: int = 10, min_score: float = 0.0) -> list[dict]:
    """
    Return books most similar to a given book (excludes the book itself).
    """
    source = BookEmbedding.query.filter_by(book_id=book_id).first()
    if source is None:
        book = Book.query.get(book_id)
        if book is None:
            return []
        source = build_embedding_for_book(book)

    query_vec = source.get_vector()
    results = _rank_books(query_vec, top_k + 1, min_score)
    # Remove the source book from results
    return [r for r in results if r['book'].id != book_id][:top_k]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _book_text(book: Book) -> str:
    """Build the text we embed for a book (title + description + genre)."""
    parts = [book.title or '']
    if book.description:
        parts.append(book.description)
    if book.genre:
        parts.append(book.genre)
    return ' '.join(parts)


def _rank_books(query_vec: np.ndarray, top_k: int, min_score: float) -> list[dict]:
    """Load all stored embeddings, compute cosine similarity, return top_k."""
    records: list[BookEmbedding] = BookEmbedding.query.all()
    if not records:
        return []

    matrix = np.stack([r.get_vector() for r in records])   # (N, dim)
    scores = emb.cosine_scores(query_vec, matrix)           # (N,)

    # Sort descending
    order = np.argsort(scores)[::-1]

    results = []
    for idx in order:
        score = float(scores[idx])
        if score < min_score:
            break
        if len(results) >= top_k:
            break
        book = Book.query.get(records[idx].book_id)
        if book:
            results.append({'book': book, 'score': score})

    return results
