from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[1]


class Retriever:
    def __init__(self):
        self.model = SentenceTransformer("BAAI/bge-m3")
        self.client = chromadb.PersistentClient(
            path=str(ROOT / "storage" / "chroma")
        )
        self.collection = self.client.get_collection("constitution")

    def search(self, question, limit=20):
        vector = self.model.encode(
            question,
            normalize_embeddings=True,
        ).tolist()

        results = self.collection.query(
            query_embeddings=[vector],
            n_results=limit,
            include=["documents", "metadatas"],
        )

        return [
            {"text": text, "metadata": metadata}
            for text, metadata in zip(
                results["documents"][0],
                results["metadatas"][0],
            )
        ]
