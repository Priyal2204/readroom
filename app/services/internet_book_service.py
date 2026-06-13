"""
Fetches book recommendations from Open Library API (no key, no rate limits).
Falls back to a curated static list per mood if the API is unavailable.
"""
import logging
import requests

logger = logging.getLogger(__name__)

OPEN_LIBRARY_SEARCH = "https://openlibrary.org/search.json"
OPEN_LIBRARY_COVER  = "https://covers.openlibrary.org/b/id/{}-M.jpg"

MOOD_QUERY_MAP = {
    "sad":          "healing grief comfort emotional fiction",
    "depressed":    "hope light overcoming darkness uplifting fiction",
    "happy":        "joyful adventure fun feel-good fiction",
    "anxious":      "calming cozy gentle slow paced fiction",
    "angry":        "empowering cathartic strong protagonist fiction",
    "lonely":       "friendship found family heartwarming fiction",
    "nostalgic":    "coming of age childhood memories literary fiction",
    "bored":        "gripping page turner thriller suspense",
    "romantic":     "romance love story slow burn passionate",
    "curious":      "mystery puzzle science fiction mind bending",
    "motivated":    "inspirational success self improvement nonfiction",
    "cozy":         "cozy mystery cottage witchy autumn comfort",
    "dark":         "dark gothic psychological thriller horror",
    "adventurous":  "epic fantasy adventure quest journey",
    "magical":      "magical realism fantasy enchanting whimsical",
    "intellectual": "philosophical literary fiction thought provoking",
    "spiritual":    "spiritual mindfulness meaning purpose growth",
    "hopeful":      "hopeful optimistic uplifting literary fiction",
}


def _mood_to_query(mood_text: str) -> str:
    mood_lower = mood_text.lower()
    for key, query in MOOD_QUERY_MAP.items():
        if key in mood_lower:
            return query
    return f"{mood_text} fiction recommended books"


def fetch_books_for_mood(mood_text: str, max_results: int = 8) -> list[dict]:
    query = _mood_to_query(mood_text)
    params = {
        "q": query,
        "limit": max_results,
        "fields": "key,title,author_name,first_sentence,subject,cover_i,first_publish_year,ratings_average",
        "language": "eng",
    }
    try:
        resp = requests.get(OPEN_LIBRARY_SEARCH, params=params, timeout=8)
        resp.raise_for_status()
        docs = resp.json().get("docs", [])
    except Exception as e:
        logger.warning(f"Open Library API error: {e}")
        return _fallback_books(mood_text)

    books = []
    for doc in docs[:max_results]:
        cover_id = doc.get("cover_i")
        cover_url = OPEN_LIBRARY_COVER.format(cover_id) if cover_id else ""

        # first_sentence can be a dict or string depending on the edition
        first_sentence = doc.get("first_sentence", "")
        if isinstance(first_sentence, dict):
            first_sentence = first_sentence.get("value", "")

        subjects = doc.get("subject", [])
        genre = ", ".join(subjects[:2]) if subjects else ""

        rating = doc.get("ratings_average")
        rating_display = round(rating, 1) if rating else None

        ol_key = doc.get("key", "")
        book_link = f"https://openlibrary.org{ol_key}" if ol_key else ""

        books.append({
            "id": None,
            "title": doc.get("title", "Unknown Title"),
            "author": ", ".join(doc.get("author_name", ["Unknown Author"])[:2]),
            "description": first_sentence[:300] if first_sentence else "",
            "genre": genre[:60],
            "cover_image": cover_url,
            "rating": rating_display,
            "source": "internet",
            "buy_link": book_link,
            "similarity_score": None,
        })

    return books if books else _fallback_books(mood_text)


# Curated fallback list shown only when the API is unreachable
def _fallback_books(mood_text: str) -> list[dict]:
    mood_lower = mood_text.lower()
    curated = {
        "sad": [
            {"title": "The Fault in Our Stars", "author": "John Green",
             "description": "A story of love, loss, and the courage to keep living."},
            {"title": "A Little Life",           "author": "Hanya Yanagihara",
             "description": "An emotionally devastating story about trauma and friendship."},
        ],
        "happy": [
            {"title": "The Hitchhiker's Guide to the Galaxy", "author": "Douglas Adams",
             "description": "Absurdly funny sci-fi adventure across the universe."},
            {"title": "Good Omens", "author": "Terry Pratchett & Neil Gaiman",
             "description": "A hilarious story about an angel and a demon trying to prevent the apocalypse."},
        ],
        "romantic": [
            {"title": "Pride and Prejudice", "author": "Jane Austen",
             "description": "The timeless slow-burn romance between Elizabeth Bennet and Mr. Darcy."},
            {"title": "The Hating Game",    "author": "Sally Thorne",
             "description": "Enemies-to-lovers office romance with irresistible tension."},
        ],
        "cozy": [
            {"title": "Legends & Lattes",   "author": "Travis Baldree",
             "description": "A retired orc adventurer opens a coffee shop. Wholesome fantasy goodness."},
            {"title": "The Travelling Cat Chronicles", "author": "Hiro Arikawa",
             "description": "A man and his cat travel Japan to visit old friends. Quietly beautiful."},
        ],
    }
    for key, books in curated.items():
        if key in mood_lower:
            return [
                {
                    "id": None, "cover_image": "", "rating": None,
                    "source": "curated", "buy_link": "", "similarity_score": None,
                    "genre": "", **b
                }
                for b in books
            ]
    return []
