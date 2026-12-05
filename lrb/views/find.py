"""E1 Find a Resource: catalogue and availability pages."""

from datetime import date, timedelta

from flask import Blueprint, render_template, request

from .. import repository as repo
from ..booking import BookingError, check_date, parse_day
from ..db import RESOURCE_TYPES, get_db
from ..services.availability import availability as availability_rows
from ..services.availability import hours_of_day
from .auth import login_required

bp = Blueprint("find", __name__)


@bp.route("/catalogue")
@login_required
def catalogue():
    groups = [
        (label, repo.list_resources(get_db(), kind)) for kind, label in RESOURCE_TYPES.items()
    ]
    return render_template("catalogue.html", groups=groups)


@bp.route("/availability")
@login_required
def availability():
    kind = request.args.get("type") or None
    day_text = request.args.get("date") or date.today().isoformat()
    rows, error = [], None
    try:
        day = parse_day(day_text)
        check_date(day, date.today())
        rows = availability_rows(get_db(), day, kind)
    except BookingError as exc:
        error = str(exc)
    return render_template(
        "availability.html",
        rows=rows,
        error=error,
        day=day_text,
        kind=kind,
        hours=hours_of_day(),
        types=RESOURCE_TYPES,
        today=date.today().isoformat(),
        quick_days=[date.today() + timedelta(days=n) for n in range(7)],
    )
