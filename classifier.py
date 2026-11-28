import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "training_data.json"

with open(DATA_PATH, "r", encoding="utf-8") as file:
    TRAINING_DATA = json.load(file)


KEYWORDS = {
    "Network Connectivity": [
        "vpn", "wifi", "wi-fi", "internet", "network",
        "connection", "router", "dns"
    ],
    "Software": [
        "software", "application", "app", "install",
        "installation", "program", "system error"
    ],
    "Account Access": [
        "password", "login", "log in", "account",
        "locked", "reset password", "access denied"
    ],
    "Hardware": [
        "printer", "keyboard", "mouse", "monitor",
        "laptop", "computer", "screen", "device"
    ]
}


def classify_ticket(description):
    text = description.lower().strip()

    scores = {}

    for category, keywords in KEYWORDS.items():
        score = 0

        for keyword in keywords:
            if keyword in text:
                score += 1

        scores[category] = score

    category = max(scores, key=scores.get)

    if scores[category] == 0:
        category = "System Troubleshooting"
        sub_category = "General System Issue"
        severity = "Medium"
        priority = "P3 - Medium"
        confidence = 62
        return category, sub_category, severity, priority, confidence

    matched_score = scores[category]
    confidence = min(95, 70 + matched_score * 8)

    sub_categories = {
        "Network Connectivity": "VPN Access",
        "Software": "Software Installation",
        "Account Access": "Password Reset",
        "Hardware": "Printer / Device Issue"
    }

    sub_category = sub_categories.get(
        category,
        "General Issue"
    )

    urgent_words = [
        "urgent",
        "critical",
        "production down",
        "cannot work",
        "business stopped",
        "client meeting",
        "security breach"
    ]

    high_words = [
        "not working",
        "unable",
        "failed",
        "error",
        "down"
    ]

    if any(word in text for word in urgent_words):
        severity = "Critical"
        priority = "P1 - Critical"
    elif any(word in text for word in high_words):
        severity = "High"
        priority = "P2 - High"
    else:
        severity = "Medium"
        priority = "P3 - Medium"

    return (
        category,
        sub_category,
        severity,
        priority,
        confidence
    )


if __name__ == "__main__":
    result = classify_ticket(
        "Unable to connect to VPN and I have an important meeting"
    )

    print(result)