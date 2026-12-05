"""E1 Find a Resource: free/busy hours of every resource on one day."""

from datetime import time

from .. import repository as repo
from ..booking import CLOSING_TIME, OPENING_TIME, Slot


def hours_of_day():
    return list(range(OPENING_TIME.hour, CLOSING_TIME.hour))


def availability(conn, day, kind=None):
    """One row per resource, one cell per opening hour: free, busy, blocked or out."""
    rows = []
    for resource in repo.list_resources(conn, kind):
        taken = repo.taken_slots(conn, resource["id"], day)
        blocks = repo.blocks_for_resource(conn, resource["id"], day)
        cells = []
        for hour in hours_of_day():
            hour_slot = Slot(time(hour, 0), time(hour + 1, 0))
            cells.append((hour, cell_state(resource["status"], hour_slot, taken, blocks)))
        rows.append({"resource": resource, "cells": cells})
    return rows


def cell_state(status, hour_slot, taken, blocks):
    """Returns (css class, short text, long text) for one hour of one resource."""
    if status == "out_of_service":
        return ("out", "—", "Out of service")
    for block in blocks:
        if hour_slot.overlaps(block.slot):
            return ("blocked", block.reason, f"Unavailable – {block.reason}")
    for slot in taken:
        if hour_slot.overlaps(slot):
            return ("busy", "Busy", f"Busy {slot.label()}")
    return ("free", "Free", "Free")
