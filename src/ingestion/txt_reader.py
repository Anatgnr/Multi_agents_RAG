from typing import List, Dict

# renvoit le text brut

class TxtReader:
    """Lecture simple d'un fichier .txt."""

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
