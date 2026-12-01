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
            created_at TEXT NOT NULL,
            resolved_at TEXT,
            resolution_time_hours REAL,
            resolution_bucket TEXT
        )
    """)

    columns = connection.execute(
        "PRAGMA table_info(tickets)"
    ).fetchall()

    column_names = [
        column["name"]
        for column in columns
    ]

    required_columns = {
        "employee_name": "TEXT",
        "resolved_at": "TEXT",
        "resolution_time_hours": "REAL",
        "resolution_bucket": "TEXT"
    }

    for column_name, column_type in required_columns.items():

        if column_name not in column_names:

            if column_name == "employee_name":
                connection.execute("""
                    ALTER TABLE tickets
                    ADD COLUMN employee_name TEXT
                    NOT NULL DEFAULT 'Unknown'
                """)
            else:
                connection.execute(
                    f"""
                    ALTER TABLE tickets
                    ADD COLUMN {column_name} {column_type}
                    """
                )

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
            created_at,
            resolved_at,
            resolution_time_hours,
            resolution_bucket
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
        created_at,
        None,
        None,
        None
    ))

    connection.commit()
    ticket_id = cursor.lastrowid
    connection.close()

    return ticket_id


def resolve_ticket(ticket_id):
    connection = get_connection()

    ticket = connection.execute("""
        SELECT created_at
        FROM tickets
        WHERE id = ?
    """, (ticket_id,)).fetchone()

    if ticket is None:
        connection.close()
        return False

    created_time = datetime.strptime(
        ticket["created_at"],
        "%Y-%m-%d %H:%M:%S"
    )

    resolved_time = datetime.now()

    resolution_time_hours = round(
        (resolved_time - created_time).total_seconds() / 3600,
        2
    )

    if resolution_time_hours <= 24:
        resolution_bucket = "Within 24 Hours"
    elif resolution_time_hours <= 48:
        resolution_bucket = "Within 48 Hours"
    else:
        resolution_bucket = "After 48 Hours"

    connection.execute("""
        UPDATE tickets
        SET status = ?,
            resolved_at = ?,
            resolution_time_hours = ?,
            resolution_bucket = ?
        WHERE id = ?
    """, (
        "Resolved",
        resolved_time.strftime("%Y-%m-%d %H:%M:%S"),
        resolution_time_hours,
        resolution_bucket,
        ticket_id
    ))

    connection.commit()
    connection.close()

    return True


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


def get_resolved_tickets_by_bucket(bucket):
    connection = get_connection()

    tickets = connection.execute("""
        SELECT
            id,
            ticket_id,
            employee_name,
            title,
            category,
            priority,
            status,
            resolved_at,
            resolution_time_hours
        FROM tickets
        WHERE status = 'Resolved'
        AND resolution_bucket = ?
        ORDER BY resolved_at DESC
    """, (bucket,)).fetchall()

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


def get_resolution_metrics():
    connection = get_connection()

    total_resolved = connection.execute("""
        SELECT COUNT(*) AS total
        FROM tickets
        WHERE status = 'Resolved'
    """).fetchone()["total"]

    within_24_hours = connection.execute("""
        SELECT COUNT(*) AS total
        FROM tickets
        WHERE resolution_bucket = 'Within 24 Hours'
    """).fetchone()["total"]

    within_48_hours = connection.execute("""
        SELECT COUNT(*) AS total
        FROM tickets
        WHERE resolution_bucket = 'Within 48 Hours'
    """).fetchone()["total"]

    after_48_hours = connection.execute("""
        SELECT COUNT(*) AS total
        FROM tickets
        WHERE resolution_bucket = 'After 48 Hours'
    """).fetchone()["total"]

    average_resolution_time = connection.execute("""
        SELECT AVG(resolution_time_hours) AS average
        FROM tickets
        WHERE status = 'Resolved'
    """).fetchone()["average"]

    connection.close()

    return {
        "total_resolved": total_resolved,
        "within_24_hours": within_24_hours,
        "within_48_hours": within_48_hours,
        "after_48_hours": after_48_hours,
        "average_resolution_time": round(
            average_resolution_time or 0,
            2
        )
    }

def escalate_ticket(ticket_id):
    connection = get_connection()

    connection.execute("""
        UPDATE tickets
        SET status = ?
        WHERE id = ?
    """, (
        "Escalated to Human",
        ticket_id
    ))

    connection.commit()
    connection.close()


def get_escalated_ticket_count():
    connection = get_connection()

    result = connection.execute("""
        SELECT COUNT(*) AS total
        FROM tickets
        WHERE status = 'Escalated to Human'
    """).fetchone()

    connection.close()

    return result["total"]

def create_database():
    create_table()


if __name__ == "__main__":
    create_table()
    print("Database table created successfully.")

def get_resolved_tickets_last_7_days():
    connection = get_connection()

    tickets = connection.execute("""
        SELECT
            id,
            ticket_id,
            employee_name,
            title,
            category,
            priority,
            status,
            resolved_at,
            resolution_time_hours
        FROM tickets
        WHERE status = 'Resolved'
        AND resolved_at IS NOT NULL
        AND datetime(resolved_at) >= datetime('now', '-7 days')
        ORDER BY resolved_at DESC
    """).fetchall()

    connection.close()

    return tickets

def get_all_tickets():
    connection = get_connection()

    tickets = connection.execute("""
        SELECT *
        FROM tickets
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return tickets