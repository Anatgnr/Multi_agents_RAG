from typing import List, Dict, Optional
import logging

from embeddings.Embedding_agent import EmbeddingAgent
from vectorStore.weaviat_client import WeaviateClient

logger = logging.getLogger(__name__)


def compute_embeddings(chunks: List[Dict], embedder: Optional[EmbeddingAgent] = None) -> List[List[float]]:
    """Compute embeddings for a list of chunks and attach them to each chunk.

    Returns the list of embeddings (in same order).
    """
    if not chunks:
        logger.info("Aucun chunk à transformer en embeddings")
        return []

    if embedder is None:
        embedder = EmbeddingAgent()

    embeddings = embedder.embedding_for_chunks(chunks)
    for chunk, emb in zip(chunks, embeddings):
        chunk["embedding"] = emb
    return embeddings


def store_chunks(
    chunks: List[Dict],
    embeddings: List[List[float]],
    weaviate_client: Optional[WeaviateClient] = None,
    reset: bool = False,
) -> int:
    """Store provided chunks + embeddings into Weaviate and return count inserted."""
    if not chunks and not embeddings:
        logger.info("Aucun chunk ou embedding fourni pour stockage")
        return 0

    if len(chunks) != len(embeddings):
        raise ValueError("Le nombre de chunks et d'embeddings doit correspondre")

    if weaviate_client is None:
        with WeaviateClient() as wc:
            if reset:
                wc.reset()
            inserted = wc.add_chunks(chunks, embeddings)
    else:
        if reset:
            weaviate_client.reset()
        inserted = weaviate_client.add_chunks(chunks, embeddings)

    logger.info(f"Stored {inserted} chunks into Weaviate")
    return inserted
