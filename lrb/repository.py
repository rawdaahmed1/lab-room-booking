"""All SQL lives here. Dates are stored as 'YYYY-MM-DD', times as 'HH:MM'."""

from datetime import time

from .booking import Block, Slot


def _time(text):
    return time.fromisoformat(text)


def _slot(row):
    return Slot(_time(row["start"]), _time(row["end"]))


# ---------- users ----------


def get_user_by_username(conn, username):
    return conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()


def get_user(conn, user_id):
    return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


# ---------- resources ----------


def list_resources(conn, kind=None):
    if kind:
        return conn.execute(
            "SELECT * FROM resources WHERE type = ? ORDER BY name", (kind,)
        ).fetchall()
    return conn.execute("SELECT * FROM resources ORDER BY type, name").fetchall()


def get_resource(conn, resource_id):
    return conn.execute("SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()


def get_resource_by_name(conn, name):
    return conn.execute("SELECT * FROM resources WHERE name = ?", (name,)).fetchone()


def add_resource(conn, name, kind, location, details):
    cursor = conn.execute(
        "INSERT INTO resources (name, type, location, details) VALUES (?, ?, ?, ?)",
        (name, kind, location, details),
    )
    conn.commit()
    return cursor.lastrowid


def set_resource_status(conn, resource_id, status):
    conn.execute("UPDATE resources SET status = ? WHERE id = ?", (status, resource_id))
    conn.commit()


# ---------- bookings ----------


def taken_slots(conn, resource_id, day):
    rows = conn.execute(
        "SELECT start, end FROM bookings WHERE resource_id = ? AND day = ? AND status = 'active'",
        (resource_id, day.isoformat()),
    ).fetchall()
    return tuple(_slot(row) for row in rows)


def minutes_booked_by_user(conn, user_id, day):
    rows = conn.execute(
        "SELECT start, end FROM bookings WHERE user_id = ? AND day = ? AND status = 'active'",
        (user_id, day.isoformat()),
    ).fetchall()
    return sum(_slot(row).minutes for row in rows)


def insert_booking(conn, resource_id, user_id, day, slot):
    cursor = conn.execute(
        "INSERT INTO bookings (resource_id, user_id, day, start, end) VALUES (?, ?, ?, ?, ?)",
        (resource_id, user_id, day.isoformat(), f"{slot.start:%H:%M}", f"{slot.end:%H:%M}"),
    )
    conn.commit()
    return cursor.lastrowid


def get_booking(conn, booking_id):
    return conn.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()


def cancel_booking(conn, booking_id):
    conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
    conn.commit()


def bookings_for_user(conn, user_id):
    return conn.execute(
        """SELECT b.*, r.name AS resource_name FROM bookings b
           JOIN resources r ON r.id = b.resource_id
           WHERE b.user_id = ? ORDER BY b.day, b.start""",
        (user_id,),
    ).fetchall()


def bookings_on_day(conn, day):
    return conn.execute(
        """SELECT b.*, r.name AS resource_name, u.full_name FROM bookings b
           JOIN resources r ON r.id = b.resource_id
           JOIN users u ON u.id = b.user_id
           WHERE b.day = ? AND b.status = 'active' ORDER BY b.start, r.name""",
        (day.isoformat(),),
    ).fetchall()


def cancel_overlapping_bookings(conn, resource_id, day, slot):
    cancelled = 0
    rows = conn.execute(
        "SELECT * FROM bookings WHERE resource_id = ? AND day = ? AND status = 'active'",
        (resource_id, day.isoformat()),
    ).fetchall()
    for row in rows:
        if _slot(row).overlaps(slot):
            conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (row["id"],))
            cancelled += 1
    conn.commit()
    return cancelled


# ---------- blocks ----------


def blocks_for_resource(conn, resource_id, day):
    rows = conn.execute(
        "SELECT start, end, reason FROM blocks WHERE resource_id = ? AND day = ?",
        (resource_id, day.isoformat()),
    ).fetchall()
    return tuple(Block(_slot(row), row["reason"]) for row in rows)


def insert_block(conn, resource_id, day, slot, reason):
    conn.execute(
        "INSERT INTO blocks (resource_id, day, start, end, reason) VALUES (?, ?, ?, ?, ?)",
        (resource_id, day.isoformat(), f"{slot.start:%H:%M}", f"{slot.end:%H:%M}", reason),
    )
    conn.commit()
