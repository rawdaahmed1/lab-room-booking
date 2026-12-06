"""E4 Admin Control: block slots, add resources, change status."""

from datetime import date, time

import pytest
from conftest import FUTURE_DAY, login

from lrb import repository as repo
from lrb.booking import BookingError, Slot
from lrb.services.admin import add_resource, block_slot

TODAY = date(2030, 1, 7)
THURSDAY = date(2030, 1, 10)
DAY = FUTURE_DAY.isoformat()


def test_block_cancels_overlapping_bookings_only(conn):
    room = repo.get_resource_by_name(conn, "Project Room 1")["id"]
    sara = repo.get_user_by_username(conn, "student1")["id"]
    repo.insert_booking(conn, room, sara, THURSDAY, Slot(time(9), time(10)))
    repo.insert_booking(conn, room, sara, THURSDAY, Slot(time(12), time(13)))
    assert block_slot(conn, room, THURSDAY, Slot(time(8), time(11)), "Lecture", TODAY) == 1
    assert repo.taken_slots(conn, room, THURSDAY) == (Slot(time(12), time(13)),)


@pytest.mark.parametrize(
    "resource_id, reason, message",
    [(999, "Lecture", "Resource not found"), (1, "  ", "give a reason")],
)
def test_block_validation(conn, resource_id, reason, message):
    with pytest.raises(BookingError, match=message):
        block_slot(conn, resource_id, THURSDAY, Slot(time(8), time(9)), reason, TODAY)


def test_add_resource_rules(conn):
    add_resource(conn, "Raspberry Pi Kit 01", "kit", "Electronics store", "Pi 4")
    assert repo.get_resource_by_name(conn, "Raspberry Pi Kit 01") is not None
    with pytest.raises(BookingError, match="already exists"):
        add_resource(conn, "Raspberry Pi Kit 01", "kit", "Store", "")
    with pytest.raises(BookingError, match="required"):
        add_resource(conn, "", "kit", "Store", "")
    with pytest.raises(BookingError, match="Unknown resource type"):
        add_resource(conn, "Printer", "printer", "Store", "")


def test_student_cannot_open_admin(student):
    assert b"Only the lab admin" in student.get("/admin/", follow_redirects=True).data


def test_admin_page_and_add_resource(admin):
    assert b"Block a slot" in admin.get("/admin/").data
    assert b"Bookings on" in admin.get("/admin/?date=not-a-date").data
    response = admin.post(
        "/admin/resources",
        data={"name": "Project Room 5", "type": "room", "location": "Building C", "details": ""},
        follow_redirects=True,
    )
    assert b"Resource added" in response.data and b"Project Room 5" in response.data
    response = admin.post(
        "/admin/resources", data={"name": "", "type": "room", "location": ""}, follow_redirects=True
    )
    assert b"required" in response.data


def test_admin_marks_resource_out_of_service(admin):
    # Only Arduino Kit 04 is out of service in the demo data.
    assert admin.get("/admin/").data.count(b"Back in service") == 1
    admin.post("/admin/resources/1/status", data={"status": "out_of_service"})
    assert admin.get("/admin/").data.count(b"Back in service") == 2
    response = admin.post(
        "/admin/resources/1/status", data={"status": "active"}, follow_redirects=True
    )
    assert b"Resource status updated" in response.data
    assert response.data.count(b"Back in service") == 1


def test_admin_blocks_slot_and_student_sees_it(client):
    login(client, "student1", "student123")
    client.post("/book", data={"resource_id": "3", "date": DAY, "start": "09:00", "end": "10:00"})
    client.get("/logout")
    login(client, "admin", "admin123")
    response = client.post(
        "/admin/blocks",
        data={
            "resource_id": "3",
            "date": DAY,
            "start": "09:00",
            "end": "11:00",
            "reason": "Lecture",
        },
        follow_redirects=True,
    )
    assert b"1 booking(s) in that slot were cancelled" in response.data
    bad = client.post(
        "/admin/blocks", data={"resource_id": "3", "date": "x"}, follow_redirects=True
    )
    assert b"valid date" in bad.data
    client.get("/logout")
    login(client, "student1", "student123")
    page = client.get(f"/availability?date={DAY}").data
    assert b"Unavailable \xe2\x80\x93 Lecture" in page
