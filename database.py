import sqlite3
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tickets.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT UNIQUE NOT NULL,
            employee_name TEXT NOT NULL DEFAULT 'Unknown',
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            requester_email TEXT NOT NULL,
            department TEXT NOT NULL,
            category TEXT NOT NULL,
            sub_category TEXT NOT NULL,
            severity TEXT NOT NULL,
            priority TEXT NOT NULL,
            confidence INTEGER NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    columns = connection.execute(
        "PRAGMA table_info(tickets)"
    ).fetchall()

    column_names = [
        column["name"]
        for column in columns
    ]

    if "employee_name" not in column_names:
        connection.execute("""
            ALTER TABLE tickets
            ADD COLUMN employee_name TEXT
            NOT NULL DEFAULT 'Unknown'
        """)

    connection.commit()
    connection.close()


def save_ticket(
    employee_name,
    title,
    description,
    requester_email,
    department,
    category,
    sub_category,
    severity,
    priority,
    confidence
):
    connection = get_connection()

    ticket_code = "T-" + datetime.now().strftime(
        "%Y%m%d%H%M%S%f"
    )

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor = connection.execute("""
        INSERT INTO tickets (
            ticket_id,
            employee_name,
            title,
            description,
            requester_email,
            department,
            category,
            sub_category,
            severity,
            priority,
            confidence,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        ticket_code,
        employee_name,
        title,
        description,
        requester_email,
        department,
        category,
        sub_category,
        severity,
        priority,
        confidence,
        "Classified",
        created_at
    ))

    connection.commit()

    ticket_id = cursor.lastrowid

    connection.close()

    return ticket_id


def get_recent_tickets(limit=5):
    connection = get_connection()

    tickets = connection.execute("""
        SELECT *
        FROM tickets
        ORDER BY id DESC
        LIMIT ?
    """, (limit,)).fetchall()

    connection.close()

    return tickets


def get_ticket_count():
    connection = get_connection()

    result = connection.execute("""
        SELECT COUNT(*) AS total
        FROM tickets
    """).fetchone()

    connection.close()

    return result["total"]


def get_average_confidence():
    connection = get_connection()

    result = connection.execute("""
        SELECT AVG(confidence) AS average
        FROM tickets
    """).fetchone()

    connection.close()

    return round(result["average"] or 0, 1)


def create_database():
    create_table()


if __name__ == "__main__":
    create_table()
    print("Database table created successfully.")