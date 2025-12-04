"""
CrewAI Tools for StackEasy RAG System

Provides all tools needed by agents:
- Document reading & chunking
- Embedding computation
- Weaviate storage & retrieval
- LLM synthesis
"""

import os
import sys
import logging
from typing import List, Dict, Any
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from crewai.tools import tool
from ingestion.Reader_agent import ReaderAgent
from ingestion.Chunker_agent import ChunkerAgent
from embeddings.Embedding_agent import EmbeddingAgent
from vectorStore.weaviat_client import WeaviateClient
from vectorStore.ingestor import compute_embeddings, store_chunks
from retrevial.Retrieval import Retriever
from reasoning.answerer import Answerer

logger = logging.getLogger(__name__)


# =====================================================================
# INGESTION TOOLS
# =====================================================================

@tool
def read_document(file_path: str) -> Dict[str, Any]:
    """
    Read a document file and extract text with metadata.
    
    Args:
        file_path: Path to the document (PDF, DOCX, TXT, MD)
    
    Returns:
        Dict with 'pages' (list of page dicts) and 'metadata'
    """
    try:
        logger.info(f"📖 Reading document: {file_path}")
        reader = ReaderAgent()
        pages = reader.load(file_path)
        
        return {
            "success": True,
            "file_path": file_path,
            "pages": pages,
            "num_pages": len(pages),
            "metadata": {
                "source": file_path,
                "total_pages": len(pages)
            }
        }
    except Exception as e:
        logger.error(f"❌ Error reading document: {e}")
        return {
            "success": False,
            "error": str(e),
            "file_path": file_path
        }


@tool
def chunk_text(pages: List[Dict], chunk_size: int = 300, overlap: int = 50) -> Dict[str, Any]:
    """
    Split document pages into chunks with overlap.
    
    Args:
        pages: List of page dicts with 'text', 'source', 'page' keys
        chunk_size: Number of words per chunk
        overlap: Number of overlapping words between chunks
    
    Returns:
        Dict with 'chunks' and chunking metadata
    """
    try:
        logger.info(f"✂️  Chunking {len(pages)} page(s) (size={chunk_size}, overlap={overlap})")
        chunker = ChunkerAgent(chunk_size=chunk_size, overlap=overlap)
        
        all_chunks = []
        for page_data in pages:
            chunks = chunker.split_into_chunks(
                text=page_data.get("text", ""),
                source=page_data.get("source"),
                page=page_data.get("page")
            )
            all_chunks.extend(chunks)
        
        logger.info(f"   → {len(all_chunks)} chunk(s) created")
        
        return {
            "success": True,
            "chunks": all_chunks,
            "num_chunks": len(all_chunks),
            "metadata": {
                "chunk_size": chunk_size,
                "overlap": overlap
            }
        }
    except Exception as e:
        logger.error(f"❌ Error chunking text: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@tool
def compute_embeddings_tool(chunks: List[Dict]) -> Dict[str, Any]:
    """
    Compute embeddings for text chunks via Ollama.
    
    Args:
        chunks: List of chunk dicts with 'text' key
    
    Returns:
        Dict with 'embeddings' (list of 768-dim vectors)
    """
    try:
        logger.info(f"🧠 Computing embeddings for {len(chunks)} chunk(s)...")
        embedder = EmbeddingAgent()
        embeddings = compute_embeddings(chunks, embedder=embedder)
        
        logger.info(f"   → {len(embeddings)} embedding(s) generated")
        
        return {
            "success": True,
            "embeddings": embeddings,
            "num_embeddings": len(embeddings),
            "dimension": 768
        }
    except Exception as e:
        logger.error(f"❌ Error computing embeddings: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@tool
def store_in_weaviate(chunks: List[Dict], embeddings: List[List[float]], 
                      reset: bool = False) -> Dict[str, Any]:
    """
    Store chunks and embeddings in Weaviate.
    
    Args:
        chunks: List of chunk dicts with metadata
        embeddings: List of 768-dim embedding vectors
        reset: Whether to reset Weaviate before storing
    
    Returns:
        Dict with number of chunks stored
    """
    try:
        logger.info(f"💾 Storing {len(chunks)} chunk(s) in Weaviate...")
        weaviate_client = WeaviateClient()
        
        if reset:
            logger.info("🔄 Resetting Weaviate...")
            weaviate_client.reset()
        
        num_stored = store_chunks(chunks, embeddings, weaviate_client, reset=False)
        
        logger.info(f"   → {num_stored} chunk(s) stored ✅")
        
        return {
            "success": True,
            "num_stored": num_stored,
            "total_chunks": len(chunks)
        }
    except Exception as e:
        logger.error(f"❌ Error storing in Weaviate: {e}")
        return {
            "success": False,
            "error": str(e)
        }


# =====================================================================
# RETRIEVAL TOOLS
# =====================================================================

@tool
def search_documents(query: str, top_k: int = 5) -> Dict[str, Any]:
    """
    Search for documents similar to the query.
    
    Args:
        query: The search query
        top_k: Number of results to return
    
    Returns:
        Dict with 'documents' (list of relevant chunks) and scores
    """
    try:
        logger.info(f"🔍 Searching documents for: {query}")
        embedder = EmbeddingAgent()
        weaviate_client = WeaviateClient()
        retriever = Retriever(weaviate_client=weaviate_client, embedder=embedder)
        
        results = retriever.search(query, top_k=top_k)
        
        logger.info(f"   → {len(results)} document(s) found")
        
        return {
            "success": True,
            "query": query,
            "documents": results,
            "num_results": len(results),
            "top_k": top_k
        }
    except Exception as e:
        logger.error(f"❌ Error searching documents: {e}")
        return {
            "success": False,
            "error": str(e),
            "query": query
        }


# =====================================================================
# SYNTHESIS TOOLS
# =====================================================================

@tool
def format_context(documents: List[Dict]) -> str:
    """
    Format retrieved documents into a readable context string.
    
    Args:
        documents: List of document dicts with 'text', 'source', 'page'
    
    Returns:
        Formatted context string
    """
    if not documents:
        return "Aucun contexte fourni."
    
    formatted_chunks = []
    for i, doc in enumerate(documents):
        formatted_chunks.append(
            f"[{i}] (source: {doc.get('source')}, page: {doc.get('page')})\n{doc.get('text')}"
        )
    
    return "\n\n".join(formatted_chunks)


@tool
def call_ollama_llm(prompt: str, model: str = None, temperature: float = 0.2, 
                   max_tokens: int = 512, timeout: int = 60) -> Dict[str, Any]:
    """
    Call Ollama LLM to generate a response.
    
    Args:
        prompt: The prompt to send to LLM
        model: Model name (defaults to OLLAMA_MODEL env var)
        temperature: Response temperature (0.0-1.0)
        max_tokens: Max tokens in response
        timeout: Request timeout in seconds
    
    Returns:
        Dict with 'answer' and metadata
    """
    try:
        logger.info(f"🎯 Calling Ollama LLM...")
        answerer = Answerer(
            model=model or os.getenv("OLLAMA_MODEL", "llama3"),
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout
        )
        
        answer = answerer._call_ollama(prompt)
        
        logger.info(f"   → Response generated ✅")
        
        return {
            "success": True,
            "answer": answer,
            "model": answerer.model,
            "temperature": temperature
        }
    except Exception as e:
        logger.error(f"❌ Error calling LLM: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@tool
def generate_answer(query: str, documents: List[Dict]) -> Dict[str, Any]:
    """
    Generate a complete synthesized answer from query and documents.
    
    Args:
        query: The user question
        documents: List of relevant document chunks
    
    Returns:
        Dict with 'answer', 'sources', and metadata
    """
    try:
        logger.info(f"🎯 Generating answer for: {query}")
        answerer = Answerer()
        
        answer = answerer.generate_answer(query, documents)
        
        # Extract unique sources
        sources = list(set(doc.get("source") for doc in documents))
        
        logger.info(f"   → Answer generated ✅")
        
        return {
            "success": True,
            "query": query,
            "answer": answer,
            "sources": sources,
            "num_chunks_used": len(documents)
        }
    except Exception as e:
        logger.error(f"❌ Error generating answer: {e}")
        return {
            "success": False,
            "error": str(e),
            "query": query
        }


# =====================================================================
# UTILITY TOOLS
# =====================================================================

@tool
def get_weaviate_stats() -> Dict[str, Any]:
    """
    Get statistics about the Weaviate vector store.
    
    Returns:
        Dict with chunk count and other stats
    """
    try:
        weaviate_client = WeaviateClient()
        count = weaviate_client.count_chunks()
        
        return {
            "success": True,
            "total_chunks": count,
            "weaviate_url": weaviate_client.url,
            "collection": "DocumentChunk"
        }
    except Exception as e:
        logger.error(f"❌ Error getting stats: {e}")
        return {
            "success": False,
            "error": str(e)
        }


@tool
def reset_weaviate() -> Dict[str, Any]:
    """
    Reset the Weaviate vector store.
    
    Returns:
        Dict with reset status
    """
    try:
        logger.info("🔄 Resetting Weaviate...")
        weaviate_client = WeaviateClient()
        weaviate_client.reset()
        
        logger.info("   → Weaviate reset ✅")
        
        return {
            "success": True,
            "message": "Weaviate successfully reset"
        }
    except Exception as e:
        logger.error(f"❌ Error resetting Weaviate: {e}")
        return {
            "success": False,
            "error": str(e)
        }


# =====================================================================
# TOOLS LIST (for CrewAI)
# =====================================================================

INGESTION_TOOLS = [
    read_document,
    chunk_text,
    compute_embeddings_tool,
    store_in_weaviate,
]

RETRIEVAL_TOOLS = [
    search_documents,
]

SYNTHESIS_TOOLS = [
    format_context,
    call_ollama_llm,
    generate_answer,
]

UTILITY_TOOLS = [
    get_weaviate_stats,
    reset_weaviate,
]

ALL_TOOLS = INGESTION_TOOLS + RETRIEVAL_TOOLS + SYNTHESIS_TOOLS + UTILITY_TOOLS
