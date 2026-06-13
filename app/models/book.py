from app import db


class Book(db.Model):
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    author = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    genre = db.Column(db.String(100), nullable=True)
    mood_tags = db.Column(db.String(255), nullable=True)   # legacy, kept for compat
    cover_image = db.Column(db.String(500), nullable=True)
    rating = db.Column(db.Float, default=0.0)

    # Relationship to pre-computed embedding
    embedding = db.relationship('BookEmbedding', back_populates='book', uselist=False, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'description': self.description,
            'genre': self.genre,
            'mood_tags': self.mood_tags,
            'cover_image': self.cover_image,
            'rating': self.rating,
        }
