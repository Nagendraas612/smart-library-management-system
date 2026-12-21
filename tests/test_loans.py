"""Tests for loans, returns, and fines."""

import os
import tempfile
import unittest
from datetime import date

from smart_library import create_app
from smart_library.database import get_database
from smart_library.services.loans import calculate_fine, issue_book, return_book


class LoansTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database_path = os.path.join(self.temp_dir.name, "test-library.db")
        self.app = create_app({"TESTING": True, "DATABASE": database_path})
        self.client = self.app.test_client()
        with self.app.app_context():
            database = get_database()
            database.execute(
                """
                INSERT INTO books (title, author, isbn, total_copies, available_copies)
                VALUES (?, ?, ?, ?, ?)
                """,
                ("Clean Code", "Robert C. Martin", "9780132350884", 2, 2),
            )
            database.execute(
                "INSERT INTO members (name, email) VALUES (?, ?)",
                ("Test Member", "member@example.com"),
            )
            database.commit()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_issue_book_reduces_available_copies(self):
        response = self.client.post(
            "/loans/new",
            data={"book_id": "1", "member_id": "1"},
            follow_redirects=True,
        )
        self.assertIn(b"Clean Code", response.data)
        self.assertIn(b"Active", response.data)
        with self.app.app_context():
            available = get_database().execute(
                "SELECT available_copies FROM books WHERE id = 1"
            ).fetchone()[0]
        self.assertEqual(available, 1)

    def test_return_book_restores_copy(self):
        with self.app.app_context():
            loan_id = issue_book(1, 1, issue_date=date(2026, 12, 1))
            fine = return_book(loan_id, return_date=date(2026, 12, 10))
            available = get_database().execute(
                "SELECT available_copies FROM books WHERE id = 1"
            ).fetchone()[0]
        self.assertEqual(fine, 0)
        self.assertEqual(available, 2)

    def test_overdue_fine_is_calculated_and_capped(self):
        self.assertEqual(calculate_fine(date(2026, 12, 1), date(2026, 12, 6)), 25)
        self.assertEqual(calculate_fine(date(2026, 1, 1), date(2026, 12, 31)), 500)


if __name__ == "__main__":
    unittest.main()
