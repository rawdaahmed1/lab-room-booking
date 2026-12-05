import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from lrb import create_app  # noqa: E402
from lrb.db import connect  # noqa: E402


def before_scenario(context, _scenario):
    context.tmp = tempfile.TemporaryDirectory()
    database = os.path.join(context.tmp.name, "test.sqlite")
    context.app = create_app({"TESTING": True, "DATABASE": database, "SECRET_KEY": "test"})
    context.client = context.app.test_client()
    context.conn = connect(database)
    context.error = None
    context.last_booking = None


def after_scenario(context, _scenario):
    context.conn.close()
    context.tmp.cleanup()
