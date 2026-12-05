"""Unit tests for the pure booking rules (written test-first, TDD)."""

from datetime import date, time

import pytest

from lrb.booking import (
    Block,
    BookingError,
    BookingRequest,
    ResourceDay,
    Slot,
    check_daily_limit,
    check_no_overlap,
    format_duration,
    parse_day,
    parse_time,
    validate_booking,
)

TODAY = date(2030, 1, 7)
THURSDAY = date(2030, 1, 10)


def slot(start, end):
    return Slot(time.fromisoformat(start), time.fromisoformat(end))


def request(start, end, role="student", status="active", day=THURSDAY):
    return BookingRequest("Arduino Kit 03", status, day, slot(start, end), role)


# ---------- key rule LRB-4: no overlapping bookings ----------


def test_overlapping_booking_is_rejected():
    with pytest.raises(BookingError, match="already booked from 10:00 to 11:00"):
        check_no_overlap(slot("10:30", "11:30"), "Arduino Kit 03", [slot("10:00", "11:00")])


def test_booking_inside_another_booking_is_rejected():
    with pytest.raises(BookingError):
        check_no_overlap(slot("10:15", "10:45"), "Kit", [slot("10:00", "11:00")])


def test_booking_that_covers_another_booking_is_rejected():
    with pytest.raises(BookingError):
        check_no_overlap(slot("09:00", "12:00"), "Kit", [slot("10:00", "11:00")])


def test_back_to_back_booking_is_allowed():
    check_no_overlap(slot("11:00", "12:00"), "Kit", [slot("10:00", "11:00")])
    check_no_overlap(slot("09:00", "10:00"), "Kit", [slot("10:00", "11:00")])


# ---------- key rule LRB-5: 2 hours per student per day ----------


def test_booking_up_to_exactly_two_hours_is_allowed():
    check_daily_limit(slot("10:00", "11:00"), "student", THURSDAY, minutes_already_booked=60)


def test_booking_over_two_hours_is_rejected_with_minutes_left():
    expected = "You have 30 minutes left on Thursday"
    with pytest.raises(BookingError, match=expected):
        check_daily_limit(slot("10:00", "11:00"), "student", THURSDAY, minutes_already_booked=90)


def test_teaching_assistant_has_no_daily_limit():
    check_daily_limit(slot("08:00", "12:00"), "ta", THURSDAY, minutes_already_booked=0)


def test_single_booking_longer_than_two_hours_is_rejected():
    with pytest.raises(BookingError, match="at most 2 hours"):
        check_daily_limit(slot("08:00", "10:30"), "student", THURSDAY, 0)


# ---------- the other rules, through validate_booking ----------


@pytest.mark.parametrize(
    "req, message",
    [
        (request("10:00", "11:00", day=date(2030, 1, 6)), "today or a future date"),
        (request("15:00", "14:00"), "End time must be after start time"),
        (request("07:00", "08:00"), "between 08:00 and 20:00"),
        (request("19:30", "20:30"), "between 08:00 and 20:00"),
        (request("10:00", "11:00", status="out_of_service"), "out of service"),
    ],
)
def test_invalid_requests_are_rejected(req, message):
    with pytest.raises(BookingError, match=message):
        validate_booking(req, ResourceDay(), TODAY)


def test_blocked_slot_cannot_be_booked():
    calendar = ResourceDay(blocks=(Block(slot("09:00", "11:00"), "Lecture"),))
    with pytest.raises(BookingError, match=r"unavailable from 09:00 to 11:00 \(Lecture\)"):
        validate_booking(request("10:00", "11:00"), calendar, TODAY)


def test_valid_request_passes_every_rule():
    calendar = ResourceDay(taken_slots=(slot("08:00", "09:00"),), minutes_already_booked=60)
    validate_booking(request("09:00", "10:00"), calendar, TODAY)


def test_booking_today_is_allowed():
    validate_booking(request("10:00", "11:00", day=TODAY), ResourceDay(), TODAY)


@pytest.mark.parametrize(
    "minutes, text",
    [
        (0, "0 minutes"),
        (30, "30 minutes"),
        (60, "1 hour"),
        (90, "1 hour 30 minutes"),
        (120, "2 hours"),
        (-15, "0 minutes"),
    ],
)
def test_format_duration(minutes, text):
    assert format_duration(minutes) == text


def test_slot_minutes():
    assert slot("10:00", "11:30").minutes == 90


@pytest.mark.parametrize("text", ["", "2030-13-01", None])
def test_parse_day_rejects_bad_input(text):
    with pytest.raises(BookingError, match="valid date"):
        parse_day(text)


def test_parse_day_and_time_accept_form_values():
    assert parse_day("2030-01-10") == THURSDAY
    assert parse_time("14:30") == time(14, 30)


def test_parse_time_rejects_bad_input():
    with pytest.raises(BookingError, match="valid time"):
        parse_time("25:99")
