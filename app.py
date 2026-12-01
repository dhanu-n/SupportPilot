from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for
)

from time import perf_counter

from classifier import classify_ticket
from rag.pipeline import run_rag_pipeline

from database import (
    create_table,
    save_ticket,
    resolve_ticket,
    escalate_ticket,
    get_all_tickets,
    get_ticket_count,
    get_average_confidence,
    get_resolution_metrics,
    get_resolved_tickets_by_bucket,
    get_resolved_tickets_last_7_days,
    get_escalated_ticket_count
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

            combined_text = f"{title} {description}"

            (
                category,
                sub_category,
                severity,
                priority,
                confidence
            ) = classify_ticket(combined_text)

            rag_ticket = {
                "ticket_id": None,
                "title": title,
                "description": description,
                "category": category,
                "priority": priority
            }

            rag_result = run_rag_pipeline(rag_ticket)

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

            if (
                rag_result["resolution_status"]
                == "ESCALATED_TO_HUMAN"
            ):
                escalate_ticket(ticket_id)
                ticket_status = "Escalated to Human"
            else:
                ticket_status = "Pending"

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
                "status": ticket_status,
                "rag_analysis": rag_result["analysis"],
                "retrieved_documents": rag_result["documents"],
                "context": rag_result["context"],
                "resolution": rag_result["resolution"],
                "sources": rag_result["sources"],
                "resolution_status": rag_result["resolution_status"],
                "workflow_status": rag_result["workflow_status"]
            }

    return render_template(
        "m1.html",
        result=result,
        recent_tickets=get_all_tickets(),
        total_tickets=get_ticket_count(),
        average_confidence=get_average_confidence(),
        processing_time=processing_time
    )


@app.route(
    "/resolve/<int:ticket_id>",
    methods=["POST"]
)
def resolve_ticket_route(ticket_id):

    resolve_ticket(ticket_id)

    return redirect(
        url_for("m1_home")
    )


@app.route("/analytics")
def analytics():

    return render_template(
        "analytics.html",
        total_tickets=get_ticket_count(),
        average_confidence=get_average_confidence(),
        resolution_metrics=get_resolution_metrics(),
        tickets_24_hours=get_resolved_tickets_by_bucket(
            "Within 24 Hours"
        ),
        tickets_48_hours=get_resolved_tickets_by_bucket(
            "Within 48 Hours"
        ),
        tickets_last_7_days=get_resolved_tickets_last_7_days()
    )


@app.route("/dashboard")
def dashboard():

    return render_template(
        "dashboard.html",
        average_confidence=get_average_confidence(),
        escalated_count=get_escalated_ticket_count(),
        resolution_metrics=get_resolution_metrics()
    )


@app.route("/api/resolution-stats")
def resolution_stats():

    metrics = get_resolution_metrics()

    return {
        "within_24_hours": metrics["within_24_hours"],
        "within_48_hours": metrics["within_48_hours"]
    }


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
