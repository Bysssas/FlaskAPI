from flask import Flask, jsonify
from flask_restful import Resource, Api, reqparse
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
api = Api(app)

# SQLite database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- MODEL ---
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    author = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer)

    def __repr__(self):
        return f"<Book {self.title}>"

# Create the database
with app.app_context():
    db.create_all()

# --- REQUEST PARSER ---
book_parser = reqparse.RequestParser()
book_parser.add_argument('title', type=str, required=True, help="Title cannot be blank")
book_parser.add_argument('author', type=str, required=True, help="Author cannot be blank")
book_parser.add_argument('year', type=int, required=False)

# --- RESOURCES ---
class BookList(Resource):
    def get(self):
        books = Book.query.all()
        return jsonify([{'id': b.id, 'title': b.title, 'author': b.author, 'year': b.year} for b in books])

    def post(self):
        args = book_parser.parse_args()
        new_book = Book(title=args['title'], author=args['author'], year=args['year'])
        db.session.add(new_book)
        db.session.commit()
        return {'message': 'Book added successfully'}, 201


class BookResource(Resource):
    def patch(self, book_id):
        book = Book.query.get_or_404(book_id)
        args = book_parser.parse_args()
        book.title = args['title']
        book.author = args['author']
        book.year = args['year']
        db.session.commit()
        return {'message': 'Book updated successfully'}

    def delete(self, book_id):
        book = Book.query.get_or_404(book_id)
        db.session.delete(book)
        db.session.commit()
        return {'message': 'Book deleted successfully'}

# --- ROUTES ---
api.add_resource(BookList, '/books')
api.add_resource(BookResource, '/books/<int:book_id>')

if __name__ == '__main__':
    app.run(debug=True)
