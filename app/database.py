import sqlite3
from pathlib import Path
from .config import DB_PATH

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            root TEXT NOT NULL,
            created_at TEXT NOT NULL,
            file_count INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action_type TEXT NOT NULL,
            source TEXT NOT NULL,
            destination TEXT,
            created_at TEXT NOT NULL,
            undone INTEGER NOT NULL DEFAULT 0
        );
        """)

def add_scan(root, created_at, file_count):
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO scans(root, created_at, file_count) VALUES (?, ?, ?)",
            (root, created_at, file_count),
        )
        return cur.lastrowid

def add_action(action_type, source, destination, created_at):
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO actions(action_type, source, destination, created_at) VALUES (?, ?, ?, ?)",
            (action_type, source, destination, created_at),
        )
        return cur.lastrowid

def mark_undone(action_id):
    with connect() as conn:
        conn.execute("UPDATE actions SET undone=1 WHERE id=?", (action_id,))
