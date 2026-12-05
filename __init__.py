"""Lab & Room Booking System - Flask application factory."""

import os

from flask import Flask

from .booking import format_duration
from .db import close_db, create_database


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.environ.get("DATABASE", os.path.join(app.instance_path, "lrb.sqlite")),
        APP_VERSION=os.environ.get("APP_VERSION", "1.0.0"),
    )
    if test_config:
        app.config.update(test_config)

    create_database(app.config["DATABASE"])
    app.teardown_appcontext(close_db)
    app.jinja_env.filters["duration"] = format_duration

    from .views import auth, bookings, find

    app.register_blueprint(auth.bp)
    app.register_blueprint(find.bp)
    app.register_blueprint(bookings.bp)
    return app
