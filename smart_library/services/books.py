"""Book catalogue operations."""

import sqlite3

from smart_library.database import get_database


class BookError(ValueError):
    """Raised when book input cannot be accepted."""


def list_books(search=""):
    """Return books, optionally filtered by title, author, ISBN, or category."""
    database = get_database()
    search = search.strip()
    if search:
        pattern = f"%{search}%"
        return database.execute(
            """
            SELECT * FROM books
            WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ? OR category LIKE ?
            ORDER BY title COLLATE NOCASE
            """,
            (pattern, pattern, pattern, pattern),
        ).fetchall()
    return database.execute(
        "SELECT * FROM books ORDER BY title COLLATE NOCASE"
    ).fetchall()


def add_book(title, author, isbn, category, total_copies):
    """Validate and insert a new book title."""
    title = title.strip()
    author = author.strip()
    isbn = isbn.strip()
    category = category.strip() or "General"

    if not title or not author or not isbn:
        raise BookError("Title, author, and ISBN are required.")
    try:
        total_copies = int(total_copies)
    except (TypeError, ValueError) as error:
        raise BookError("Total copies must be a whole number.") from error
    if total_copies < 1:
        raise BookError("Total copies must be at least 1.")

    database = get_database()
    try:
        cursor = database.execute(
            """
            INSERT INTO books
                (title, author, isbn, category, total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, author, isbn, category, total_copies, total_copies),
        )
        database.commit()
    except sqlite3.IntegrityError as error:
        database.rollback()
        raise BookError("A book with this ISBN already exists.") from error
    return cursor.lastrowid
