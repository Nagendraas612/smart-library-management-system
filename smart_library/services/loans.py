"""Book issue, return, overdue, and fine operations."""

from datetime import date, timedelta

from smart_library.database import get_database

LOAN_DAYS = 14
MAX_ACTIVE_LOANS = 3
FINE_PER_DAY = 5
MAX_FINE = 500


class LoanError(ValueError):
    """Raised when a loan operation cannot be completed."""


def list_loans():
    """Return all loans with book and member names."""
    return get_database().execute(
        """
        SELECT loans.*, books.title AS book_title, members.name AS member_name,
               CASE
                   WHEN loans.return_date IS NOT NULL THEN 'Returned'
                   WHEN loans.due_date < date('now') THEN 'Overdue'
                   ELSE 'Active'
               END AS status
        FROM loans
        JOIN books ON books.id = loans.book_id
        JOIN members ON members.id = loans.member_id
        ORDER BY loans.id DESC
        """
    ).fetchall()


def available_books():
    """Return books with at least one available copy."""
    return get_database().execute(
        "SELECT * FROM books WHERE available_copies > 0 ORDER BY title COLLATE NOCASE"
    ).fetchall()


def all_members():
    """Return members for the issue form."""
    return get_database().execute(
        "SELECT * FROM members ORDER BY name COLLATE NOCASE"
    ).fetchall()


def issue_book(book_id, member_id, issue_date=None):
    """Issue an available book to a member for fourteen days."""
    database = get_database()
    book = database.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    member = database.execute(
        "SELECT * FROM members WHERE id = ?", (member_id,)
    ).fetchone()
    if book is None:
        raise LoanError("Select a valid book.")
    if member is None:
        raise LoanError("Select a valid member.")
    if book["available_copies"] < 1:
        raise LoanError("No copies of this book are available.")

    duplicate = database.execute(
        """
        SELECT 1 FROM loans
        WHERE book_id = ? AND member_id = ? AND return_date IS NULL
        """,
        (book_id, member_id),
    ).fetchone()
    if duplicate:
        raise LoanError("This member already has this book.")

    active_count = database.execute(
        "SELECT COUNT(*) FROM loans WHERE member_id = ? AND return_date IS NULL",
        (member_id,),
    ).fetchone()[0]
    if active_count >= MAX_ACTIVE_LOANS:
        raise LoanError("This member has reached the limit of 3 active loans.")

    issue_date = issue_date or date.today()
    due_date = issue_date + timedelta(days=LOAN_DAYS)
    cursor = database.execute(
        """
        INSERT INTO loans (book_id, member_id, issue_date, due_date)
        VALUES (?, ?, ?, ?)
        """,
        (book_id, member_id, issue_date.isoformat(), due_date.isoformat()),
    )
    database.execute(
        "UPDATE books SET available_copies = available_copies - 1 WHERE id = ?",
        (book_id,),
    )
    database.commit()
    return cursor.lastrowid


def calculate_fine(due_date, return_date):
    """Calculate the overdue fine at Rs. 5 per day, capped at Rs. 500."""
    overdue_days = max((return_date - due_date).days, 0)
    return min(overdue_days * FINE_PER_DAY, MAX_FINE)


def return_book(loan_id, return_date=None):
    """Return an active loan and calculate any overdue fine."""
    database = get_database()
    loan = database.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    if loan is None:
        raise LoanError("Loan not found.")
    if loan["return_date"] is not None:
        raise LoanError("This book has already been returned.")

    return_date = return_date or date.today()
    due_date = date.fromisoformat(loan["due_date"])
    fine = calculate_fine(due_date, return_date)
    database.execute(
        "UPDATE loans SET return_date = ?, fine_amount = ? WHERE id = ?",
        (return_date.isoformat(), fine, loan_id),
    )
    database.execute(
        """
        UPDATE books
        SET available_copies = MIN(available_copies + 1, total_copies)
        WHERE id = ?
        """,
        (loan["book_id"],),
    )
    database.commit()
    return fine
