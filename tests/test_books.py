"""Tests for the books module."""

import os
import tempfile
import unittest

from smart_library import create_app


class BooksTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database_path = os.path.join(self.temp_dir.name, "test-library.db")
        self.app = create_app({"TESTING": True, "DATABASE": database_path})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_book(self, isbn="9780132350884"):
        return self.client.post(
            "/books/new",
            data={
                "title": "Clean Code",
                "author": "Robert C. Martin",
                "isbn": isbn,
                "category": "Software",
                "total_copies": "3",
            },
            follow_redirects=True,
        )

    def test_add_and_list_book(self):
        response = self.add_book()
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Clean Code", response.data)
        self.assertIn(b"3 / 3", response.data)

    def test_search_books(self):
        self.add_book()
        response = self.client.get("/books/?q=Robert")
        self.assertIn(b"Clean Code", response.data)
        response = self.client.get("/books/?q=missing")
        self.assertIn(b"No books found", response.data)

    def test_duplicate_isbn_is_rejected(self):
        self.add_book()
        response = self.add_book()
        self.assertIn(b"A book with this ISBN already exists", response.data)


if __name__ == "__main__":
    unittest.main()
