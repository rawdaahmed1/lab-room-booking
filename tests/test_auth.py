"""E3 Account: log in, log out, access control."""

from conftest import login


def test_health_check(client):
    body = client.get("/health").get_json()
    assert body["status"] == "ok" and body["version"]


def test_pages_need_login(client):
    response = client.get("/", follow_redirects=True)
    assert b"Please log in first" in response.data


def test_wrong_password_is_rejected(client):
    assert b"Wrong username or password" in login(client, "student1", "nope").data


def test_unknown_user_is_rejected(client):
    assert b"Wrong username or password" in login(client, "ghost", "student123").data


def test_login_shows_home_and_logout_works(client):
    page = login(client, "student1", "student123").data
    assert b"Welcome, Sara Ali" in page and b"Hello, Sara Ali" in page
    assert b"You have logged out" in client.get("/logout", follow_redirects=True).data
    assert b"Please log in first" in client.get("/", follow_redirects=True).data


def test_staff_home_has_no_daily_limit(client):
    page = login(client, "ta1", "ta123").get_data(as_text=True)
    assert "Daily limit" in page and "None" in page
