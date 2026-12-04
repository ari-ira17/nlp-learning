from src.pipeline import RAG


def main():
    question = input("Вопрос: ").strip()

    if not question:
        print("Введите вопрос.")
        return

    rag = RAG()
    answer, sources = rag.ask(question)

    print("\nОтвет:\n")
    print(answer)

    print("\nИсточники:")
    for source in sources:
        metadata = source["metadata"]
        if metadata["article"]:
            print(f"Статья {metadata['article']}, часть {metadata['part'] or 'целиком'}")
        else:
            print(f"{metadata['section']}, пункт {metadata['part']}")


if __name__ == "__main__":
    main()
    
