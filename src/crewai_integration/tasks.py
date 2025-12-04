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
from crewai_integration.config_loader import get_task_config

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
    config = get_task_config("ingest_document_task")
    
    return Task(
        description=config.get("description", ""),
        expected_output=config.get("expected_output", ""),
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
    config = get_task_config("retrieve_documents_task")
    
    return Task(
        description=config.get("description", ""),
        expected_output=config.get("expected_output", ""),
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
    config = get_task_config("synthesize_answer_task")
    
    return Task(
        description=config.get("description", ""),
        expected_output=config.get("expected_output", ""),
        agent=agent,
        async_execution=False
    )


# =====================================================================
# WORKFLOW TASKS (For Sequential Processing)
# =====================================================================

def create_workflow_ingest_task(agent) -> Task:
    """Task for ingestion in a multi-step workflow."""
    config = get_task_config("ingest_document_task")
    return Task(
        description=config.get("description", ""),
        expected_output=config.get("expected_output", ""),
        agent=agent,
        async_execution=False
    )


def create_workflow_retrieve_task(agent) -> Task:
    """Task for retrieval in a multi-step workflow."""
    config = get_task_config("retrieve_documents_task")
    return Task(
        description=config.get("description", ""),
        expected_output=config.get("expected_output", ""),
        agent=agent,
        async_execution=False
    )


def create_workflow_answer_task(agent) -> Task:
    """Task for answer synthesis in a multi-step workflow."""
    config = get_task_config("synthesize_answer_task")
    return Task(
        description=config.get("description", ""),
        expected_output=config.get("expected_output", ""),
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
