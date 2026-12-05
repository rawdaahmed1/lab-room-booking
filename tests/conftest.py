from datetime import date, timedelta

import pytest

from lrb import create_app
from lrb.db import connect, init_db

FUTURE_DAY = date.today() + timedelta(days=7)


@pytest.fixture
def app(tmp_path):
    return create_app(
        {"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite"), "SECRET_KEY": "test"}
    )


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def conn():
    connection = connect(":memory:")
    init_db(connection)
    yield connection
    connection.close()


def login(client, username, password):
    return client.post(
        "/login", data={"username": username, "password": password}, follow_redirects=True
    )


@pytest.fixture
def student(client):
    login(client, "student1", "student123")
    return client


@pytest.fixture
def admin(client):
    login(client, "admin", "admin123")
    return client
