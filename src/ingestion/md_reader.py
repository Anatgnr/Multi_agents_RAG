from typing import List, Dict


class MarkdownReader:
    """Lecture d'un fichier markdown (.md)."""

    def __init__(self):
        pass

    def load(self, file_path: str) -> List[Dict]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        return [{
            "source": file_path,
            "page": None,
            "text": text
        }]
