"""Tests for the Smart Library app shell and dashboard."""

import os
import tempfile
import unittest

from smart_library import create_app
from smart_library.database import get_database


class DashboardTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database_path = os.path.join(self.temp_dir.name, "test-library.db")
        self.app = create_app({"TESTING": True, "DATABASE": database_path})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_dashboard_loads_with_zero_counts(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Smart Library Dashboard", response.data)
        self.assertIn(b"Total book titles", response.data)

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_dashboard_counts_seeded_records(self):
        with self.app.app_context():
            database = get_database()
            database.execute(
                """
                INSERT INTO books (title, author, isbn, total_copies, available_copies)
                VALUES (?, ?, ?, ?, ?)
                """,
                ("Clean Code", "Robert C. Martin", "9780132350884", 3, 2),
            )
            database.execute(
                "INSERT INTO members (name, email) VALUES (?, ?)",
                ("Test Member", "member@example.com"),
            )
            database.commit()

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"<strong>1</strong>", response.data)
        self.assertIn(b"<strong>2</strong>", response.data)


if __name__ == "__main__":
    unittest.main()
