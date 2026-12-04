import json
import argparse
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

from src.chunking import make_chunks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chunks-only", action="store_true")
    args = parser.parse_args()
    source = Path("data/raw/constitutionrf.docx")
    output = Path("data/processed/chunks.jsonl")
    database = Path("storage/chroma")

    chunks = make_chunks(source)
    if not chunks:
        raise ValueError("Не удалось найти статьи в документе")

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    if args.chunks_only:
        print(f"Чанков: {len(chunks)}")
        print(f"Файл для проверки: {output}")
        return

    model = SentenceTransformer("BAAI/bge-m3")
    texts = [
        (f"Конституция РФ. Глава {chunk['metadata']['chapter']}. "
         f"Статья {chunk['metadata']['article']}. Часть {chunk['metadata']['part']}.\n"
         if chunk['metadata']['article'] else
         f"Конституция РФ. Раздел второй. Пункт {chunk['metadata']['part']}.\n")
        + chunk['text']
        for chunk in chunks
    ]
    vectors = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    client = chromadb.PersistentClient(path=str(database))
    collection = client.get_or_create_collection(
        name="constitution",
        configuration={"hnsw": {"space": "cosine"}},
    )

    collection.upsert(
        ids=[chunk["id"] for chunk in chunks],
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[chunk["metadata"] for chunk in chunks],
        embeddings=vectors.tolist(),
    )

    print(f"Чанков: {len(chunks)}")
    print(f"База: {database}")
    print(f"Файл для проверки: {output}")


if __name__ == "__main__":
    main()
