"""Loan issue and return web routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from smart_library.services.loans import (
    LoanError,
    all_members,
    available_books,
    issue_book,
    list_loans,
    return_book,
)

loans_bp = Blueprint("loans", __name__, url_prefix="/loans")


@loans_bp.route("/")
def index():
    """Show active, overdue, and returned loans."""
    return render_template("loans/list.html", loans=list_loans())


@loans_bp.route("/new", methods=("GET", "POST"))
def create():
    """Show the issue form and issue a valid loan."""
    if request.method == "POST":
        try:
            issue_book(request.form.get("book_id"), request.form.get("member_id"))
        except LoanError as error:
            flash(str(error), "error")
        else:
            flash("Book issued for 14 days.", "success")
            return redirect(url_for("loans.index"))
    return render_template(
        "loans/form.html", books=available_books(), members=all_members()
    )


@loans_bp.route("/<int:loan_id>/return", methods=("POST",))
def return_loan(loan_id):
    """Return a book and show the calculated fine."""
    try:
        fine = return_book(loan_id)
    except LoanError as error:
        flash(str(error), "error")
    else:
        flash(f"Book returned. Fine: Rs. {fine:.2f}", "success")
    return redirect(url_for("loans.index"))
