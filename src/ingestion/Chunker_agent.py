import re, uuid
from typing import List, Dict

class ChunkerAgent:
    def __init__(self, chunk_size: int = 300, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def clean_text(self, text: str) -> str:
        text = text.replace("\n", " ").replace("\t", " ")
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def split_into_chunks(self, text: str, source: str, page: int = None) -> List[Dict]:
        text = self.clean_text(text)
        words = text.split()
        chunks = []
        idx = 0
        i = 0
        while i < len(words):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = " ".join(chunk_words)
            chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "chunk_index": idx,
                "source": source,
                "page": page,
                "text": chunk_text,
                "start_token": i,
                "end_token": i + len(chunk_words)
            })
            idx += 1
            i += self.chunk_size - self.overlap
        return chunks
