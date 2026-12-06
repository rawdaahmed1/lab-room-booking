"""E4 Admin Control: block slots, add resources, change their status."""

from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import repository as repo
from ..booking import BookingError, Slot, parse_day, parse_time
from ..db import RESOURCE_TYPES, get_db
from ..services import admin as admin_service
from .auth import admin_required

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@admin_required
def dashboard():
    conn = get_db()
    try:
        day = parse_day(request.args.get("date") or date.today().isoformat())
    except BookingError:
        day = date.today()
    return render_template(
        "admin.html",
        resources=repo.list_resources(conn),
        bookings=repo.bookings_on_day(conn, day),
        day=day.isoformat(),
        types=RESOURCE_TYPES,
        today=date.today().isoformat(),
    )


@bp.route("/resources", methods=["POST"])
@admin_required
def add_resource():
    try:
        admin_service.add_resource(
            get_db(),
            request.form.get("name", ""),
            request.form.get("type", ""),
            request.form.get("location", ""),
            request.form.get("details", ""),
        )
        flash("Resource added.", "success")
    except BookingError as error:
        flash(str(error), "error")
    return redirect(url_for("admin.dashboard"))


@bp.route("/resources/<int:resource_id>/status", methods=["POST"])
@admin_required
def change_status(resource_id):
    status = "out_of_service" if request.form.get("status") == "out_of_service" else "active"
    repo.set_resource_status(get_db(), resource_id, status)
    flash("Resource status updated.", "success")
    return redirect(url_for("admin.dashboard"))


@bp.route("/blocks", methods=["POST"])
@admin_required
def block_slot():
    try:
        day = parse_day(request.form.get("date"))
        slot = Slot(parse_time(request.form.get("start")), parse_time(request.form.get("end")))
        cancelled = admin_service.block_slot(
            get_db(),
            int(request.form.get("resource_id") or 0),
            day,
            slot,
            request.form.get("reason", ""),
            date.today(),
        )
        flash(f"Slot blocked. {cancelled} booking(s) in that slot were cancelled.", "success")
    except BookingError as error:
        flash(str(error), "error")
    return redirect(url_for("admin.dashboard"))
