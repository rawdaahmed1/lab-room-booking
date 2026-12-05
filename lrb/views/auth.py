"""E3 Account: log in, log out, home page, and the access-control decorators."""

from datetime import date
from functools import wraps

from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from .. import repository as repo
from ..booking import MAX_STUDENT_MINUTES_PER_DAY
from ..db import get_db

bp = Blueprint("auth", __name__)


@bp.before_app_request
def load_user():
    user_id = session.get("user_id")
    g.user = repo.get_user(get_db(), user_id) if user_id else None


def login_required(view):
    @wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            flash("Please log in first.", "error")
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(**kwargs):
        if g.user["role"] != "admin":
            flash("Only the lab admin can open that page.", "error")
            return redirect(url_for("auth.home"))
        return view(**kwargs)

    return wrapped


@bp.route("/health")
def health():
    """Used by Render and the CI smoke test to check the app is up."""
    return {"status": "ok", "version": current_app.config["APP_VERSION"]}


@bp.route("/")
@login_required
def home():
    """Dashboard: hours used today and the next bookings of the logged-in user."""
    conn = get_db()
    today = date.today()
    upcoming = [
        b
        for b in repo.bookings_for_user(conn, g.user["id"])
        if b["status"] == "active" and b["day"] >= today.isoformat()
    ]
    return render_template(
        "home.html",
        upcoming=upcoming[:3],
        upcoming_count=len(upcoming),
        used_today=repo.minutes_booked_by_user(conn, g.user["id"], today),
        daily_limit=MAX_STUDENT_MINUTES_PER_DAY,
    )


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = repo.get_user_by_username(get_db(), request.form.get("username", "").strip())
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()
            session["user_id"] = user["id"]
            flash(f"Welcome, {user['full_name']}!", "success")
            return redirect(url_for("auth.home"))
        flash("Wrong username or password.", "error")
    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("auth.login"))
