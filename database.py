"""
database.py
------------
Handles everything related to the database:
- Opening the connection to SQLite
- Creating the table (if it doesn't exist yet)

Why keep this in its own file?
Because if you ever want to swap SQLite for another database
(e.g. PostgreSQL), you only need to change this file — the rest of the
program stays the same.
"""

import os
import sqlite3

# Path to the database file (lives in the same folder as the project)
DB_PATH = os.path.join(os.path.dirname(__file__), "yard.db")


def connect():
    """
    Opens and returns a connection to the SQLite database.
    row_factory = sqlite3.Row lets you access columns by name,
    e.g. row["container_number"], instead of only by index row[0].
    """
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    """
    Creates the 'containers' table if it doesn't exist yet.
    This is safe to run every time the program starts —
    "IF NOT EXISTS" prevents existing data from being wiped.
    """
    connection = connect()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS containers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            container_number TEXT NOT NULL UNIQUE,
            type TEXT NOT NULL,
            client_vessel TEXT,
            block TEXT,
            row TEXT,
            tier TEXT,
            status TEXT NOT NULL DEFAULT 'Waiting',
            entry_date TEXT NOT NULL,
            exit_date TEXT,
            notes TEXT
        )
    """)

    connection.commit()
    connection.close()
