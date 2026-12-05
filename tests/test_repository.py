"""Data layer: schema, demo data and the SQL helpers."""

from datetime import date, time

from lrb import repository as repo
from lrb.booking import Slot
from lrb.db import DEMO_USERS, connect, create_database, demo_resources, init_db

DAY = date(2030, 1, 10)


def test_demo_data_is_seeded_once(conn):
    init_db(conn)  # running it again must not add duplicates
    assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == len(DEMO_USERS)
    assert len(repo.list_resources(conn)) == len(demo_resources())


def test_create_database_makes_the_folder(tmp_path):
    path = tmp_path / "instance" / "lrb.sqlite"
    create_database(str(path))
    conn = connect(str(path))
    assert repo.get_user_by_username(conn, "admin")["role"] == "admin"
    conn.close()


def test_list_resources_by_type(conn):
    rooms = repo.list_resources(conn, "room")
    assert [r["name"] for r in rooms][:2] == ["Project Room 1", "Project Room 2"]
    assert all(r["type"] == "room" for r in rooms)


def test_bookings_and_minutes(conn):
    sara = repo.get_user_by_username(conn, "student1")
    room = repo.get_resource_by_name(conn, "Project Room 1")["id"]
    first = repo.insert_booking(conn, room, sara["id"], DAY, Slot(time(9), time(10)))
    repo.insert_booking(conn, room, sara["id"], DAY, Slot(time(11), time(11, 30)))
    assert repo.minutes_booked_by_user(conn, sara["id"], DAY) == 90
    repo.cancel_booking(conn, first)
    assert repo.minutes_booked_by_user(conn, sara["id"], DAY) == 30
    assert repo.taken_slots(conn, room, DAY) == (Slot(time(11), time(11, 30)),)
    assert len(repo.bookings_for_user(conn, sara["id"])) == 2
    assert len(repo.bookings_on_day(conn, DAY)) == 1


def test_blocks_and_cancel_overlapping(conn):
    room = repo.get_resource_by_name(conn, "Project Room 2")["id"]
    sara = repo.get_user_by_username(conn, "student1")["id"]
    repo.insert_booking(conn, room, sara, DAY, Slot(time(9), time(10)))
    repo.insert_block(conn, room, DAY, Slot(time(8), time(12)), "Lecture")
    assert repo.blocks_for_resource(conn, room, DAY)[0].reason == "Lecture"
    assert repo.cancel_overlapping_bookings(conn, room, DAY, Slot(time(8), time(12))) == 1


def test_add_resource_and_status(conn):
    new_id = repo.add_resource(conn, "Printer Room", "room", "Building A", "")
    repo.set_resource_status(conn, new_id, "out_of_service")
    assert repo.get_resource(conn, new_id)["status"] == "out_of_service"
