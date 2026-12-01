KEYWORDS = [
    "vpn",
    "network",
    "firewall",
    "authentication",
    "timeout",
    "connection",
    "dns",
    "password",
    "wifi",
    "software",
    "installation",
    "login",
    "printer",
    "error"
]


def analyze_ticket(ticket):
    title = ticket.get("title", "")
    description = ticket.get("description", "")
    category = ticket.get("category", "")
    priority = ticket.get("priority", "")

    query = f"{title} {description}".lower()

    matched_keywords = [
        keyword
        for keyword in KEYWORDS
        if keyword in query
    ]

    return {
        "ticket_id": ticket.get("ticket_id"),
        "category": category,
        "priority": priority,
        "keywords": matched_keywords,
        "query": query
    }