"""
Run this once to:
1. Create all DB tables
2. Insert sample books
3. Build NLP embeddings for all books
"""
from app import create_app, db
from app.models.book import Book
from app.services.recommendation_service import build_all_embeddings

app = create_app()

SAMPLE_BOOKS = [
    {
        "title": "The Midnight Library",
        "author": "Matt Haig",
        "description": "Between life and death there is a library, and within that library, the shelves go on forever. Every book provides a chance to try another life you could have lived. A story about regret, hope, and the choices that make us who we are.",
        "genre": "Fiction",
        "mood_tags": "hopeful,reflective,emotional",
        "rating": 4.2,
    },
    {
        "title": "Atomic Habits",
        "author": "James Clear",
        "description": "A practical guide to building good habits and breaking bad ones. Tiny changes, remarkable results. Learn how small improvements compound into extraordinary outcomes over time.",
        "genre": "Self-Help",
        "mood_tags": "motivated,focused,productive",
        "rating": 4.8,
    },
    {
        "title": "The Name of the Wind",
        "author": "Patrick Rothfuss",
        "description": "The riveting first-person narrative of Kvothe, a legendary figure in a world of magic and music, telling his own story of how he became the most notorious wizard his world has ever seen.",
        "genre": "Fantasy",
        "mood_tags": "adventurous,magical,epic",
        "rating": 4.5,
    },
    {
        "title": "Gone Girl",
        "author": "Gillian Flynn",
        "description": "On the morning of their fifth wedding anniversary, Amy Dunne disappears. Her husband Nick becomes the prime suspect. A dark, twisting psychological thriller full of unreliable narrators and shocking revelations.",
        "genre": "Thriller",
        "mood_tags": "dark,suspenseful,mysterious",
        "rating": 4.0,
    },
    {
        "title": "The Alchemist",
        "author": "Paulo Coelho",
        "description": "A young shepherd travels from Spain to Egypt in search of treasure. A philosophical and spiritual journey about following your dreams, listening to your heart, and finding your personal legend.",
        "genre": "Fiction",
        "mood_tags": "inspirational,spiritual,adventurous",
        "rating": 4.3,
    },
    {
        "title": "Dune",
        "author": "Frank Herbert",
        "description": "Set in the distant future amidst a feudal interstellar society, Dune tells the story of young Paul Atreides on the desert planet Arrakis. Politics, religion, ecology, and power collide in this sci-fi masterpiece.",
        "genre": "Science Fiction",
        "mood_tags": "epic,complex,philosophical",
        "rating": 4.6,
    },
    {
        "title": "Normal People",
        "author": "Sally Rooney",
        "description": "Connell and Marianne grow up in the same small town in rural Ireland. A tender, intimate exploration of love, class, loneliness, and how two people can have a profound effect on each other's lives.",
        "genre": "Romance",
        "mood_tags": "romantic,emotional,quiet",
        "rating": 4.1,
    },
    {
        "title": "Sapiens",
        "author": "Yuval Noah Harari",
        "description": "A brief history of humankind from the Stone Age to the present. Explores how biology and history shaped the human species and asks: are we happier than our ancestors? What do we really want from life?",
        "genre": "Non-Fiction",
        "mood_tags": "curious,intellectual,thought-provoking",
        "rating": 4.4,
    },
    {
        "title": "The House in the Cerulean Sea",
        "author": "TJ Klune",
        "description": "A cozy fantasy about a caseworker for magical children who is sent to investigate a dangerous orphanage. Warm, funny, and full of heart — a love story between found family and acceptance.",
        "genre": "Fantasy",
        "mood_tags": "cozy,warm,wholesome,feel-good",
        "rating": 4.5,
    },
    {
        "title": "In the Woods",
        "author": "Tana French",
        "description": "Dublin detective Rob Ryan investigates a murder at an ancient Irish archaeological site — near the woods where he survived a mysterious childhood tragedy. A haunting, atmospheric mystery.",
        "genre": "Mystery",
        "mood_tags": "mysterious,atmospheric,dark,suspenseful",
        "rating": 4.0,
    },
    {
        "title": "Project Hail Mary",
        "author": "Andy Weir",
        "description": "A lone astronaut wakes up with no memory on a spaceship far from Earth. He must figure out who he is, why he is there, and how to save humanity from extinction. Thrilling, funny, and scientifically brilliant.",
        "genre": "Science Fiction",
        "mood_tags": "exciting,funny,hopeful,smart",
        "rating": 4.8,
    },
    {
        "title": "Where the Crawdads Sing",
        "author": "Delia Owens",
        "description": "Abandoned in the marshes of North Carolina, Kya Clark raises herself alone. When a young man is found dead, she becomes the prime suspect. A lyrical mystery woven with nature and longing.",
        "genre": "Mystery",
        "mood_tags": "atmospheric,emotional,mysterious,beautiful",
        "rating": 4.3,
    },
]


def seed():
    with app.app_context():
        print("Creating tables...")
        db.create_all()

        existing = Book.query.count()
        if existing > 0:
            print(f"{existing} books already in DB. Skipping insert.")
        else:
            print("Inserting sample books...")
            for data in SAMPLE_BOOKS:
                book = Book(**data)
                db.session.add(book)
            db.session.commit()
            print(f"Inserted {len(SAMPLE_BOOKS)} books.")

        print("Building embeddings (this downloads the model on first run)...")
        count = build_all_embeddings()
        print(f"Done! Built embeddings for {count} books.")
        print("\nAll set. Run: flask run")


if __name__ == '__main__':
    seed()
