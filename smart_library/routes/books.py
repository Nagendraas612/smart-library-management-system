"""Book catalogue web routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from smart_library.services.books import BookError, add_book, list_books

books_bp = Blueprint("books", __name__, url_prefix="/books")


@books_bp.route("/")
def index():
    """Show and search the book catalogue."""
    search = request.args.get("q", "")
    return render_template("books/list.html", books=list_books(search), search=search)


@books_bp.route("/new", methods=("GET", "POST"))
def create():
    """Show the add-book form and save a valid book."""
    if request.method == "POST":
        try:
            add_book(
                request.form.get("title", ""),
                request.form.get("author", ""),
                request.form.get("isbn", ""),
                request.form.get("category", ""),
                request.form.get("total_copies", ""),
            )
        except BookError as error:
            flash(str(error), "error")
        else:
            flash("Book added successfully.", "success")
            return redirect(url_for("books.index"))
    return render_template("books/form.html", form=request.form)
