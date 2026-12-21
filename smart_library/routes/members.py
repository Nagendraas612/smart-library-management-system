"""Library member web routes."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from smart_library.services.members import (
    MEMBERSHIP_TYPES,
    MemberError,
    add_member,
    list_members,
)

members_bp = Blueprint("members", __name__, url_prefix="/members")


@members_bp.route("/")
def index():
    """Show and search registered members."""
    search = request.args.get("q", "")
    return render_template(
        "members/list.html", members=list_members(search), search=search
    )


@members_bp.route("/new", methods=("GET", "POST"))
def create():
    """Show the registration form and save a valid member."""
    if request.method == "POST":
        try:
            add_member(
                request.form.get("name", ""),
                request.form.get("email", ""),
                request.form.get("phone", ""),
                request.form.get("membership_type", "Student"),
            )
        except MemberError as error:
            flash(str(error), "error")
        else:
            flash("Member registered successfully.", "success")
            return redirect(url_for("members.index"))
    return render_template(
        "members/form.html",
        form=request.form,
        membership_types=MEMBERSHIP_TYPES,
    )
