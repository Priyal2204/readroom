# 🌸 ReadRoom

> *Your mood. Your vibe. Your next favourite book.*

ReadRoom is an NLP-powered book recommendation web app built with Flask. It matches you with books based on how you're **feeling** — not just genre tags. Type "I'm sad and need comfort" or "cozy magical fantasy" and it finds the perfect read using real semantic understanding.

---

## ✨ Features

- **Mood-based semantic search** — describe any feeling, get matched books using cosine similarity on sentence embeddings
- **NLP engine** — powered by `sentence-transformers` (`all-MiniLM-L6-v2` from HuggingFace)
- **Internet recommendations** — pulls real books from the Open Library API based on your mood (no API key needed)
- **Similar books** — find books semantically close to any book in the library
- **Pink reader-girl aesthetic** — Playfair Display serif, rose/blush palette, built for book lovers
- **Mood chips** — one-click moods: 😢 sad, 🥰 romantic, ✨ magical, 🌿 cozy, and more

---

## 🖼️ Pages

| Route | Description |
|---|---|
| `/` | Homepage with mood search + book grid |
| `/mood` | Full mood search — local NLP + internet results side by side |
| `/books` | Browse all books in the library |
| `/books/<id>` | Book detail + "You might also love" similar books |
| `/api/recommendations/mood` | JSON API — mood-based recommendations |
| `/api/recommendations/similar/<id>` | JSON API — similar books |

---

## 🛠️ Tech Stack

- **Backend** — Flask, SQLAlchemy, Flask-Migrate, Flask-Login, Flask-Bcrypt
- **NLP** — `sentence-transformers`, `scikit-learn` (cosine similarity), `numpy`
- **Database** — MySQL (via PyMySQL)
- **Internet books** — Open Library API (free, no key)
- **Frontend** — Jinja2 templates, vanilla CSS (no framework), Google Fonts

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/Priyal2204/readroom.git
cd readroom
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> First run downloads the `all-MiniLM-L6-v2` model (~90MB) automatically.

### 4. Set up MySQL

```sql
CREATE DATABASE readroom;
CREATE USER 'olas'@'localhost' IDENTIFIED BY 'yourpassword';
GRANT ALL PRIVILEGES ON readroom.* TO 'olas'@'localhost';
FLUSH PRIVILEGES;
```

### 5. Configure environment variables

Create a `.env` file in the root (use `.env.example` as a template):

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=mysql+pymysql://olas:yourpassword@localhost/readroom
```

### 6. Seed the database

This creates all tables, inserts 12 sample books, and builds NLP embeddings:

```bash
python seed.py
```

### 7. Run the app

```bash
flask run
```

Open `http://127.0.0.1:5000` 🌸

---

## 📡 API Reference

### `POST /api/recommendations/mood`

```json
{
  "mood": "cozy magical fantasy",
  "top_k": 8,
  "min_score": 0.0
}
```

**Response:**
```json
{
  "mood": "cozy magical fantasy",
  "recommendations": [
    {
      "title": "The House in the Cerulean Sea",
      "author": "TJ Klune",
      "similarity_score": 0.7842,
      ...
    }
  ]
}
```

### `GET /api/recommendations/similar/<book_id>?top_k=5`

Returns books semantically similar to the given book.

### `POST /api/recommendations/embeddings/build`

Builds embeddings for any books that don't have one yet.

### `POST /api/recommendations/embeddings/rebuild`

Force-rebuilds all embeddings (use after adding many new books or changing the model).

---

## 📁 Project Structure

```
readroom/
├── app/
│   ├── __init__.py              # App factory, blueprint registration
│   ├── models/
│   │   ├── book.py              # Book model
│   │   ├── book_embedding.py    # Stores float32 NLP vectors as binary blobs
│   │   └── user.py              # User model
│   ├── routes/
│   │   ├── main.py              # Homepage
│   │   ├── mood.py              # Mood search (local + internet)
│   │   ├── books.py             # Browse + book detail
│   │   └── recommendations.py  # JSON recommendation API
│   ├── services/
│   │   ├── embedding_service.py       # sentence-transformers singleton
│   │   ├── recommendation_service.py  # build embeddings, semantic ranking
│   │   └── internet_book_service.py   # Open Library API integration
│   └── templates/
│       ├── base.html
│       ├── index.html
│       ├── mood.html
│       ├── books.html
│       └── book_detail.html
├── migrations/                  # Flask-Migrate schema versions
├── seed.py                      # One-time DB seed + embedding build
├── run.py                       # App entry point
├── requirements.txt
└── .env                         # Local secrets (not committed)
```

---

## 🌸 How the NLP Works

1. Each book's `title + description + genre` is encoded into a 384-dimensional vector using `all-MiniLM-L6-v2`
2. Vectors are stored as raw `float32` binary blobs in MySQL — no external vector DB needed
3. When you search by mood, your text is encoded the same way
4. Cosine similarity ranks every book against your mood vector
5. Top matches are returned sorted by semantic closeness

---

## 📝 License

MIT — free to use, modify, and share.

---

<p align="center">made with 🌸 for readers everywhere</p>
