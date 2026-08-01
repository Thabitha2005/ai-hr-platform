import io
import re
import pdfplumber
import docx


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Extract raw text from an uploaded PDF or DOCX resume."""
    if filename.lower().endswith(".pdf"):
        text_parts = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
        return "\n".join(text_parts)

    if filename.lower().endswith(".docx"):
        document = docx.Document(io.BytesIO(file_bytes))
        return "\n".join(p.text for p in document.paragraphs)

    raise ValueError("Unsupported file type. Please upload a PDF or DOCX resume.")


# A small, extensible keyword bank used for heuristic skill extraction when
# no LLM is configured. In production you'd expand this list or replace it
# with the LLM-based extractor entirely.
COMMON_SKILLS = [
    "python", "javascript", "typescript", "java", "c++", "sql", "react",
    "node.js", "fastapi", "django", "flask", "aws", "gcp", "azure", "docker",
    "kubernetes", "machine learning", "nlp", "pytorch", "tensorflow",
    "communication", "leadership", "project management", "agile", "scrum",
]


def extract_skills_heuristic(text: str) -> list[str]:
    lower_text = text.lower()
    return [skill for skill in COMMON_SKILLS if skill in lower_text]


def extract_email(text: str) -> str | None:
    match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    return match.group(0) if match else None


def parse_resume(file_bytes: bytes, filename: str) -> dict:
    raw_text = extract_text(file_bytes, filename)
    return {
        "raw_text": raw_text,
        "skills": extract_skills_heuristic(raw_text),
        "email": extract_email(raw_text),
        "word_count": len(raw_text.split()),
    }
