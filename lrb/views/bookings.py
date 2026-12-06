"""E2 Book a Slot and E3 My Bookings: booking form, my bookings, cancel."""

from datetime import date

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from .. import repository as repo
from ..booking import BookingError, Slot, parse_day, parse_time
from ..db import get_db
from ..services.bookings import book as book_slot
from ..services.bookings import cancel
from .auth import login_required

bp = Blueprint("bookings", __name__)


@bp.route("/book", methods=["GET", "POST"])
@login_required
def book():
    conn = get_db()
    form = request.form if request.method == "POST" else request.args
    values = {
        "resource_id": form.get("resource_id", ""),
        "date": form.get("date") or date.today().isoformat(),
        "start": form.get("start", ""),
        "end": form.get("end", ""),
    }
    if request.method == "POST":
        try:
            day = parse_day(values["date"])
            slot = Slot(parse_time(values["start"]), parse_time(values["end"]))
            resource_id = int(values["resource_id"] or 0)
            book_slot(conn, g.user, resource_id, day, slot, date.today())
            resource = repo.get_resource(conn, resource_id)
            flash(
                f"Booking confirmed: {resource['name']}, {day:%a %d %b} "
                f"{slot.start:%H:%M}–{slot.end:%H:%M}",
                "success",
            )
            return redirect(url_for("bookings.my_bookings"))
        except BookingError as error:
            flash(str(error), "error")
    resources = [r for r in repo.list_resources(conn) if r["status"] == "active"]
    return render_template(
        "book.html", resources=resources, values=values, today=date.today().isoformat()
    )


@bp.route("/my-bookings")
@login_required
def my_bookings():
    rows = repo.bookings_for_user(get_db(), g.user["id"])
    today = date.today().isoformat()
    upcoming = [r for r in rows if r["status"] == "active" and r["day"] >= today]
    other = [r for r in rows if r not in upcoming]
    return render_template("my_bookings.html", upcoming=upcoming, other=other)


@bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    try:
        cancel(get_db(), g.user, booking_id)
        flash("Booking cancelled.", "success")
    except BookingError as error:
        flash(str(error), "error")
    return redirect(request.form.get("next") or url_for("bookings.my_bookings"))
