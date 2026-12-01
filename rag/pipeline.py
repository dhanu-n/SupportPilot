from rag.analyzer import analyze_ticket
from rag.retriever import KnowledgeRetriever
from rag.generator import generate_resolution

def build_context(documents):
    context_parts = []

    for document in documents:
        context_parts.append(
            f"Source: {document['id']}\n"
            f"Title: {document['title']}\n"
            f"Relevance: {document['score']}\n"
            f"Content: {document['content']}"
        )

    return "\n\n".join(context_parts)


def run_rag_pipeline(ticket):
    workflow_status = {
        "ticket_analysis": "processing",
        "knowledge_retrieval": "pending",
        "context_augmentation": "pending",
        "response_generation": "pending"
    }

    analysis = analyze_ticket(ticket)

    workflow_status["ticket_analysis"] = "completed"
    workflow_status["knowledge_retrieval"] = "processing"

    retriever = KnowledgeRetriever()

    documents = retriever.search(
        analysis["query"],
        top_k=3
    )

    workflow_status["knowledge_retrieval"] = "completed"
    workflow_status["context_augmentation"] = "processing"

    context = build_context(documents)

    workflow_status["context_augmentation"] = "completed"
    workflow_status["response_generation"] = "processing"

    generated_result = generate_resolution(
        ticket,
        documents
    )

    workflow_status["response_generation"] = "completed"

    return {
        "analysis": analysis,
        "documents": documents,
        "context": context,
        "resolution": generated_result["resolution"],
        "sources": generated_result["sources"],
        "resolution_status": generated_result["status"],
        "workflow_status": workflow_status
    }