"""
Memory-Enhanced Tools for Multi-Agent Crew

Tools that leverage shared memory for better inter-agent communication
and context sharing during RAG workflows.
"""

import logging
from typing import Dict, List, Any, Optional

# Ajouter src au path
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from crewai.tools import tool
from crewai_integration.shared_memory import get_shared_memory

logger = logging.getLogger(__name__)


# =====================================================================
# MEMORY-ENHANCED RETRIEVAL TOOLS
# =====================================================================

@tool("Store Retrieved Documents in Memory")
def store_documents_in_memory(documents: List[Dict], retrieval_agent: str = "Retrieval Agent") -> str:
    """
    Store retrieved documents in shared memory for other agents to access.
    
    Args:
        documents: List of retrieved document dicts
        retrieval_agent: Name of the retrieval agent
    
    Returns:
        Confirmation message
    """
    try:
        memory = get_shared_memory()
        memory.store_documents(documents, agent=retrieval_agent)
        memory.record_agent_action(
            retrieval_agent,
            "Stocké les documents récupérés en mémoire partagée",
            {"document_count": len(documents)}
        )
        return f"✅ {len(documents)} documents stockés en mémoire partagée"
    except Exception as e:
        logger.error(f"❌ Erreur lors du stockage des documents: {e}")
        return f"❌ Erreur: {str(e)}"


@tool("Retrieve Documents from Memory")
def get_documents_from_memory() -> str:
    """
    Retrieve previously stored documents from shared memory.
    
    Returns:
        Formatted string of stored documents
    """
    try:
        memory = get_shared_memory()
        documents = memory.get_documents()
        
        if not documents:
            return "❌ Aucun document stocké en mémoire"
        
        memory.record_agent_action(
            "Synthesis Agent",
            "Récupéré les documents de la mémoire partagée",
            {"document_count": len(documents)}
        )
        
        # Format documents for LLM consumption
        formatted = []
        for i, doc in enumerate(documents):
            formatted.append(
                f"[Document {i}]\n"
                f"Source: {doc.get('source', 'Unknown')}\n"
                f"Page: {doc.get('page', 'N/A')}\n"
                f"Contenu: {doc.get('text', '')}\n"
            )
        
        return "\n---\n".join(formatted)
    except Exception as e:
        logger.error(f"❌ Erreur lors de la récupération des documents: {e}")
        return f"❌ Erreur: {str(e)}"


# =====================================================================
# MEMORY-ENHANCED QUERY TOOLS
# =====================================================================

@tool("Store User Query in Memory")
def store_query_in_memory(query: str, top_k: int = 5) -> str:
    """
    Store the user query in shared memory.
    
    Args:
        query: User question
        top_k: Number of documents to retrieve
    
    Returns:
        Confirmation message
    """
    try:
        memory = get_shared_memory()
        memory.store_query(query, top_k=top_k)
        memory.record_agent_action(
            "User",
            "Requête stockée en mémoire partagée",
            {"query_length": len(query), "top_k": top_k}
        )
        return f"✅ Requête stockée: {query[:50]}..."
    except Exception as e:
        logger.error(f"❌ Erreur lors du stockage de la requête: {e}")
        return f"❌ Erreur: {str(e)}"


@tool("Get User Query from Memory")
def get_query_from_memory() -> str:
    """
    Retrieve the user query from shared memory.
    
    Returns:
        User query string
    """
    try:
        memory = get_shared_memory()
        query_entry = memory.get_query()
        
        if not query_entry:
            return "❌ Aucune requête stockée en mémoire"
        
        query = query_entry.get("query", "")
        top_k = query_entry.get("top_k", 5)
        
        memory.record_agent_action(
            "Retrieval Agent",
            "Requête utilisateur récupérée de la mémoire",
            {"query": query[:50]}
        )
        
        return f"Requête: {query}\nNombre de documents attendus: {top_k}"
    except Exception as e:
        logger.error(f"❌ Erreur lors de la récupération de la requête: {e}")
        return f"❌ Erreur: {str(e)}"


# =====================================================================
# MEMORY-ENHANCED SYNTHESIS TOOLS
# =====================================================================

@tool("Store Final Answer in Memory")
def store_answer_in_memory(answer: str, sources: List[int] = None) -> str:
    """
    Store the final synthesized answer in shared memory.
    
    Args:
        answer: The synthesized answer
        sources: List of source document indices
    
    Returns:
        Confirmation message
    """
    try:
        memory = get_shared_memory()
        memory.store_answer(answer, agent="Synthesis Agent", sources=sources or [])
        memory.record_agent_action(
            "Synthesis Agent",
            "Réponse finale stockée en mémoire partagée",
            {"answer_length": len(answer), "sources": len(sources or [])}
        )
        return f"✅ Réponse stockée ({len(answer)} caractères)"
    except Exception as e:
        logger.error(f"❌ Erreur lors du stockage de la réponse: {e}")
        return f"❌ Erreur: {str(e)}"


@tool("Get Final Answer from Memory")
def get_answer_from_memory() -> str:
    """
    Retrieve the final answer from shared memory.
    
    Returns:
        Final answer string
    """
    try:
        memory = get_shared_memory()
        answer = memory.get_answer()
        
        if not answer:
            return "❌ Aucune réponse stockée en mémoire"
        
        memory.record_agent_action(
            "User",
            "Réponse finale récupérée de la mémoire",
            {"answer_length": len(answer)}
        )
        
        return answer
    except Exception as e:
        logger.error(f"❌ Erreur lors de la récupération de la réponse: {e}")
        return f"❌ Erreur: {str(e)}"


# =====================================================================
# MEMORY MANAGEMENT TOOLS
# =====================================================================

@tool("Get Memory Status")
def get_memory_status() -> str:
    """
    Get the current status of shared memory.
    
    Returns:
        Formatted memory statistics
    """
    try:
        memory = get_shared_memory()
        stats = memory.get_stats()
        
        status = f"""📊 État de la Mémoire Partagée:
├─ Total de clés: {stats['total_keys']}
├─ Par catégorie: {stats['categories']}
├─ Événements d'historique: {stats['total_history_events']}
└─ Clés: {', '.join(stats['keys']) if stats['keys'] else 'Aucune'}"""
        
        return status
    except Exception as e:
        logger.error(f"❌ Erreur lors de la récupération du statut: {e}")
        return f"❌ Erreur: {str(e)}"


@tool("Clear Memory")
def clear_shared_memory() -> str:
    """
    Clear all data from shared memory (for new queries).
    
    Returns:
        Confirmation message
    """
    try:
        memory = get_shared_memory()
        memory.clear()
        return "✅ Mémoire partagée effacée"
    except Exception as e:
        logger.error(f"❌ Erreur lors de l'effacement de la mémoire: {e}")
        return f"❌ Erreur: {str(e)}"


@tool("Get Workflow History")
def get_workflow_history() -> str:
    """
    Get the complete workflow history from shared memory.
    
    Returns:
        Formatted workflow history
    """
    try:
        memory = get_shared_memory()
        history = memory.get_workflow_history()
        
        if not history:
            return "❌ Aucun historique disponible"
        
        formatted = "📋 Historique du Flux de Travail:\n"
        for i, event in enumerate(history, 1):
            formatted += f"\n{i}. [{event.get('agent', 'Unknown')}] {event.get('action', 'Unknown')}\n"
            if event.get('details'):
                formatted += f"   Détails: {event['details']}\n"
        
        return formatted
    except Exception as e:
        logger.error(f"❌ Erreur lors de la récupération de l'historique: {e}")
        return f"❌ Erreur: {str(e)}"


# =====================================================================
# TOOL COLLECTIONS FOR AGENTS
# =====================================================================

MEMORY_TOOLS = [
    store_query_in_memory,
    get_query_from_memory,
    store_documents_in_memory,
    get_documents_from_memory,
    store_answer_in_memory,
    get_answer_from_memory,
]

MEMORY_MANAGEMENT_TOOLS = [
    get_memory_status,
    clear_shared_memory,
    get_workflow_history,
]

ALL_MEMORY_TOOLS = MEMORY_TOOLS + MEMORY_MANAGEMENT_TOOLS
