def generate_resolution(ticket, documents):

    if not documents:

        return {
            "status": "ESCALATED_TO_HUMAN",
            "resolution": (
                "No relevant knowledge-base information was found.\n"
                "This ticket has been escalated to human support "
                "for further investigation."
            ),
            "sources": []
        }

    resolution_steps = [
        "Recommended troubleshooting steps:"
    ]

    sources = []

    step_number = 1

    for document in documents:

        content = document["content"]

        sentences = [
            sentence.strip()
            for sentence in content.split(".")
            if sentence.strip()
        ]

        for sentence in sentences:

            resolution_steps.append(
                f"{step_number}. {sentence}."
            )

            step_number += 1

        sources.append({
            "id": document["id"],
            "title": document["title"],
            "relevance": document["score"]
        })

    resolution_steps.append(
        "If the issue persists, collect additional details "
        "and investigate the problem further."
    )

    return {
        "status": "RESOLUTION_GENERATED",
        "resolution": "\n".join(resolution_steps),
        "sources": sources
    }