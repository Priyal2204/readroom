"""
Recommendation API Blueprint
Endpoints:
  POST /api/recommendations/mood          — semantic mood-based recommendations
  GET  /api/recommendations/similar/<id>  — books similar to a given book
  POST /api/recommendations/embeddings/build    — build missing embeddings
  POST /api/recommendations/embeddings/rebuild  — force-rebuild all embeddings
"""
from flask import Blueprint, request, jsonify
from app.services import recommendation_service as rec_svc
from app.models.book import Book

recommendations_bp = Blueprint('recommendations', __name__)


# ---------------------------------------------------------------------------
# POST /api/recommendations/mood
# Body: { "mood": "I want something cozy and mysterious", "top_k": 5, "min_score": 0.0 }
# ---------------------------------------------------------------------------
@recommendations_bp.route('/mood', methods=['POST'])
def mood_recommendations():
    data = request.get_json(silent=True) or {}
    mood_text = (data.get('mood') or '').strip()

    if not mood_text:
        return jsonify({'error': 'mood field is required'}), 400

    top_k = int(data.get('top_k', 10))
    min_score = float(data.get('min_score', 0.0))

    top_k = max(1, min(top_k, 50))   # clamp 1-50

    results = rec_svc.recommend_by_mood(mood_text, top_k=top_k, min_score=min_score)
    return jsonify({
        'mood': mood_text,
        'recommendations': _format_results(results),
    })


# ---------------------------------------------------------------------------
# GET /api/recommendations/similar/<book_id>?top_k=10
# ---------------------------------------------------------------------------
@recommendations_bp.route('/similar/<int:book_id>', methods=['GET'])
def similar_books(book_id: int):
    book = Book.query.get(book_id)
    if book is None:
        return jsonify({'error': 'Book not found'}), 404

    top_k = int(request.args.get('top_k', 10))
    top_k = max(1, min(top_k, 50))

    results = rec_svc.recommend_similar_to_book(book_id, top_k=top_k)
    return jsonify({
        'source_book': book.to_dict(),
        'similar_books': _format_results(results),
    })


# ---------------------------------------------------------------------------
# POST /api/recommendations/embeddings/build   (admin)
# Builds embeddings only for books that don't have one yet.
# ---------------------------------------------------------------------------
@recommendations_bp.route('/embeddings/build', methods=['POST'])
def build_embeddings():
    count = rec_svc.build_all_embeddings()
    return jsonify({'message': f'Built embeddings for {count} books.'})


# ---------------------------------------------------------------------------
# POST /api/recommendations/embeddings/rebuild  (admin)
# Force-recompute all embeddings (e.g. after model change).
# ---------------------------------------------------------------------------
@recommendations_bp.route('/embeddings/rebuild', methods=['POST'])
def rebuild_embeddings():
    count = rec_svc.rebuild_all_embeddings()
    return jsonify({'message': f'Rebuilt embeddings for {count} books.'})


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def _format_results(results: list[dict]) -> list[dict]:
    return [
        {**r['book'].to_dict(), 'similarity_score': round(r['score'], 4)}
        for r in results
    ]
