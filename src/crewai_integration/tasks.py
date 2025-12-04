"""
CrewAI Tasks for StackEasy RAG System

Defines tasks that agents will execute:
- IngestDocumentTask
- RetrieveDocumentsTask
- SynthesizeAnswerTask
"""

import os
import sys
import logging

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from crewai import Task

logger = logging.getLogger(__name__)


# =====================================================================
# INGESTION TASKS
# =====================================================================

def create_ingest_document_task(agent) -> Task:
    """
    Create task for ingesting a document.
    
    Args:
        agent: IngestionAgent instance
    
    Returns:
        Task instance
    """
    return Task(
        description="""Ingest and process a document:
1. Read the document from {file_path}
2. Chunk the text into {chunk_size} word chunks with {overlap} word overlap
3. Compute embeddings for all chunks
4. Store chunks and embeddings in Weaviate

Ensure all steps are completed successfully and report the number of chunks stored.""",
        expected_output="""A detailed report with:
- Number of pages extracted
- Number of chunks created
- Number of embeddings computed
- Number of chunks successfully stored in Weaviate
- Total processing time
- Any errors encountered""",
        agent=agent,
        async_execution=False
    )


# =====================================================================
# RETRIEVAL TASKS
# =====================================================================

def create_retrieve_documents_task(agent) -> Task:
    """
    Create task for retrieving documents.
    
    Args:
        agent: RetrievalAgent instance
    
    Returns:
        Task instance
    """
    return Task(
        description="""Search for documents relevant to the user query:
1. Understand the user's query: {query}
2. Embed the query using the same model as the documents
3. Search Weaviate for the top {top_k} most similar documents
4. Evaluate relevance and return the most useful documents

Focus on finding documents that directly answer or relate to the user's query.""",
        expected_output="""A comprehensive list of relevant documents with:
- Document text content
- Source file path
- Page number (if available)
- Relevance score
- Brief explanation of why each document is relevant
- Total number of documents found""",
        agent=agent,
        async_execution=False
    )


# =====================================================================
# SYNTHESIS TASKS
# =====================================================================

def create_synthesize_answer_task(agent) -> Task:
    """
    Create task for synthesizing answers.
    
    Args:
        agent: AnswerSynthesisAgent instance
    
    Returns:
        Task instance
    """
    return Task(
        description="""Generate a comprehensive answer based on retrieved documents:
1. Review the user's query: {query}
2. Analyze all provided documents: {documents}
3. Extract relevant information from the documents
4. Synthesize a clear, accurate answer that directly addresses the query
5. Cite sources for each piece of information
6. If information is incomplete or missing, acknowledge this

Rules:
- Only use information from provided documents
- Don't invent or assume information
- Cite specific sources for each claim
- Keep the answer concise but complete
- If you can't find an answer, say so explicitly""",
        expected_output="""A well-structured answer containing:
- Direct answer to the user's query
- Supporting evidence from the documents
- Source citations (document references)
- Confidence level in the answer
- Any caveats or limitations
- Suggestion for follow-up questions if needed""",
        agent=agent,
        async_execution=False
    )


# =====================================================================
# WORKFLOW TASKS (For Sequential Processing)
# =====================================================================

def create_workflow_ingest_task(agent) -> Task:
    """Task for ingestion in a multi-step workflow."""
    return Task(
        description="""Complete document ingestion workflow:
File path: {file_path}
Chunk size: {chunk_size}
Overlap: {overlap}

Execute the full pipeline: read → chunk → embed → store""",
        expected_output="Number of chunks successfully ingested",
        agent=agent,
        async_execution=False
    )


def create_workflow_retrieve_task(agent) -> Task:
    """Task for retrieval in a multi-step workflow."""
    return Task(
        description="""Retrieve documents for the query:
Query: {query}
Top-k: {top_k}

Find and return the most relevant documents.""",
        expected_output="List of top-k relevant documents with scores",
        agent=agent,
        async_execution=False
    )


def create_workflow_answer_task(agent) -> Task:
    """Task for answer synthesis in a multi-step workflow."""
    return Task(
        description="""Generate answer from retrieved documents:
Query: {query}
Documents: {documents}

Create a comprehensive, cited answer.""",
        expected_output="Synthesized answer with sources",
        agent=agent,
        async_execution=False
    )


# =====================================================================
# CONVENIENCE FUNCTIONS
# =====================================================================

def get_ingestion_tasks(agent) -> list:
    """Get all ingestion-related tasks."""
    return [
        create_ingest_document_task(agent)
    ]


def get_query_tasks(retrieval_agent, synthesis_agent) -> list:
    """Get all query-related tasks (retrieval + synthesis)."""
    return [
        create_retrieve_documents_task(retrieval_agent),
        create_synthesize_answer_task(synthesis_agent)
    ]


def get_all_tasks(ingestion_agent, retrieval_agent, synthesis_agent) -> list:
    """Get all tasks for the complete pipeline."""
    return [
        create_ingest_document_task(ingestion_agent),
        create_retrieve_documents_task(retrieval_agent),
        create_synthesize_answer_task(synthesis_agent)
    ]


def get_workflow_tasks(ingestion_agent, retrieval_agent, synthesis_agent) -> list:
    """Get tasks optimized for sequential workflow."""
    return [
        create_workflow_ingest_task(ingestion_agent),
        create_workflow_retrieve_task(retrieval_agent),
        create_workflow_answer_task(synthesis_agent)
    ]
