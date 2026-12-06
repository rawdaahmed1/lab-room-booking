from datetime import date, time

from behave import given

from lrb import repository as repo
from lrb.booking import Slot
from lrb.services.admin import block_slot

THURSDAY = date(2030, 1, 10)
TODAY = date(2030, 1, 7)


@given('the lab admin has blocked "{name}" on Thursday from "{start}" to "{end}" for "{reason}"')
def step_admin_blocked(context, name, start, end, reason):
    resource = repo.get_resource_by_name(context.conn, name)
    slot = Slot(time.fromisoformat(start), time.fromisoformat(end))
    block_slot(context.conn, resource["id"], THURSDAY, slot, reason, TODAY)
