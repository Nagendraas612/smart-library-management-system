"""Tests for the members module."""

import os
import tempfile
import unittest

from smart_library import create_app


class MembersTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database_path = os.path.join(self.temp_dir.name, "test-library.db")
        self.app = create_app({"TESTING": True, "DATABASE": database_path})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def add_member(self, email="member@example.com"):
        return self.client.post(
            "/members/new",
            data={
                "name": "Test Member",
                "email": email,
                "phone": "9999999999",
                "membership_type": "Student",
            },
            follow_redirects=True,
        )

    def test_register_and_list_member(self):
        response = self.add_member()
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Test Member", response.data)
        self.assertIn(b"member@example.com", response.data)

    def test_search_members(self):
        self.add_member()
        response = self.client.get("/members/?q=Student")
        self.assertIn(b"Test Member", response.data)
        response = self.client.get("/members/?q=missing")
        self.assertIn(b"No members found", response.data)

    def test_duplicate_email_is_rejected(self):
        self.add_member()
        response = self.add_member()
        self.assertIn(b"A member with this email already exists", response.data)


if __name__ == "__main__":
    unittest.main()
