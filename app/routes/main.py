from flask import Blueprint, render_template
from app.models.book import Book

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    books = Book.query.order_by(Book.rating.desc()).all()
    return render_template('index.html', books=books)
