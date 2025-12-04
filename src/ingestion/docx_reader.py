from docx import Document
from typing import List, Dict

#renvoie le bloc de text complet (pas de pages sur un docx)

class DocxReader:
    """Extraction de texte depuis un fichier .docx."""

    def __init__(self):
        pass

    def load(self, file_path: str) -> List[Dict]:
        doc = Document(file_path)

        full_text = "\n".join([para.text for para in doc.paragraphs])

        return [{
            "source": file_path,
            "page": None,
            "text": full_text
        }]
