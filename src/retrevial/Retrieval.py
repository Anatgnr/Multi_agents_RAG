import logging
from typing import List, Dict, Any


class Retriever:
    def __init__(self, weaviate_client, embedder, class_name: str = "DocumentChunk"):
        """
        weaviate_client : instance de `WeaviateClient` (wrapper)
        embedder : instance de `EmbeddingAgent`
        class_name : nom de la collection dans Weaviate
        """
        self.weaviate = weaviate_client
        self.embedder = embedder
        self.class_name = class_name
        self.logger = logging.getLogger(__name__)

    def embed_query(self, query: str) -> List[float]:
        """Embed la query via l'embedder fourni.

        Utilise `embedding_for_text` (fallback sur `embed_text` si présent).
        """
        try:
            if hasattr(self.embedder, "embedding_for_text"):
                return self.embedder.embedding_for_text(query)
            if hasattr(self.embedder, "embed_text"):
                return self.embedder.embed_text(query)
            raise AttributeError("Embedder ne propose pas de méthode d'embedding reconnue")
        except Exception as e:
            self.logger.error(f"Erreur embedding query: {e}")
            raise

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Embedding → vector search → retourne les chunks + métadonnées.
        """
        self.logger.info(f"🔎 Recherche pour : {query}")

        # 1) Embedding de la query
        query_vector = self.embed_query(query)

        # 2) Requête via le wrapper Weaviate
        try:
            results = self.weaviate.query_similar(query_vector, limit=top_k)
        except Exception as e:
            self.logger.error(f"Erreur lors de la recherche Weaviate: {e}")
            raise

        # 3) Normalisation des résultats (wrapper renvoie déjà des dicts)
        docs: List[Dict[str, Any]] = []
        for r in results:
            docs.append({
                "text": r.get("text"),
                "source": r.get("source"),
                "page": r.get("page"),
                "chunk_id": r.get("chunk_id"),
                "score": r.get("distance"),
            })

        self.logger.info(f"✔️ {len(docs)} documents trouvés")
        return docs
