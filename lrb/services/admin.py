"""E4 Admin Control: manage the catalogue and block slots."""

from .. import repository as repo
from ..booking import BookingError, check_date, check_time_range
from ..db import RESOURCE_TYPES


def block_slot(conn, resource_id, day, slot, reason, today):
    """Close a slot for a lecture or maintenance. Bookings in that slot are cancelled.

    Returns the number of cancelled bookings.
    """
    if repo.get_resource(conn, resource_id) is None:
        raise BookingError("Resource not found")
    if not reason.strip():
        raise BookingError("Please give a reason, e.g. Lecture or Maintenance")
    check_date(day, today)
    check_time_range(slot)
    repo.insert_block(conn, resource_id, day, slot, reason.strip())
    return repo.cancel_overlapping_bookings(conn, resource_id, day, slot)


def add_resource(conn, name, kind, location, details):
    name, location = name.strip(), location.strip()
    if not name or not location:
        raise BookingError("Name and location are required")
    if kind not in RESOURCE_TYPES:
        raise BookingError("Unknown resource type")
    if repo.get_resource_by_name(conn, name):
        raise BookingError(f"A resource called {name} already exists")
    return repo.add_resource(conn, name, kind, location, details.strip())
