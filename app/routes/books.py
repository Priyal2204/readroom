from flask import Blueprint, render_template, abort
from app.models.book import Book
from app.services.recommendation_service import recommend_similar_to_book

books_bp = Blueprint('books', __name__)


@books_bp.route('/')
def browse():
    books = Book.query.order_by(Book.rating.desc()).all()
    return render_template('books.html', books=books)


@books_bp.route('/<int:book_id>')
def detail(book_id):
    book = Book.query.get_or_404(book_id)
    similar_raw = recommend_similar_to_book(book_id, top_k=4)
    similar = [
        {**r['book'].to_dict(), 'similarity_score': r['score']}
        for r in similar_raw
    ]
    return render_template('book_detail.html', book=book, similar=similar)
