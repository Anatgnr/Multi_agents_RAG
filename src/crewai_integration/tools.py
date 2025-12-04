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
# RAW FUNCTIONS (without @tool decorator for direct use)
# =====================================================================

def _read_document(file_path: str) -> List[Dict]:
    """Internal function to read documents."""
    try:
        logger.info(f"📖 Reading document: {file_path}")
        reader = ReaderAgent()
        pages = reader.load(file_path)
        logger.info(f"   → {len(pages)} page(s) extracted from {Path(file_path).name}")
        return pages
    except Exception as e:
        logger.error(f"❌ Error reading document: {e}")
        return []


def _chunk_text(pages: List[Dict], chunk_size: int = 300, overlap: int = 50) -> List[Dict]:
    """Internal function to chunk documents."""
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
        return all_chunks
    except Exception as e:
        logger.error(f"❌ Error chunking text: {e}")
        return []


def _compute_embeddings(chunks: List[Dict]) -> List[List[float]]:
    """Internal function to compute embeddings."""
    try:
        logger.info(f"🧠 Computing embeddings for {len(chunks)} chunk(s)...")
        embedder = EmbeddingAgent()
        embeddings = compute_embeddings(chunks, embedder=embedder)
        logger.info(f"   → {len(embeddings)} embedding(s) generated (768-dim)")
        return embeddings
    except Exception as e:
        logger.error(f"❌ Error computing embeddings: {e}")
        return []


def _store_in_weaviate(chunks: List[Dict], embeddings: List[List[float]], reset: bool = False) -> str:
    """Internal function to store in Weaviate."""
    try:
        logger.info(f"💾 Storing {len(chunks)} chunk(s) in Weaviate...")
        weaviate_client = WeaviateClient()
        
        if reset:
            logger.info("🔄 Resetting Weaviate...")
            weaviate_client.reset()
        
        num_stored = store_chunks(chunks, embeddings, weaviate_client, reset=False)
        logger.info(f"   → {num_stored} chunk(s) stored ✅")
        return f"✅ Successfully stored {num_stored} chunks in Weaviate"
    except Exception as e:
        logger.error(f"❌ Error storing in Weaviate: {e}")
        return f"❌ Error storing chunks: {str(e)}"


# =====================================================================
# INGESTION TOOLS
# =====================================================================

@tool
def read_document(file_path: str) -> List[Dict]:
    """
    Read a document file and extract text with metadata.
    
    Args:
        file_path: Path to the document (PDF, DOCX, TXT, MD)
    
    Returns:
        List of page dicts with 'text', 'source', 'page' keys
    """
    return _read_document(file_path)


@tool
def chunk_text(pages: List[Dict], chunk_size: int = 300, overlap: int = 50) -> List[Dict]:
    """
    Split document pages into chunks with overlap.
    
    Args:
        pages: List of page dicts with 'text', 'source', 'page' keys
        chunk_size: Number of words per chunk
        overlap: Number of overlapping words between chunks
    
    Returns:
        List of chunk dicts with 'text', 'source', 'page', 'chunk_id' keys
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
        return all_chunks
    except Exception as e:
        logger.error(f"❌ Error chunking text: {e}")
        return []


@tool
def compute_embeddings_tool(chunks: List[Dict]) -> List[List[float]]:
    """
    Compute embeddings for text chunks via Ollama.
    
    Args:
        chunks: List of chunk dicts with 'text' key
    
    Returns:
        List of 768-dimensional embedding vectors
    """
    try:
        logger.info(f"🧠 Computing embeddings for {len(chunks)} chunk(s)...")
        embedder = EmbeddingAgent()
        embeddings = compute_embeddings(chunks, embedder=embedder)
        
        logger.info(f"   → {len(embeddings)} embedding(s) generated (768-dim)")
        return embeddings
    except Exception as e:
        logger.error(f"❌ Error computing embeddings: {e}")
        return []


@tool
def store_in_weaviate(chunks: List[Dict], embeddings: List[List[float]], 
                      reset: bool = False) -> str:
    """
    Store chunks and embeddings in Weaviate.
    
    Args:
        chunks: List of chunk dicts with metadata
        embeddings: List of 768-dim embedding vectors
        reset: Whether to reset Weaviate before storing
    
    Returns:
        Success message with number of chunks stored
    """
    try:
        logger.info(f"💾 Storing {len(chunks)} chunk(s) in Weaviate...")
        weaviate_client = WeaviateClient()
        
        if reset:
            logger.info("🔄 Resetting Weaviate...")
            weaviate_client.reset()
        
        num_stored = store_chunks(chunks, embeddings, weaviate_client, reset=False)
        
        logger.info(f"   → {num_stored} chunk(s) stored ✅")
        
        return f"✅ Successfully stored {num_stored} chunks in Weaviate"
    except Exception as e:
        logger.error(f"❌ Error storing in Weaviate: {e}")
        return f"❌ Error storing chunks: {str(e)}"


# =====================================================================
# RETRIEVAL TOOLS
# =====================================================================

@tool("Search Documents")
def search_documents(query: str, top_k: int = 5) -> str:
    """
    Search for documents similar to the query.
    Caches results in shared memory to avoid duplicate searches.
    
    Args:
        query: The search query (string)
        top_k: Number of results to return (integer, default 5)
    
    Returns:
        Formatted string of relevant document chunks with metadata
    """
    # Handle case where CrewAI passes dict instead of direct value
    if isinstance(query, dict):
        query = query.get('description') or str(query)
    if isinstance(top_k, dict):
        top_k = int(top_k.get('description', 5) or 5)
    
    try:
        # Check cache first
        from crewai_integration.shared_memory import get_shared_memory
        memory = get_shared_memory()
        
        # Create cache key from query + top_k
        import hashlib
        cache_key = f"search_cache_{hashlib.md5(f'{query}_{top_k}'.encode()).hexdigest()}"
        
        cached_result = memory.retrieve(cache_key)
        if cached_result:
            logger.info(f"✅ Using cached search for: {query}")
            return cached_result
        
        logger.info(f"🔍 Searching documents for: {query}")
        embedder = EmbeddingAgent()
        weaviate_client = WeaviateClient()
        retriever = Retriever(weaviate_client=weaviate_client, embedder=embedder)
        
        results = retriever.search(query, top_k=int(top_k))
        
        logger.info(f"   → {len(results)} document(s) found")
        
        # Format results as string for LLM consumption
        formatted_results = []
        for i, doc in enumerate(results):
            formatted_results.append(
                f"Document {i+1}:\n"
                f"Source: {doc.get('source', 'Unknown')}\n"
                f"Page: {doc.get('page', 'N/A')}\n"
                f"Content: {doc.get('text', '')}\n"
            )
        
        result_string = "\n---\n".join(formatted_results) if formatted_results else "No documents found"
        
        # Cache the result
        memory.store(cache_key, result_string, agent="search_documents", category="cache")
        
        return result_string
    except Exception as e:
        logger.error(f"❌ Error searching documents: {e}")
        return f"Error searching documents: {str(e)}"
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
                   max_tokens: int = 512, timeout: int = 60) -> str:
    """
    Call Ollama LLM to generate a response.
    
    Args:
        prompt: The prompt to send to LLM
        model: Model name (defaults to OLLAMA_MODEL env var)
        temperature: Response temperature (0.0-1.0)
        max_tokens: Max tokens in response
        timeout: Request timeout in seconds
    
    Returns:
        Generated answer string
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
        return answer
    except Exception as e:
        logger.error(f"❌ Error calling LLM: {e}")
        return f"Error: {str(e)}"


@tool
def generate_answer(query: str, documents: List[Dict]) -> str:
    """
    Generate a complete synthesized answer from query and documents.
    
    Args:
        query: The user question
        documents: List of relevant document chunks
    
    Returns:
        Generated answer string
    """
    try:
        logger.info(f"🎯 Generating answer for: {query}")
        answerer = Answerer()
        answer = answerer.generate_answer(query, documents)
        logger.info(f"   → Answer generated ✅")
        return answer
    except Exception as e:
        logger.error(f"❌ Error generating answer: {e}")
        return f"Error generating answer: {str(e)}"
# =====================================================================
# AGENT COLLABORATION TOOLS (for hierarchical supervisor)
# =====================================================================

@tool("Ask question to coworker")
def ask_question_to_coworker(coworker: str, question: str, context: str = "") -> str:
    """
    Ask a specific question to a coworker agent.
    
    Args:
        coworker: The role/name of the coworker to ask ("Expert en Synthèse de Réponses" or "Expert en Récupération de Documents")
        question: The question to ask
        context: Additional context for the question
    
    Returns:
        The coworker's response
    """
    logger.info(f"❓ Asking {coworker}: {question}")
    return f"Response from {coworker}: [Delegated task in progress]"


@tool("Delegate work to coworker")
def delegate_work_to_coworker(coworker: str, task: str, context: str = "") -> str:
    """
    Delegate a task to a coworker agent.
    
    Args:
        coworker: The role/name of the coworker ("Expert en Synthèse de Réponses" or "Expert en Récupération de Documents")
        task: Description of the task to delegate
        context: Additional context for the task
    
    Returns:
        Confirmation of task delegation
    """
    logger.info(f"📋 Delegating to {coworker}: {task}")
    return f"Task delegated to {coworker}: [Execution in progress]"


# =====================================================================
# UTILITY TOOLS
# =====================================================================

@tool
def get_weaviate_stats() -> str:
    """
    Get statistics about the Weaviate vector store.
    
    Returns:
        String with chunk count and stats
    """
    try:
        weaviate_client = WeaviateClient()
        count = weaviate_client.count_chunks()
        return f"✅ Weaviate contains {count} chunks in DocumentChunk collection"
    except Exception as e:
        logger.error(f"❌ Error getting stats: {e}")
        return f"Error: {str(e)}"


@tool
def reset_weaviate() -> str:
    """
    Reset the Weaviate vector store.
    
    Returns:
        Confirmation string
    """
    try:
        logger.info("🔄 Resetting Weaviate...")
        weaviate_client = WeaviateClient()
        weaviate_client.reset()
        logger.info("   → Weaviate reset ✅")
        return "✅ Weaviate successfully reset - all chunks deleted"
    except Exception as e:
        logger.error(f"❌ Error resetting Weaviate: {e}")
        return f"Error: {str(e)}"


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

# Synthesis Agent doesn't need tools - it just synthesizes using the documents
# provided by the Retrieval Agent
SYNTHESIS_TOOLS = []

# Supervisor/Manager Agent collaboration tools
COLLABORATION_TOOLS = [
    ask_question_to_coworker,
    delegate_work_to_coworker,
]

UTILITY_TOOLS = [
    get_weaviate_stats,
    reset_weaviate,
]

ALL_TOOLS = INGESTION_TOOLS + RETRIEVAL_TOOLS + SYNTHESIS_TOOLS + COLLABORATION_TOOLS + UTILITY_TOOLS
