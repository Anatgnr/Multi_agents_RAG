import os
import requests
from typing import List

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")

class EmbeddingAgent:
    """Use Ollama embeddings endpoint via HTTP fallback."""

    def embedding_for_text(self, text: str) -> List[float]:
        url = f"{OLLAMA_URL}/api/embeddings"
        payload = {"model": EMBED_MODEL, "prompt": text}
        try:
            r = requests.post(url, json=payload, timeout=30)
            r.raise_for_status()  # Lève une exception si la requête échoue
            data = r.json()
            embedding = data.get("embedding") or data.get("embeddings")
            if not embedding:
                raise ValueError("Aucun embedding trouvé dans la réponse.")
            return embedding
        except requests.exceptions.RequestException as e:
            raise  # Relève l'exception pour que le test puisse la capturer

    def embedding_for_chunks(self, chunks: List[dict]) -> List[List[float]]:
        return [self.embedding_for_text(c["text"]) for c in chunks]
