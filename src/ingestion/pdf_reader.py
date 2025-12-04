from pypdf import PdfReader
from typing import List, Dict

# Ingere un PDF et renvoit un tableau de pages pour le chunking

class PDFReader:
    """Extraction de texte depuis un PDF page par page."""

    def __init__(self):
        pass

    def load(self, file_path: str) -> List[Dict]:
        reader = PdfReader(file_path)
        results = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            results.append({
                "source": file_path,
                "page": page_number,
                "text": text
            })

        return results
