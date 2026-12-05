"""E1 Find a Resource: catalogue and availability."""

from datetime import date, time

from conftest import FUTURE_DAY

from lrb import repository as repo
from lrb.booking import Block, Slot
from lrb.services.availability import availability, cell_state, hours_of_day

DAY = date(2030, 1, 10)


def test_opening_hours_are_08_to_20():
    assert hours_of_day() == list(range(8, 20))


def test_cell_state_priority():
    hour = Slot(time(10), time(11))
    busy = (Slot(time(10), time(11)),)
    lecture = (Block(Slot(time(9), time(11)), "Lecture"),)
    assert cell_state("out_of_service", hour, busy, lecture)[0] == "out"
    assert cell_state("active", hour, busy, lecture) == (
        "blocked",
        "Lecture",
        "Unavailable – Lecture",
    )
    assert cell_state("active", hour, busy, ())[0] == "busy"
    assert cell_state("active", hour, (), ())[0] == "free"


def test_availability_marks_each_hour(conn):
    room = repo.get_resource_by_name(conn, "Project Room 2")["id"]
    sara = repo.get_user_by_username(conn, "student1")["id"]
    repo.insert_booking(conn, room, sara, DAY, Slot(time(10), time(12)))
    repo.insert_block(conn, room, DAY, Slot(time(14), time(15)), "Maintenance")
    row = next(r for r in availability(conn, DAY, "room") if r["resource"]["id"] == room)
    states = {hour: state[0] for hour, state in row["cells"]}
    assert states[9] == "free" and states[10] == "busy" and states[11] == "busy"
    assert states[14] == "blocked" and states[15] == "free"


def test_out_of_service_kit_is_never_free(conn):
    kit4 = next(
        r for r in availability(conn, DAY, "kit") if r["resource"]["name"] == "Arduino Kit 04"
    )
    assert {state[0] for _, state in kit4["cells"]} == {"out"}


def test_catalogue_page_groups_resources(student):
    page = student.get("/catalogue").data
    for group in (b"Rooms", b"Lab PCs", b"Hardware kits"):
        assert group in page
    assert b"Out of service" in page


def test_availability_page_filters_by_type(student):
    page = student.get(f"/availability?date={FUTURE_DAY.isoformat()}&type=room").data
    assert b"Project Room 1" in page and b"Lab PC-01" not in page


def test_availability_page_rejects_past_and_bad_dates(student):
    assert b"today or a future date" in student.get("/availability?date=2000-01-01").data
    assert b"valid date" in student.get("/availability?date=tomorrow").data
    assert b"Project Room 1" in student.get("/availability").data
