import json
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_BASE_PATH = BASE_DIR / "data" / "knowledge_base.json"

class KnowledgeRetriever:

    def __init__(self):
        with open(
            KNOWLEDGE_BASE_PATH,
            "r",
            encoding="utf-8"
        ) as file:
            self.documents = json.load(file)

        self.texts = [
            document["title"] + " " + document["content"]
            for document in self.documents
        ]

        self.vectorizer = TfidfVectorizer(
            stop_words="english"
        )

        self.document_vectors = self.vectorizer.fit_transform(
            self.texts
        )

    def search(
        self,
        query,
        top_k=3,
        min_relevance=0.30
    ):
        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            self.document_vectors
        )[0]

        ranked_indices = scores.argsort()[::-1]

        results = []

        for index in ranked_indices:

            score = float(scores[index])

            if score < min_relevance:
                continue

            document = self.documents[index]

            results.append({
                "id": document["id"],
                "title": document["title"],
                "category": document["category"],
                "content": document["content"],
                "score": round(score, 2)
            })

            if len(results) == top_k:
                break

        return results