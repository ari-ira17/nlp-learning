import re

from docx import Document


def make_chunks(path):
    document = Document(path)

    section = ""
    chapter = ""
    article = ""
    part = ""
    paragraphs = []
    chunks = []

    def save_chunk():
        if not paragraphs or (not article and section != "РАЗДЕЛ ВТОРОЙ"):
            return

        text = "\n".join(paragraphs)
        chunk_id = (
            f"article_{article}_part_{part or 'whole'}"
            if article else f"section_2_point_{part}"
        )

        chunks.append({
            "id": chunk_id,
            "text": text,
            "metadata": {
                "source": path.name,
                "section": section,
                "chapter": chapter,
                "article": article,
                "part": part,
            },
        })

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue

        section_match = re.fullmatch(r"РАЗДЕЛ\s+(.+)", text, re.IGNORECASE)
        chapter_match = re.fullmatch(r"ГЛАВА\s+(\d+)\.?", text, re.IGNORECASE)
        article_match = re.fullmatch(
            r"Статья\s+(\d+(?:\.\d+)?)\.?(?:\s*<\*>)?",
            text,
            re.IGNORECASE,
        )
        part_match = re.match(r"^(\d+(?:\.\d+)?)\.\s+", text)

        if section_match:
            save_chunk()
            section = text
            chapter = article = part = ""
            paragraphs = []

        elif chapter_match:
            save_chunk()
            chapter = chapter_match.group(1)
            article = part = ""
            paragraphs = []

        elif article_match:
            save_chunk()
            article = article_match.group(1)
            part = ""
            paragraphs = []

        elif section == "РАЗДЕЛ ВТОРОЙ" and re.fullmatch(r"-{3,}", text):
            save_chunk()
            paragraphs = []
            break

        elif (article or section == "РАЗДЕЛ ВТОРОЙ") and part_match:
            save_chunk()
            part = part_match.group(1)
            paragraphs = [text]

        elif article or (section == "РАЗДЕЛ ВТОРОЙ" and part):
            paragraphs.append(text)

    save_chunk()
    return chunks
