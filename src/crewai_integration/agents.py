"""
CrewAI Agents for StackEasy RAG System

Defines three main agents:
1. IngestionAgent - Handles document ingestion, chunking, embedding
2. RetrievalAgent - Performs semantic search
3. AnswerSynthesisAgent - Generates answers via LLM
"""

import os
import sys
import logging
from typing import Optional

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from crewai import Agent, LLM
from crewai_integration.tools import (
    INGESTION_TOOLS,
    RETRIEVAL_TOOLS,
    SYNTHESIS_TOOLS,
    UTILITY_TOOLS,
    COLLABORATION_TOOLS
)
from crewai_integration.config_loader import get_agent_role

logger = logging.getLogger(__name__)


# =====================================================================
# LLM Configuration for Agents
# =====================================================================

def get_ollama_llm(model: Optional[str] = None) -> LLM:
    """
    Create an Ollama LLM instance for agents.
    
    Args:
        model: Model name (defaults to OLLAMA_MODEL env var)
    
    Returns:
        LLM instance configured for Ollama
    """
    model = model or os.getenv("OLLAMA_MODEL", "llama3.2")
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    
    return LLM(
        model=f"ollama/{model}",
        base_url=ollama_url,
        temperature=0.7,
        timeout=120
    )


def get_synthesis_llm() -> LLM:
    """
    Create an Ollama LLM instance optimized for answer synthesis.
    Uses Mistral for better clarity and multilingual support.
    
    Returns:
        LLM instance configured for Mistral
    """
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    
    return LLM(
        model="ollama/mistral",
        base_url=ollama_url,
        temperature=0.5,  # Lower temperature for more focused answers
        timeout=120
    )


# =====================================================================
# INGESTION AGENT
# =====================================================================

def create_ingestion_agent() -> Agent:
    """
    Create the Ingestion Agent.
    
    Responsibilities:
    - Read documents (PDF, DOCX, TXT, MD)
    - Split text into chunks with overlap
    - Compute embeddings via Ollama
    - Store chunks in Weaviate
    
    Returns:
        Agent instance
    """
    config = get_agent_role("ingestion_agent")
    
    return Agent(
        role=config.get("role", "Document Ingestion Specialist"),
        goal=config.get("goal", "Ingest documents, chunk them, compute embeddings, and store them in Weaviate"),
        backstory=config.get("backstory", "You are an expert at handling document ingestion pipelines."),
        tools=INGESTION_TOOLS,
        llm=get_ollama_llm(),
        max_iter=2,  # Reduced from 5
        memory=False,
        verbose=True
    )


# =====================================================================
# RETRIEVAL AGENT
# =====================================================================

def create_retrieval_agent() -> Agent:
    """
    Create the Retrieval Agent.
    
    Responsibilities:
    - Parse user queries
    - Perform semantic search in Weaviate
    - Rank and filter results
    - Return relevant documents
    
    Returns:
        Agent instance
    """
    config = get_agent_role("retrieval_agent")
    
    return Agent(
        role=config.get("role", "Information Retrieval Expert"),
        goal=config.get("goal", "Find the most relevant documents for user queries using semantic search"),
        backstory=config.get("backstory", "You are a world-class information retrieval specialist."),
        tools=RETRIEVAL_TOOLS,
        llm=get_ollama_llm(),
        max_iter=2,  # Reduced from 3
        memory=False,
        verbose=True
    )


# =====================================================================
# ANSWER SYNTHESIS AGENT
# =====================================================================

def create_answer_synthesis_agent() -> Agent:
    """
    Create the Answer Synthesis Agent.
    
    Responsibilities:
    - Take user queries and retrieved documents
    - Generate comprehensive, accurate answers
    - Cite sources
    - Ensure factual consistency
    
    Returns:
        Agent instance
    """
    config = get_agent_role("synthesis_agent")
    
    return Agent(
        role=config.get("role", "Answer Synthesis Expert"),
        goal=config.get("goal", "Generate accurate, comprehensive answers based on retrieved documents and user queries"),
        backstory=config.get("backstory", "You are a master at synthesizing information into clear, accurate answers."),
        tools=SYNTHESIS_TOOLS,
        llm=get_synthesis_llm(),  # Use Mistral for better synthesis
        max_iter=2,  # Reduced from 4
        memory=False,
        verbose=True
    )


# =====================================================================
# UTILITY AGENTS (Optional)
# =====================================================================

def create_supervisor_agent() -> Agent:
    """
    Create a Supervisor Agent for managing the crew.
    
    This agent oversees the workflow and delegates tasks to appropriate agents.
    
    Returns:
        Agent instance
    """
    config = get_agent_role("supervisor_agent")
    
    return Agent(
        role=config.get("role", "Crew Supervisor"),
        goal=config.get("goal", "Supervise and coordinate the RAG pipeline workflow efficiently"),
        backstory=config.get("backstory", "You are an expert project manager and supervisor."),
        tools=COLLABORATION_TOOLS + UTILITY_TOOLS,
        llm=get_ollama_llm(),
        max_iter=2,  # Reduced from 10
        memory=False,
        verbose=True
    )


# =====================================================================
# CONVENIENCE FUNCTIONS
# =====================================================================

def get_all_agents() -> dict:
    """
    Create and return all agents.
    
    Returns:
        Dictionary with all agent instances
    """
    return {
        "ingestion": create_ingestion_agent(),
        "retrieval": create_retrieval_agent(),
        "synthesis": create_answer_synthesis_agent(),
        "supervisor": create_supervisor_agent()
    }


def get_ingestion_agents() -> dict:
    """Get only ingestion-related agents."""
    return {"ingestion": create_ingestion_agent()}


def get_query_agents() -> dict:
    """Get only query-related agents (retrieval + synthesis)."""
    return {
        "retrieval": create_retrieval_agent(),
        "synthesis": create_answer_synthesis_agent()
    }
