"""
operations.py
------------
This is where the business rules live: the functions that actually do
the work of registering, searching, updating and generating statistics
for the containers in the yard.

Each function opens its own connection and closes it at the end. This is
good practice for small programs: it avoids leaving "dangling" open
connections.
"""

import sqlite3
from datetime import datetime

import database

# Possible statuses of a container in the yard.
# Using a fixed list prevents typos (e.g. "Stord" instead of "Stored").
VALID_STATUSES = ["Waiting", "Stored", "In Transit", "Loaded/Departed"]


def current_time():
    """Returns the current date/time formatted as text."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def register_container(number, type, client_vessel, block, row, tier, notes=""):
    """
    Adds a new container to the yard.
    Returns (True, message) on success, or (False, message) on error.
    """
    connection = database.connect()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO containers
                (container_number, type, client_vessel, block, row, tier, status, entry_date, notes)
            VALUES (?, ?, ?, ?, ?, ?, 'Waiting', ?, ?)
        """,
            (
                number.upper(),
                type,
                client_vessel,
                block.upper(),
                row.upper(),
                tier,
                current_time(),
                notes,
            ),
        )

        connection.commit()
        return True, f"Container {number.upper()} registered successfully."

    except sqlite3.IntegrityError:
        # This happens if the container number already exists (UNIQUE field)
        return False, f"A container with number {number.upper()} is already registered."

    finally:
        # 'finally' guarantees the connection always closes, even on error
        connection.close()


def list_containers(status=None, block=None):
    """
    Lists containers, with optional filters by status and/or block.
    If no filter is given, lists all of them.
    """
    connection = database.connect()
    cursor = connection.cursor()

    query = "SELECT * FROM containers WHERE 1=1"
    parameters = []

    if status:
        query += " AND status = ?"
        parameters.append(status)

    if block:
        query += " AND block = ?"
        parameters.append(block.upper())

    query += " ORDER BY entry_date DESC"

    cursor.execute(query, parameters)
    results = cursor.fetchall()
    connection.close()
    return results


def search_container(number):
    """Looks up a single container by number. Returns None if not found."""
    connection = database.connect()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT * FROM containers WHERE container_number = ?", (number.upper(),)
    )
    result = cursor.fetchone()
    connection.close()
    return result


def update_status(number, new_status):
    """Updates a container's status (e.g. from 'Waiting' to 'Stored')."""
    if new_status not in VALID_STATUSES:
        return False, f"Invalid status. Use one of: {', '.join(VALID_STATUSES)}"

    connection = database.connect()
    cursor = connection.cursor()

    # If the new status is "departed", also record the exit date
    if new_status == "Loaded/Departed":
        cursor.execute(
            """
            UPDATE containers SET status = ?, exit_date = ?
            WHERE container_number = ?
        """,
            (new_status, current_time(), number.upper()),
        )
    else:
        cursor.execute(
            """
            UPDATE containers SET status = ?
            WHERE container_number = ?
        """,
            (new_status, number.upper()),
        )

    affected_rows = cursor.rowcount
    connection.commit()
    connection.close()

    if affected_rows == 0:
        return False, f"Container {number.upper()} not found."
    return True, f"Container {number.upper()} status updated to '{new_status}'."


def update_position(number, block, row, tier):
    """Moves a container to a new position in the yard."""
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE containers SET block = ?, row = ?, tier = ?
        WHERE container_number = ?
    """,
        (block.upper(), row.upper(), tier, number.upper()),
    )

    affected_rows = cursor.rowcount
    connection.commit()
    connection.close()

    if affected_rows == 0:
        return False, f"Container {number.upper()} not found."
    return (
        True,
        f"Container {number.upper()} moved to Block {block.upper()}, Row {row.upper()}, Tier {tier}.",
    )


def statistics():
    """
    Builds a summary of the yard: total containers by status and by block.
    Returns a dictionary with this information.
    """
    connection = database.connect()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM containers")
    total = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT status, COUNT(*) as quantity
        FROM containers
        GROUP BY status
    """)
    by_status = cursor.fetchall()

    cursor.execute("""
        SELECT block, COUNT(*) as quantity
        FROM containers
        WHERE status != 'Loaded/Departed'
        GROUP BY block
        ORDER BY quantity DESC
    """)
    by_block = cursor.fetchall()

    connection.close()
    return {
        "total": total,
        "by_status": by_status,
        "by_block": by_block,
    }
