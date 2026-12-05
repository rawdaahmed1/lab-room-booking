from datetime import date, time

from behave import given, then, when

from lrb import repository as repo
from lrb.booking import BookingError, Slot
from lrb.services.bookings import book, cancel

# A fixed future Thursday, so the scenarios never become "in the past".
THURSDAY = date(2030, 1, 10)
TODAY = date(2030, 1, 7)


def make_slot(start, end):
    return Slot(time.fromisoformat(start), time.fromisoformat(end))


def resource_id(context, name):
    return repo.get_resource_by_name(context.conn, name)["id"]


def try_to_book(context, user, name, start, end):
    try:
        context.last_booking = book(
            context.conn, user, resource_id(context, name), THURSDAY, make_slot(start, end), TODAY
        )
        context.error = None
    except BookingError as error:
        context.last_booking = None
        context.error = str(error)


@given('I am signed in as "{username}"')
def step_logged_in(context, username):
    context.user = repo.get_user_by_username(context.conn, username)


@given('"{username}" has booked "{name}" on Thursday from "{start}" to "{end}"')
def step_other_has_booked(context, username, name, start, end):
    other = repo.get_user_by_username(context.conn, username)
    try_to_book(context, other, name, start, end)
    assert context.error is None, context.error


@given('I have booked "{name}" on Thursday from "{start}" to "{end}"')
def step_i_have_booked(context, name, start, end):
    try_to_book(context, context.user, name, start, end)
    assert context.error is None, context.error


@given("I cancel that booking")
def step_cancel(context):
    cancel(context.conn, context.user, context.last_booking)


@when('I book "{name}" on Thursday from "{start}" to "{end}"')
def step_book(context, name, start, end):
    try_to_book(context, context.user, name, start, end)


@then("the booking is confirmed")
def step_confirmed(context):
    assert context.error is None, context.error
    assert context.last_booking is not None


@then('the booking is refused with "{message}"')
def step_refused(context, message):
    assert context.error == message, context.error


@then('"{name}" is busy on Thursday from "{start}" to "{end}"')
def step_busy(context, name, start, end):
    taken = repo.taken_slots(context.conn, resource_id(context, name), THURSDAY)
    assert make_slot(start, end) in taken, taken
