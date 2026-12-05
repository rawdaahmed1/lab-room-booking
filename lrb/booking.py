"""Booking rules of the Lab & Room Booking System.

This module is pure Python: it knows nothing about Flask or the database,
so every rule can be unit-tested on its own (TDD).

Key rules of the project idea:
  * LRB-4  No two active bookings of the same resource may overlap.
           Back-to-back bookings (10:00-11:00 then 11:00-12:00) are allowed.
  * LRB-5  A student may book at most 2 hours per day.
           Cancelled bookings do not count.
"""

from dataclasses import dataclass
from datetime import date, time

OPENING_TIME = time(8, 0)
CLOSING_TIME = time(20, 0)
MAX_STUDENT_MINUTES_PER_DAY = 120
LIMITED_ROLE = "student"
OUT_OF_SERVICE = "out_of_service"


class BookingError(Exception):
    """Raised when a booking request breaks one of the rules."""


@dataclass(frozen=True)
class Slot:
    """A time interval on one day: start is included, end is excluded."""

    start: time
    end: time

    @property
    def minutes(self):
        return to_minutes(self.end) - to_minutes(self.start)

    def overlaps(self, other):
        # Two intervals overlap when each one starts before the other ends.
        # Using "<" (not "<=") is what allows back-to-back bookings.
        return self.start < other.end and other.start < self.end

    def label(self):
        return f"{self.start:%H:%M} to {self.end:%H:%M}"


@dataclass(frozen=True)
class Block:
    """A slot the lab admin has closed, e.g. for a lecture or maintenance."""

    slot: Slot
    reason: str


def parse_day(text):
    """Turn '2030-01-10' from a form into a date, or raise BookingError."""
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        raise BookingError("Please choose a valid date") from None


def parse_time(text):
    """Turn '14:30' from a form into a time, or raise BookingError."""
    try:
        return time.fromisoformat(text)
    except (TypeError, ValueError):
        raise BookingError("Please choose a valid time") from None


def to_minutes(value):
    return value.hour * 60 + value.minute


def format_duration(minutes):
    """120 -> '2 hours', 90 -> '1 hour 30 minutes', 30 -> '30 minutes'."""
    hours, rest = divmod(max(minutes, 0), 60)
    parts = []
    if hours:
        parts.append(f"{hours} hour" + ("s" if hours > 1 else ""))
    if rest or not hours:
        parts.append(f"{rest} minutes")
    return " ".join(parts)


def check_date(day, today):
    if day < today:
        raise BookingError("Please choose today or a future date")


def check_time_range(slot):
    if slot.end <= slot.start:
        raise BookingError("End time must be after start time")
    if slot.start < OPENING_TIME or slot.end > CLOSING_TIME:
        raise BookingError("Bookings are only possible between 08:00 and 20:00")


def check_in_service(resource_name, status):
    if status == OUT_OF_SERVICE:
        raise BookingError(f"{resource_name} is out of service")


def check_not_blocked(slot, resource_name, blocks):
    for block in blocks:
        if slot.overlaps(block.slot):
            raise BookingError(
                f"{resource_name} is unavailable from {block.slot.label()} ({block.reason})"
            )


def check_no_overlap(slot, resource_name, taken_slots):
    """Key rule LRB-4: a resource cannot be booked twice at the same time."""
    for taken in taken_slots:
        if slot.overlaps(taken):
            raise BookingError(f"{resource_name} is already booked from {taken.label()}")


def check_daily_limit(slot, role, day, minutes_already_booked):
    """Key rule LRB-5: a student may book at most 2 hours per day."""
    if role != LIMITED_ROLE:
        return
    minutes_left = MAX_STUDENT_MINUTES_PER_DAY - minutes_already_booked
    if slot.minutes > minutes_left:
        raise BookingError(
            "You can book at most 2 hours per day. "
            f"You have {format_duration(minutes_left)} left on {day:%A}"
        )


@dataclass(frozen=True)
class BookingRequest:
    resource_name: str
    resource_status: str
    day: date
    slot: Slot
    role: str


@dataclass(frozen=True)
class ResourceDay:
    """What is already on the resource's calendar for the requested day."""

    taken_slots: tuple = ()
    blocks: tuple = ()
    minutes_already_booked: int = 0


def validate_booking(request, calendar, today):
    """Run every rule in order. Raises BookingError on the first broken rule."""
    check_date(request.day, today)
    check_time_range(request.slot)
    check_in_service(request.resource_name, request.resource_status)
    check_not_blocked(request.slot, request.resource_name, calendar.blocks)
    check_no_overlap(request.slot, request.resource_name, calendar.taken_slots)
    check_daily_limit(request.slot, request.role, request.day, calendar.minutes_already_booked)
