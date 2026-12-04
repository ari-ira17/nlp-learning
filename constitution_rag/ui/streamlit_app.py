import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.pipeline import RAG


@st.cache_resource(show_spinner=False)
def load_rag():
    return RAG()


st.markdown(
    """
    <style>
    .block-container {
        padding-top: 10vh;
    }
    h1, .stMainBlockContainer > div > div:first-child p {
        text-align: center;
    }
    .stButton {
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Поиск по Конституции РФ")
st.markdown(
    '<p style="text-align: center;">Задайте вопрос, и система найдёт подходящие статьи.</p>',
    unsafe_allow_html=True,
)

question = st.text_input(
    "Ваш вопрос",
    placeholder="Пример: что относится к ведению Государственной Думы?",
)

if st.button("Найти ответ"):
    if not question.strip():
        st.warning("Введите вопрос.")
    else:
        try:
            with st.spinner("Ищу статьи и готовлю ответ..."):
                rag = load_rag()
                answer, sources = rag.ask(question.strip())

            st.subheader("Ответ")
            st.write(answer)

            with st.expander("Найденные источники"):
                for source in sources:
                    metadata = source["metadata"]
                    if metadata["article"]:
                        label = f"Статья {metadata['article']}, часть: {metadata['part'] or 'статья целиком'}"
                    else:
                        label = f"{metadata['section']}, пункт {metadata['part']}"
                    st.markdown(f"**{label}**")
                    st.write(source["text"])

        except Exception as error:
            st.error(f"Не удалось получить ответ: {error}")
            
