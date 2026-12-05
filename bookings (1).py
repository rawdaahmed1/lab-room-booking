"""E2 Book a Slot and E3 My Bookings: create and cancel bookings."""

from .. import repository as repo
from ..booking import BookingError, BookingRequest, ResourceDay, validate_booking


def book(conn, user, resource_id, day, slot, today):
    """Create a booking if every rule passes. Returns the new booking id."""
    resource = repo.get_resource(conn, resource_id)
    if resource is None:
        raise BookingError("Resource not found")
    request = BookingRequest(
        resource_name=resource["name"],
        resource_status=resource["status"],
        day=day,
        slot=slot,
        role=user["role"],
    )
    calendar = ResourceDay(
        taken_slots=repo.taken_slots(conn, resource_id, day),
        blocks=repo.blocks_for_resource(conn, resource_id, day),
        minutes_already_booked=repo.minutes_booked_by_user(conn, user["id"], day),
    )
    validate_booking(request, calendar, today)
    return repo.insert_booking(conn, resource_id, user["id"], day, slot)


def cancel(conn, user, booking_id):
    """A user cancels one of their own bookings; the admin may cancel any booking."""
    booking = repo.get_booking(conn, booking_id)
    if booking is None:
        raise BookingError("Booking not found")
    if booking["user_id"] != user["id"] and user["role"] != "admin":
        raise BookingError("You can only cancel your own bookings")
    if booking["status"] == "cancelled":
        raise BookingError("This booking is already cancelled")
    repo.cancel_booking(conn, booking_id)
