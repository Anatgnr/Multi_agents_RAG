import os
import requests
import logging
import time
from typing import List

logger = logging.getLogger(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
MAX_TEXT_LENGTH = 1500  # Reduced from 2000 to be more conservative
MAX_RETRIES = 3
RETRY_DELAY = 3  # Increased from 2 to 3 seconds
BATCH_SIZE = 3  # Process embeddings in batches of 3 to avoid overwhelming Ollama
INTER_BATCH_DELAY = 1  # Delay between batches

class EmbeddingAgent:
    """Use Ollama embeddings endpoint via HTTP with retry logic and batching."""

    def _truncate_text(self, text: str, max_length: int = MAX_TEXT_LENGTH) -> str:
        """Truncate text to avoid overwhelming the embedding model."""
        if len(text) <= max_length:
            return text
        logger.warning(f"Truncating text from {len(text)} to {max_length} chars")
        return text[:max_length]

    def embedding_for_text(self, text: str, retry: int = 0) -> List[float]:
        """Get embedding for a single text with retry logic."""
        if not text or not text.strip():
            logger.warning("Empty text provided for embedding")
            return []
        
        # Truncate to safe length
        text = self._truncate_text(text)
        
        url = f"{OLLAMA_URL}/api/embeddings"
        payload = {"model": EMBED_MODEL, "prompt": text}
        
        try:
            logger.debug(f"Requesting embeddings (attempt {retry + 1}/{MAX_RETRIES}) for {len(text)} chars")
            r = requests.post(url, json=payload, timeout=120)
            r.raise_for_status()
            
            data = r.json()
            embedding = data.get("embedding")
            if not embedding:
                logger.error(f"No embedding in response keys: {list(data.keys())}")
                return []
            
            logger.debug(f"✅ Got embedding with {len(embedding)} dimensions")
            return embedding
            
        except requests.exceptions.Timeout as e:
            logger.error(f"Timeout requesting embeddings (attempt {retry + 1}): {e}")
            if retry < MAX_RETRIES - 1:
                logger.info(f"Retrying in {RETRY_DELAY}s...")
                time.sleep(RETRY_DELAY)
                return self.embedding_for_text(text, retry + 1)
            return []
            
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error to Ollama (attempt {retry + 1}): {e}")
            if retry < MAX_RETRIES - 1:
                logger.info(f"Retrying in {RETRY_DELAY}s...")
                time.sleep(RETRY_DELAY)
                return self.embedding_for_text(text, retry + 1)
            return []
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed (attempt {retry + 1}): {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Response status: {e.response.status_code}")
                logger.error(f"Response text: {e.response.text[:500]}")
            
            # Retry on 5xx errors
            if hasattr(e, 'response') and e.response is not None and 500 <= e.response.status_code < 600:
                if retry < MAX_RETRIES - 1:
                    logger.info(f"Server error, retrying in {RETRY_DELAY}s...")
                    time.sleep(RETRY_DELAY)
                    return self.embedding_for_text(text, retry + 1)
            return []

    def embedding_for_chunks(self, chunks: List[dict]) -> List[List[float]]:
        """Get embeddings for multiple chunks with batching to avoid overload."""
        embeddings = []
        failed_chunks = []
        total_chunks = len(chunks)
        
        logger.info(f"Processing {total_chunks} chunks in batches of {BATCH_SIZE}")
        
        # Process in batches
        for batch_idx in range(0, total_chunks, BATCH_SIZE):
            batch_end = min(batch_idx + BATCH_SIZE, total_chunks)
            batch_chunks = chunks[batch_idx:batch_end]
            
            logger.info(f"Processing batch {batch_idx // BATCH_SIZE + 1}/{(total_chunks + BATCH_SIZE - 1) // BATCH_SIZE}")
            
            for i, chunk in enumerate(batch_chunks):
                chunk_num = batch_idx + i
                text = chunk.get("text", "")
                
                if not text.strip():
                    logger.warning(f"Chunk {chunk_num} has empty text, skipping")
                    embeddings.append([])
                    continue
                
                try:
                    emb = self.embedding_for_text(text)
                    if emb:
                        embeddings.append(emb)
                        logger.debug(f"✅ Chunk {chunk_num}/{total_chunks} embedded successfully")
                    else:
                        embeddings.append([])
                        failed_chunks.append(chunk_num)
                        logger.warning(f"❌ Chunk {chunk_num} returned empty embedding")
                except Exception as e:
                    logger.error(f"Failed to embed chunk {chunk_num}: {e}")
                    embeddings.append([])
                    failed_chunks.append(chunk_num)
            
            # Add delay between batches to let Ollama recover
            if batch_end < total_chunks:
                logger.info(f"Waiting {INTER_BATCH_DELAY}s before next batch...")
                time.sleep(INTER_BATCH_DELAY)
        
        if failed_chunks:
            logger.warning(f"Failed to embed {len(failed_chunks)} chunks: {failed_chunks}")
        else:
            logger.info(f"✅ Successfully embedded all {total_chunks} chunks")
        
        return embeddings
