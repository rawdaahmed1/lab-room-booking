"""E2 Book a Slot and E3 My Bookings."""

from datetime import date, time

import pytest
from conftest import FUTURE_DAY

from lrb import repository as repo
from lrb.booking import BookingError, Slot
from lrb.services.bookings import book, cancel

TODAY = date(2030, 1, 7)
THURSDAY = date(2030, 1, 10)
DAY = FUTURE_DAY.isoformat()


def slot(start, end):
    return Slot(time.fromisoformat(start), time.fromisoformat(end))


def user(conn, username):
    return repo.get_user_by_username(conn, username)


def rid(conn, name):
    return repo.get_resource_by_name(conn, name)["id"]


def post_booking(client, resource_id, start, end, day=DAY):
    return client.post(
        "/book",
        data={"resource_id": str(resource_id), "date": day, "start": start, "end": end},
        follow_redirects=True,
    )


# ---------- service ----------


def test_booking_is_saved(conn):
    pc = rid(conn, "Lab PC-01")
    book(conn, user(conn, "student1"), pc, THURSDAY, slot("14:00", "15:00"), TODAY)
    assert repo.taken_slots(conn, pc, THURSDAY) == (slot("14:00", "15:00"),)


def test_second_student_cannot_take_a_booked_slot(conn):
    kit = rid(conn, "Arduino Kit 03")
    book(conn, user(conn, "student1"), kit, THURSDAY, slot("10:00", "11:00"), TODAY)
    with pytest.raises(BookingError, match="already booked"):
        book(conn, user(conn, "student2"), kit, THURSDAY, slot("10:30", "11:30"), TODAY)


def test_cancelled_booking_does_not_count_towards_the_limit(conn):
    sara = user(conn, "student1")
    first = book(conn, sara, rid(conn, "Project Room 1"), THURSDAY, slot("09:00", "11:00"), TODAY)
    cancel(conn, sara, first)
    book(conn, sara, rid(conn, "Project Room 2"), THURSDAY, slot("11:00", "12:00"), TODAY)
    assert repo.minutes_booked_by_user(conn, sara["id"], THURSDAY) == 60


def test_unknown_resource_is_rejected(conn):
    with pytest.raises(BookingError, match="Resource not found"):
        book(conn, user(conn, "student1"), 999, THURSDAY, slot("10:00", "11:00"), TODAY)


def test_student_cannot_cancel_someone_elses_booking(conn):
    booking = book(
        conn,
        user(conn, "student1"),
        rid(conn, "Lab PC-02"),
        THURSDAY,
        slot("10:00", "11:00"),
        TODAY,
    )
    with pytest.raises(BookingError, match="only cancel your own"):
        cancel(conn, user(conn, "student2"), booking)
    cancel(conn, user(conn, "admin"), booking)
    assert repo.get_booking(conn, booking)["status"] == "cancelled"


def test_cancel_twice_or_missing_booking(conn):
    sara = user(conn, "student1")
    booking = book(conn, sara, rid(conn, "Lab PC-03"), THURSDAY, slot("10:00", "11:00"), TODAY)
    cancel(conn, sara, booking)
    with pytest.raises(BookingError, match="already cancelled"):
        cancel(conn, sara, booking)
    with pytest.raises(BookingError, match="not found"):
        cancel(conn, sara, 12345)


# ---------- web pages ----------


def test_booking_flow_and_my_bookings(student):
    assert b"Booking confirmed: Project Room 1" in post_booking(student, 1, "10:00", "11:00").data
    assert b"Project Room 1" in student.get("/my-bookings").data


def test_overlap_message_is_shown(student):
    post_booking(student, 1, "10:00", "11:00")
    assert b"already booked from 10:00 to 11:00" in post_booking(student, 1, "10:30", "11:00").data


def test_invalid_form_values(student):
    assert b"valid time" in post_booking(student, 1, "", "11:00").data
    assert b"Resource not found" in post_booking(student, "", "10:00", "11:00").data
    assert b"Book a slot" in student.get("/book?resource_id=1").data


def test_cancel_from_my_bookings(student):
    post_booking(student, 2, "10:00", "11:00")
    response = student.post("/bookings/1/cancel", follow_redirects=True)
    assert b"Booking cancelled" in response.data and b"Past and cancelled" in response.data
    assert b"already cancelled" in student.post("/bookings/1/cancel", follow_redirects=True).data


def test_home_shows_hours_used_today_and_next_bookings(student):
    today = date.today().isoformat()
    post_booking(student, 4, "08:00", "09:00", day=today)
    page = student.get("/").get_data(as_text=True)
    assert "1 hour left of 2 hours" in page
    assert "Project Room 4" in page
