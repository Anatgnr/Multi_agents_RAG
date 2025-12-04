import os
from typing import List, Dict
from pypdf import PdfReader
from docx import Document


class ReaderAgent:
    """Simple reader (no LLM). Returns list of {'source','page','text'}"""

    def load(self, file_path: str) -> List[Dict]:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return self._load_pdf(file_path)
        if ext == ".docx":
            return self._load_docx(file_path)
        if ext in (".txt", ".md"):
            return self._load_text(file_path)
        raise ValueError(f"Format non supporté: {ext}")

    def _load_pdf(self, path: str):
        reader = PdfReader(path)
        out = []
        for i, page in enumerate(reader.pages, start=1):
            out.append({"source": path, "page": i, "text": page.extract_text() or ""})
        return out

    def _load_docx(self, path: str):
        doc = Document(path)
        text = "\n".join([p.text for p in doc.paragraphs])
        return [{"source": path, "page": None, "text": text}]

    def _load_text(self, path: str):
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        return [{"source": path, "page": None, "text": text}]
