from flask import Flask, render_template, request
from time import perf_counter
from classifier import classify_ticket
from database import get_average_confidence
from database import (
    create_table,
    save_ticket,
    get_recent_tickets,
    get_ticket_count,
    get_average_confidence
)


app = Flask(__name__)

create_table()


@app.route("/", methods=["GET", "POST"])
def m1_home():

    result = None
    processing_time = 0

    if request.method == "POST":

        start_time = perf_counter()

        employee_name = request.form.get(
            "employee_name",
            ""
        ).strip()

        requester_email = request.form.get(
            "requester_email",
            ""
        ).strip()

        department = request.form.get(
            "department",
            ""
        ).strip()

        title = request.form.get(
            "title",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()

        if not all([
            employee_name,
            requester_email,
            department,
            title,
            description
        ]):

            result = {
                "error": "Please fill in all required fields."
            }

        else:

            (
                category,
                sub_category,
                severity,
                priority,
                confidence
            ) = classify_ticket(description)

            ticket_id = save_ticket(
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
            )

            processing_time = round(
                perf_counter() - start_time,
                2
            )

            result = {
                "ticket_id": f"{ticket_id:04d}",
                "employee_name": employee_name,
                "requester_email": requester_email,
                "department": department,
                "title": title,
                "description": description,
                "category": category,
                "sub_category": sub_category,
                "severity": severity,
                "priority": priority,
                "confidence": confidence,
                "status": "Classified"
            }

    return render_template(
        "m1.html",
        result=result,
        recent_tickets=get_recent_tickets(),
        total_tickets=get_ticket_count(),
        average_confidence=get_average_confidence(),
        processing_time=processing_time
    )


@app.route("/analytics")
def analytics():

    return render_template(
        "analytics.html",
        total_tickets=get_ticket_count(),
        average_confidence=get_average_confidence()
    )


@app.route("/dashboard")
def dashboard():

    return render_template(
        "dashboard.html"
    )


@app.route("/api/stats")
def stats():
    import sqlite3

    connection = sqlite3.connect("tickets.db")
    connection.row_factory = sqlite3.Row

    severity_rows = connection.execute("""
        SELECT severity, COUNT(*) AS total
        FROM tickets
        GROUP BY severity
    """).fetchall()

    priority_rows = connection.execute("""
        SELECT priority, COUNT(*) AS total
        FROM tickets
        GROUP BY priority
    """).fetchall()

    category_rows = connection.execute("""
        SELECT category, COUNT(*) AS total
        FROM tickets
        GROUP BY category
    """).fetchall()

    connection.close()

    return {
        "average_confidence": get_average_confidence(),
        "severity": {
            row["severity"]: row["total"]
            for row in severity_rows
        },

        "priority": {
            row["priority"]: row["total"]
            for row in priority_rows
        },

        "category": {
            row["category"]: row["total"]
            for row in category_rows
        }
    }

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )