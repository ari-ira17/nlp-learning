from sentence_transformers import CrossEncoder


class Reranker:
    def __init__(self):
        self.model = CrossEncoder("BAAI/bge-reranker-v2-m3")

    def rank(self, question, documents, limit=5):
        if not documents:
            return []

        pairs = [(question, document["text"]) for document in documents]
        scores = self.model.predict(pairs)

        ranked = sorted(
            zip(documents, scores),
            key=lambda item: item[1],
            reverse=True,
        )

        return [document for document, _ in ranked[:limit]]
