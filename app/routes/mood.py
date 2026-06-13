from flask import Blueprint, render_template, request
from app.services.recommendation_service import recommend_by_mood
from app.services.internet_book_service import fetch_books_for_mood

mood_bp = Blueprint('mood', __name__)


@mood_bp.route('/', methods=['GET', 'POST'])
def mood_search():
    local_results = []
    internet_results = []
    mood = ''

    # Support both GET (from homepage) and POST (from mood page form)
    if request.method == 'POST':
        mood = (request.form.get('mood') or '').strip()
    else:
        mood = (request.args.get('mood') or '').strip()

    if mood:
        # Local NLP semantic search
        raw = recommend_by_mood(mood, top_k=6)
        local_results = [
            {**r['book'].to_dict(), 'similarity_score': r['score'], 'source': 'local'}
            for r in raw
        ]

        # Internet search via Google Books
        internet_results = fetch_books_for_mood(mood, max_results=8)

    return render_template(
        'mood.html',
        mood=mood,
        local_results=local_results,
        internet_results=internet_results,
    )
