"""Dashboard and health-check routes."""

from flask import Blueprint, jsonify, render_template

from smart_library.database import get_database

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    """Show library totals on the dashboard."""
    database = get_database()
    stats = {
        "total_books": database.execute("SELECT COUNT(*) FROM books").fetchone()[0],
        "available_books": database.execute(
            "SELECT COALESCE(SUM(available_copies), 0) FROM books"
        ).fetchone()[0],
        "total_members": database.execute("SELECT COUNT(*) FROM members").fetchone()[0],
        "active_loans": database.execute(
            "SELECT COUNT(*) FROM loans WHERE return_date IS NULL"
        ).fetchone()[0],
        "overdue_loans": database.execute(
            """
            SELECT COUNT(*) FROM loans
            WHERE return_date IS NULL AND due_date < date('now')
            """
        ).fetchone()[0],
    }
    return render_template("dashboard.html", stats=stats)


@dashboard_bp.route("/health")
def health():
    """Return a simple health response for Jenkins and Docker checks."""
    return jsonify({"status": "ok", "service": "smart-library"})
