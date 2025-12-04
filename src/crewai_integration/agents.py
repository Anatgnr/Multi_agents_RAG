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
    UTILITY_TOOLS
)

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
    return Agent(
        role="Document Ingestion Specialist",
        goal="Ingest documents, chunk them, compute embeddings, and store them in Weaviate",
        backstory="""You are an expert at handling document ingestion pipelines.
Your expertise includes:
- Reading various document formats (PDF, DOCX, TXT, Markdown)
- Intelligently chunking text while preserving context
- Computing semantic embeddings using state-of-the-art models
- Efficiently storing embeddings in vector databases

You work methodically and ensure data quality at each step.""",
        tools=INGESTION_TOOLS,
        llm=get_ollama_llm(),
        max_iter=5,
        memory=True,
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
    return Agent(
        role="Information Retrieval Expert",
        goal="Find the most relevant documents for user queries using semantic search",
        backstory="""You are a world-class information retrieval specialist.
Your expertise includes:
- Understanding nuanced user queries
- Performing semantic search to find contextually relevant documents
- Ranking results by relevance and quality
- Filtering out irrelevant information

You are skilled at understanding user intent and returning exactly what they need.""",
        tools=RETRIEVAL_TOOLS,
        llm=get_ollama_llm(),
        max_iter=3,
        memory=True,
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
    return Agent(
        role="Answer Synthesis Expert",
        goal="Generate accurate, comprehensive answers based on retrieved documents and user queries",
        backstory="""You are a master at synthesizing information into clear, accurate answers.
Your expertise includes:
- Understanding complex questions and documents
- Generating comprehensive answers grounded in provided context
- Properly citing sources and maintaining factual accuracy
- Explaining concepts clearly and concisely
- Admitting when information is not available in the documents

You are known for your precision, clarity, and honesty in your responses.""",
        tools=SYNTHESIS_TOOLS,
        llm=get_ollama_llm(),
        max_iter=4,
        memory=True,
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
    return Agent(
        role="Crew Supervisor",
        goal="Supervise and coordinate the RAG pipeline workflow efficiently",
        backstory="""You are an expert project manager and supervisor.
Your role is to:
- Understand user requests
- Delegate tasks to the right agents
- Ensure workflow efficiency
- Monitor quality of outputs
- Handle errors gracefully

You have deep knowledge of the StackEasy RAG system architecture.""",
        tools=UTILITY_TOOLS,
        llm=get_ollama_llm(),
        max_iter=10,
        memory=True,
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
