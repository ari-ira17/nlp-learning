from src.llm import generate
from src.promts import build_messages
from src.reranking import Reranker
from src.retrieval import Retriever


class RAG:
    def __init__(self):
        self.retriever = Retriever()
        self.reranker = Reranker()

    def ask(self, question):
        candidates = self.retriever.search(question)
        documents = self.reranker.rank(question, candidates)

        if not documents:
            return "В базе не найдено подходящих фрагментов.", []

        messages = build_messages(question, documents)
        answer = generate(messages)

        return answer, documents
    