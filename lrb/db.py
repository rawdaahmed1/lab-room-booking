"""SQLite connection, schema and demo data."""

import sqlite3
from pathlib import Path

from flask import current_app, g
from werkzeug.security import generate_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('student', 'ta', 'admin'))
);
CREATE TABLE IF NOT EXISTS resources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('room', 'pc', 'kit')),
    location TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'active'
);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER NOT NULL REFERENCES resources(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    day TEXT NOT NULL,
    start TEXT NOT NULL,
    end TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
);
CREATE TABLE IF NOT EXISTS blocks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id INTEGER NOT NULL REFERENCES resources(id),
    day TEXT NOT NULL,
    start TEXT NOT NULL,
    end TEXT NOT NULL,
    reason TEXT NOT NULL
);
"""

RESOURCE_TYPES = {"room": "Rooms", "pc": "Lab PCs", "kit": "Hardware kits"}

DEMO_USERS = [
    ("student1", "student123", "Sara Ali", "student"),
    ("student2", "student123", "Omar Adel", "student"),
    ("ta1", "ta123", "Mona Hassan (TA)", "ta"),
    ("admin", "admin123", "Lab Admin", "admin"),
]


def demo_resources():
    rooms = [
        (f"Project Room {n}", "room", "Building B, 2nd floor", "Capacity 6, whiteboard, screen")
        for n in range(1, 5)
    ]
    pcs = [(f"Lab PC-0{n}", "pc", "Lab 3", "Windows 11, Python, VS Code") for n in range(1, 7)]
    kits = [
        (f"Arduino Kit 0{n}", "kit", "Electronics store", "Arduino Uno, breadboard, sensors")
        for n in range(1, 5)
    ]
    return rooms + pcs + kits


def connect(path):
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        seed(conn)
    conn.commit()


def seed(conn):
    for username, password, full_name, role in DEMO_USERS:
        conn.execute(
            "INSERT INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
            (username, generate_password_hash(password), full_name, role),
        )
    for name, kind, location, details in demo_resources():
        conn.execute(
            "INSERT INTO resources (name, type, location, details) VALUES (?, ?, ?, ?)",
            (name, kind, location, details),
        )
    conn.execute("UPDATE resources SET status = 'out_of_service' WHERE name = 'Arduino Kit 04'")


def create_database(path):
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = connect(path)
    init_db(conn)
    conn.close()


def get_db():
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def close_db(_error=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()
