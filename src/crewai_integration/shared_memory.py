"""
Shared Memory System for Multi-Agent Crew

Provides a centralized memory storage for all agents to share context,
retrieved documents, and intermediate results during the RAG workflow.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from threading import Lock

logger = logging.getLogger(__name__)


class SharedMemory:
    """
    Centralized memory for multi-agent collaboration.
    
    Stores:
    - User queries and context
    - Retrieved documents
    - Intermediate results
    - Agent interactions and decisions
    """
    
    def __init__(self):
        """Initialize the shared memory."""
        self.memory = {}
        self.lock = Lock()
        self.history = []
        logger.info("🧠 Initializing Shared Memory")
    
    # =====================================================================
    # CORE MEMORY OPERATIONS
    # =====================================================================
    
    def store(self, key: str, value: Any, agent: str = "system", category: str = "general") -> None:
        """
        Store a value in shared memory.
        
        Args:
            key: Memory key (e.g., "retrieved_documents", "user_query")
            value: Value to store (can be dict, list, string, etc.)
            agent: Agent name storing the value
            category: Category for organization (query, documents, results, etc.)
        """
        with self.lock:
            self.memory[key] = {
                "value": value,
                "agent": agent,
                "category": category,
                "timestamp": datetime.now().isoformat()
            }
            self._log_action("STORE", key, agent, category)
    
    def retrieve(self, key: str) -> Optional[Any]:
        """
        Retrieve a value from shared memory.
        
        Args:
            key: Memory key
        
        Returns:
            Stored value or None if not found
        """
        with self.lock:
            if key in self.memory:
                entry = self.memory[key]
                self._log_action("RETRIEVE", key, entry["agent"], entry["category"])
                return entry["value"]
        return None
    
    def exists(self, key: str) -> bool:
        """Check if a key exists in memory."""
        with self.lock:
            return key in self.memory
    
    def delete(self, key: str) -> bool:
        """
        Delete a key from memory.
        
        Args:
            key: Memory key to delete
        
        Returns:
            True if deleted, False if not found
        """
        with self.lock:
            if key in self.memory:
                del self.memory[key]
                self._log_action("DELETE", key, "system", "general")
                return True
        return False
    
    def clear(self) -> None:
        """Clear all memory."""
        with self.lock:
            self.memory.clear()
            self.history.clear()
            logger.info("🧠 Shared Memory cleared")
    
    # =====================================================================
    # SPECIALIZED STORAGE
    # =====================================================================
    
    def store_query(self, query: str, top_k: int = 5) -> None:
        """Store the user query and search parameters."""
        self.store(
            key="user_query",
            value={
                "query": query,
                "top_k": top_k,
                "timestamp": datetime.now().isoformat()
            },
            agent="user",
            category="query"
        )
        logger.info(f"📝 Stored user query: {query[:50]}...")
    
    def get_query(self) -> Optional[Dict]:
        """Get the stored user query."""
        return self.retrieve("user_query")
    
    def store_documents(self, documents: List[Dict], agent: str = "retrieval_agent") -> None:
        """
        Store retrieved documents.
        
        Args:
            documents: List of document dicts with text, source, page
            agent: Name of agent storing documents
        """
        self.store(
            key="retrieved_documents",
            value={
                "documents": documents,
                "count": len(documents),
                "timestamp": datetime.now().isoformat()
            },
            agent=agent,
            category="documents"
        )
        logger.info(f"📚 Stored {len(documents)} retrieved document(s)")
    
    def get_documents(self) -> Optional[List[Dict]]:
        """Get the stored retrieved documents."""
        doc_entry = self.retrieve("retrieved_documents")
        if doc_entry:
            return doc_entry.get("documents", [])
        return None
    
    def store_answer(self, answer: str, agent: str = "synthesis_agent", sources: List[int] = None) -> None:
        """
        Store the generated answer.
        
        Args:
            answer: The synthesized answer
            agent: Name of agent generating the answer
            sources: List of source document indices
        """
        self.store(
            key="final_answer",
            value={
                "answer": answer,
                "sources": sources or [],
                "timestamp": datetime.now().isoformat()
            },
            agent=agent,
            category="results"
        )
        logger.info(f"✅ Stored final answer ({len(answer)} chars)")
    
    def get_answer(self) -> Optional[str]:
        """Get the stored final answer."""
        answer_entry = self.retrieve("final_answer")
        if answer_entry:
            return answer_entry.get("answer")
        return None
    
    def store_intermediate_result(self, name: str, result: Any, agent: str) -> None:
        """
        Store intermediate result from an agent.
        
        Args:
            name: Name of the intermediate result
            result: The result value
            agent: Agent name that generated this result
        """
        self.store(
            key=f"intermediate_{name}",
            value=result,
            agent=agent,
            category="intermediate"
        )
        logger.info(f"🔄 Stored intermediate result: {name}")
    
    def get_intermediate_result(self, name: str) -> Optional[Any]:
        """Get an intermediate result by name."""
        return self.retrieve(f"intermediate_{name}")
    
    # =====================================================================
    # WORKFLOW TRACKING
    # =====================================================================
    
    def record_agent_action(self, agent: str, action: str, details: Dict = None) -> None:
        """
        Record an agent's action for tracing.
        
        Args:
            agent: Agent name
            action: Action description
            details: Additional details dict
        """
        record = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent,
            "action": action,
            "details": details or {}
        }
        self.history.append(record)
        logger.info(f"📋 [{agent}] {action}")
    
    def get_workflow_history(self) -> List[Dict]:
        """Get the complete workflow history."""
        return self.history.copy()
    
    def get_agent_history(self, agent: str) -> List[Dict]:
        """Get history for a specific agent."""
        return [h for h in self.history if h["agent"] == agent]
    
    # =====================================================================
    # CONTEXT BUILDING
    # =====================================================================
    
    def build_retrieval_context(self) -> str:
        """
        Build context for retrieval agent with user query.
        
        Returns:
            Formatted context string
        """
        query_entry = self.get_query()
        if not query_entry:
            return ""
        
        return f"""Contexte de Récupération:
Requête utilisateur: {query_entry.get('query', '')}
Nombre de documents attendus: {query_entry.get('top_k', 5)}"""
    
    def build_synthesis_context(self) -> str:
        """
        Build context for synthesis agent with query and documents.
        
        Returns:
            Formatted context string with query and retrieved documents
        """
        query_entry = self.get_query()
        documents = self.get_documents()
        
        context = ""
        
        if query_entry:
            context += f"Requête utilisateur: {query_entry.get('query', '')}\n\n"
        
        if documents:
            context += f"Documents récupérés ({len(documents)} total):\n"
            for i, doc in enumerate(documents):
                context += f"\n[Document {i}]\n"
                context += f"Source: {doc.get('source', 'Unknown')}\n"
                context += f"Page: {doc.get('page', 'N/A')}\n"
                context += f"Contenu: {doc.get('text', '')[:200]}...\n"
        
        return context
    
    # =====================================================================
    # STATISTICS & DEBUGGING
    # =====================================================================
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory usage statistics."""
        with self.lock:
            return {
                "total_keys": len(self.memory),
                "categories": self._count_by_category(),
                "total_history_events": len(self.history),
                "keys": list(self.memory.keys())
            }
    
    def _count_by_category(self) -> Dict[str, int]:
        """Count memory entries by category."""
        counts = {}
        for entry in self.memory.values():
            category = entry.get("category", "unknown")
            counts[category] = counts.get(category, 0) + 1
        return counts
    
    def print_stats(self) -> None:
        """Print memory statistics to console."""
        stats = self.get_stats()
        print("\n" + "="*50)
        print("🧠 Shared Memory Statistics")
        print("="*50)
        print(f"Total Keys: {stats['total_keys']}")
        print(f"By Category: {stats['categories']}")
        print(f"History Events: {stats['total_history_events']}")
        if stats['keys']:
            print(f"Keys: {', '.join(stats['keys'])}")
        print("="*50 + "\n")
    
    def _log_action(self, action: str, key: str, agent: str, category: str) -> None:
        """Internal logging helper."""
        logger.debug(f"[{action}] Key: {key}, Agent: {agent}, Category: {category}")


# =====================================================================
# SINGLETON INSTANCE
# =====================================================================

_shared_memory_instance = None
_memory_lock = Lock()


def get_shared_memory() -> SharedMemory:
    """
    Get or create the shared memory singleton.
    
    Returns:
        Shared memory instance
    """
    global _shared_memory_instance
    
    if _shared_memory_instance is None:
        with _memory_lock:
            if _shared_memory_instance is None:
                _shared_memory_instance = SharedMemory()
                logger.info("✅ Shared Memory initialized (singleton)")
    
    return _shared_memory_instance


def reset_shared_memory() -> None:
    """Reset the shared memory instance."""
    global _shared_memory_instance
    
    with _memory_lock:
        if _shared_memory_instance:
            _shared_memory_instance.clear()
        _shared_memory_instance = None
        logger.info("🔄 Shared Memory reset")
