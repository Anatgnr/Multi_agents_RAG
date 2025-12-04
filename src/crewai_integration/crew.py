"""
StackEasy RAG Crew - Main Orchestrator

Manages the complete RAG workflow using CrewAI with agents:
- Ingestion (document reading, chunking, embedding, storage)
- Retrieval (semantic search)
- Answer Synthesis (LLM-based answer generation)
"""

import os
import sys
import logging
from typing import Dict, Any, Optional

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from crewai import Crew
from crewai_integration.agents import (
    create_ingestion_agent,
    create_retrieval_agent,
    create_answer_synthesis_agent,
    create_supervisor_agent,
    get_ollama_llm
)
from crewai_integration.tasks import (
    create_ingest_document_task,
    create_retrieve_documents_task,
    create_synthesize_answer_task
)

logger = logging.getLogger(__name__)


# =====================================================================
# STACKEASY RAG CREW
# =====================================================================

class StackEasyRagCrew:
    """
    Main orchestrator for the StackEasy RAG system using CrewAI.
    
    Manages ingestion, retrieval, and synthesis workflows.
    """
    
    def __init__(self, process: str = "hierarchical", verbose: bool = True):
        """
        Initialize the StackEasy RAG Crew.
        
        Args:
            process: CrewAI process type ('sequential' or 'hierarchical')
            verbose: Whether to enable verbose output
        """
        self.process = process
        self.verbose = verbose
        
        logger.info("🚀 Initializing StackEasy RAG Crew...")
        
        # Create agents
        self.ingestion_agent = create_ingestion_agent()
        self.retrieval_agent = create_retrieval_agent()
        self.synthesis_agent = create_answer_synthesis_agent()
        self.supervisor_agent = create_supervisor_agent()
        
        # Create tasks
        self.ingest_task = create_ingest_document_task(self.ingestion_agent)
        self.retrieve_task = create_retrieve_documents_task(self.retrieval_agent)
        self.synthesize_task = create_synthesize_answer_task(self.synthesis_agent)
        
        # Create crew based on process type
        if process == "hierarchical":
            self.crew = Crew(
                agents=[
                    self.ingestion_agent,
                    self.retrieval_agent,
                    self.synthesis_agent
                ],
                tasks=[
                    self.ingest_task,
                    self.retrieve_task,
                    self.synthesize_task
                ],
                process="hierarchical",
                manager_llm=get_ollama_llm(),
                verbose=verbose,
                memory=True
            )
        else:
            self.crew = Crew(
                agents=[
                    self.ingestion_agent,
                    self.retrieval_agent,
                    self.synthesis_agent
                ],
                tasks=[
                    self.ingest_task,
                    self.retrieve_task,
                    self.synthesize_task
                ],
                process="sequential",
                verbose=verbose,
                memory=True
            )
        
        logger.info("✅ StackEasy RAG Crew initialized")

    # =====================================================================
    # INGESTION WORKFLOW
    # =====================================================================
    
    def ingest_document(
        self,
        file_path: str,
        chunk_size: int = 300,
        overlap: int = 50,
        reset: bool = False
    ) -> Dict[str, Any]:
        """
        Ingest a document using the IngestionAgent.
        
        Args:
            file_path: Path to the document
            chunk_size: Size of each chunk (words)
            overlap: Overlap between chunks (words)
            reset: Whether to reset Weaviate before ingestion
        
        Returns:
            Result dict with ingestion status and metadata
        """
        logger.info(f"📄 Starting ingestion workflow for: {file_path}")
        
        inputs = {
            "file_path": file_path,
            "chunk_size": chunk_size,
            "overlap": overlap,
            "reset": reset
        }
        
        try:
            # Create single-agent crew for ingestion
            ingestion_crew = Crew(
                agents=[self.ingestion_agent],
                tasks=[self.ingest_task],
                process="sequential",
                verbose=self.verbose,
                memory=True
            )
            
            result = ingestion_crew.kickoff(inputs=inputs)
            
            logger.info("✅ Ingestion workflow completed successfully")
            
            return {
                "success": True,
                "workflow": "ingestion",
                "file_path": file_path,
                "result": result,
                "chunk_size": chunk_size,
                "overlap": overlap
            }
        except Exception as e:
            logger.error(f"❌ Ingestion workflow failed: {e}")
            return {
                "success": False,
                "workflow": "ingestion",
                "error": str(e),
                "file_path": file_path
            }

    # =====================================================================
    # QUERY WORKFLOW
    # =====================================================================
    
    def answer_question(
        self,
        query: str,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Answer a user question using the complete RAG workflow.
        
        Executes: Retrieve documents → Synthesize answer
        
        Args:
            query: User question
            top_k: Number of documents to retrieve
        
        Returns:
            Result dict with answer and metadata
        """
        logger.info(f"❓ Starting query workflow for: {query}")
        
        inputs = {
            "query": query,
            "top_k": top_k
        }
        
        try:
            # Create query crew (retrieval + synthesis)
            query_crew = Crew(
                agents=[self.retrieval_agent, self.synthesis_agent],
                tasks=[self.retrieve_task, self.synthesize_task],
                process="sequential",
                verbose=self.verbose,
                memory=True
            )
            
            result = query_crew.kickoff(inputs=inputs)
            
            logger.info("✅ Query workflow completed successfully")
            
            return {
                "success": True,
                "workflow": "query",
                "query": query,
                "result": result,
                "top_k": top_k
            }
        except Exception as e:
            logger.error(f"❌ Query workflow failed: {e}")
            return {
                "success": False,
                "workflow": "query",
                "error": str(e),
                "query": query
            }

    # =====================================================================
    # FULL PIPELINE WORKFLOW
    # =====================================================================
    
    def full_pipeline(
        self,
        file_path: str,
        query: str,
        chunk_size: int = 300,
        overlap: int = 50,
        top_k: int = 5,
        reset: bool = False
    ) -> Dict[str, Any]:
        """
        Execute complete pipeline: ingest document then answer question.
        
        Args:
            file_path: Path to document
            query: User question
            chunk_size: Chunk size for ingestion
            overlap: Overlap for ingestion
            top_k: Documents to retrieve for query
            reset: Reset Weaviate before ingestion
        
        Returns:
            Result dict with both ingestion and query results
        """
        logger.info(f"🚀 Starting full pipeline workflow")
        logger.info(f"   File: {file_path}")
        logger.info(f"   Query: {query}")
        
        # Step 1: Ingest
        ingest_result = self.ingest_document(
            file_path=file_path,
            chunk_size=chunk_size,
            overlap=overlap,
            reset=reset
        )
        
        if not ingest_result["success"]:
            logger.error("Full pipeline failed at ingestion step")
            return {
                "success": False,
                "error": "Ingestion failed",
                "ingestion_result": ingest_result
            }
        
        # Step 2: Query
        query_result = self.answer_question(
            query=query,
            top_k=top_k
        )
        
        logger.info("✅ Full pipeline completed")
        
        return {
            "success": query_result["success"],
            "ingestion": ingest_result,
            "query": query_result
        }

    # =====================================================================
    # UTILITY METHODS
    # =====================================================================
    
    def get_agent_info(self) -> Dict[str, str]:
        """Get information about all agents."""
        return {
            "ingestion": f"Role: {self.ingestion_agent.role}",
            "retrieval": f"Role: {self.retrieval_agent.role}",
            "synthesis": f"Role: {self.synthesis_agent.role}",
            "supervisor": f"Role: {self.supervisor_agent.role}"
        }
    
    def get_crew_info(self) -> Dict[str, Any]:
        """Get information about the crew."""
        return {
            "process": str(self.process),
            "num_agents": len(self.crew.agents),
            "num_tasks": len(self.crew.tasks),
            "memory_enabled": self.crew.memory,
            "verbose": self.verbose
        }
    
    def reset(self) -> Dict[str, bool]:
        """Reset the crew (clear memory, reset Weaviate)."""
        try:
            logger.info("🔄 Resetting crew...")
            # Reset crew memory
            if hasattr(self.crew, 'memory') and self.crew.memory:
                self.crew.memory.clear()
            logger.info("✅ Crew reset successfully")
            return {"success": True}
        except Exception as e:
            logger.error(f"❌ Crew reset failed: {e}")
            return {"success": False, "error": str(e)}


# =====================================================================
# CONVENIENCE FUNCTIONS
# =====================================================================

def create_rag_crew(
    process: str = "hierarchical",
    verbose: bool = True
) -> StackEasyRagCrew:
    """
    Create and return a StackEasyRagCrew instance.
    
    Args:
        process: CrewAI process type ('sequential' or 'hierarchical')
        verbose: Enable verbose output
    
    Returns:
        StackEasyRagCrew instance
    """
    return StackEasyRagCrew(process=process, verbose=verbose)


def get_sequential_crew(verbose: bool = True) -> StackEasyRagCrew:
    """Create crew with sequential process."""
    return StackEasyRagCrew(process="sequential", verbose=verbose)


def get_hierarchical_crew(verbose: bool = True) -> StackEasyRagCrew:
    """Create crew with hierarchical process (supervisor)."""
    return StackEasyRagCrew(process="hierarchical", verbose=verbose)
