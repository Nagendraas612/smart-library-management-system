"""Library member operations."""

import sqlite3

from smart_library.database import get_database

MEMBERSHIP_TYPES = ("Student", "Faculty", "Staff")


class MemberError(ValueError):
    """Raised when member input cannot be accepted."""


def list_members(search=""):
    """Return members, optionally filtered by name, email, or type."""
    database = get_database()
    search = search.strip()
    if search:
        pattern = f"%{search}%"
        return database.execute(
            """
            SELECT * FROM members
            WHERE name LIKE ? OR email LIKE ? OR membership_type LIKE ?
            ORDER BY name COLLATE NOCASE
            """,
            (pattern, pattern, pattern),
        ).fetchall()
    return database.execute(
        "SELECT * FROM members ORDER BY name COLLATE NOCASE"
    ).fetchall()


def add_member(name, email, phone, membership_type):
    """Validate and insert a new library member."""
    name = name.strip()
    email = email.strip().lower()
    phone = phone.strip()
    membership_type = membership_type.strip() or "Student"

    if not name or not email:
        raise MemberError("Name and email are required.")
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        raise MemberError("Enter a valid email address.")
    if membership_type not in MEMBERSHIP_TYPES:
        raise MemberError("Select a valid membership type.")

    database = get_database()
    try:
        cursor = database.execute(
            """
            INSERT INTO members (name, email, phone, membership_type)
            VALUES (?, ?, ?, ?)
            """,
            (name, email, phone, membership_type),
        )
        database.commit()
    except sqlite3.IntegrityError as error:
        database.rollback()
        raise MemberError("A member with this email already exists.") from error
    return cursor.lastrowid
