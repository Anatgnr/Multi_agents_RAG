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
from crewai_integration.shared_memory import get_shared_memory, reset_shared_memory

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
                memory=False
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
                memory=False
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
        Ingest a document directly using tools (bypasses agent for reliability).
        
        Args:
            file_path: Path to the document
            chunk_size: Size of each chunk (words)
            overlap: Overlap between chunks (words)
            reset: Whether to reset Weaviate before ingestion
        
        Returns:
            Result dict with ingestion status and metadata
        """
        logger.info(f"📄 Starting direct ingestion workflow for: {file_path}")
        
        try:
            # Import internal functions directly (not Tool objects)
            from crewai_integration.tools import (
                _read_document,
                _chunk_text,
                _compute_embeddings,
                _store_in_weaviate
            )
            
            # Step 1: Read document
            logger.info(f"📖 Step 1/4: Reading document...")
            pages = _read_document(file_path)
            if not pages:
                raise ValueError(f"Failed to read document: {file_path}")
            logger.info(f"   ✅ {len(pages)} page(s) extracted")
            
            # Step 2: Chunk text
            logger.info(f"✂️  Step 2/4: Chunking text (size={chunk_size}, overlap={overlap})...")
            chunks = _chunk_text(pages, chunk_size=chunk_size, overlap=overlap)
            if not chunks:
                raise ValueError("Failed to chunk document")
            logger.info(f"   ✅ {len(chunks)} chunk(s) created")
            
            # Step 3: Compute embeddings
            logger.info(f"🧠 Step 3/4: Computing embeddings...")
            embeddings = _compute_embeddings(chunks)
            if not embeddings or len(embeddings) != len(chunks):
                raise ValueError(f"Embedding mismatch: {len(embeddings)} vs {len(chunks)}")
            logger.info(f"   ✅ {len(embeddings)} embedding(s) generated")
            
            # Step 4: Store in Weaviate
            logger.info(f"💾 Step 4/4: Storing in Weaviate...")
            store_result = _store_in_weaviate(chunks, embeddings, reset=reset)
            logger.info(f"   ✅ {store_result}")
            
            logger.info("✅ Direct ingestion workflow completed successfully")
            
            return {
                "success": True,
                "workflow": "ingestion",
                "file_path": file_path,
                "pages": len(pages),
                "chunks": len(chunks),
                "embeddings": len(embeddings),
                "result": store_result,
                "chunk_size": chunk_size,
                "overlap": overlap
            }
        except Exception as e:
            logger.error(f"❌ Ingestion workflow failed: {e}")
            import traceback
            traceback.print_exc()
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
        top_k: int = 5,
        use_shared_memory: bool = True
    ) -> Dict[str, Any]:
        """
        Answer a user question using multi-agent orchestration with shared memory.
        
        Orchestrates: Retrieval Agent → Synthesis Agent (via Supervisor)
        Uses shared memory to pass context between agents.
        
        Args:
            query: User question
            top_k: Number of documents to retrieve
            use_shared_memory: Whether to use shared memory for inter-agent communication
        
        Returns:
            Result dict with answer and metadata
        """
        logger.info(f"❓ Starting multi-agent query workflow for: {query}")
        logger.info(f"   Shared memory: {'Enabled' if use_shared_memory else 'Disabled'}")
        
        try:
            # Initialize shared memory if enabled
            if use_shared_memory:
                memory = get_shared_memory()
                memory.clear()  # Clear previous query data
                memory.store_query(query, top_k=top_k)
                logger.info("✅ Query stored in shared memory")
            
            inputs = {
                "query": query,
                "top_k": top_k,
                "documents": ""  # Will be populated by retrieval agent
            }
            
            # Create query crew with sequential process (faster)
            # Sequential: retrieval → synthesis (no supervisor overhead)
            query_crew = Crew(
                agents=[
                    self.retrieval_agent,
                    self.synthesis_agent
                ],
                tasks=[
                    self.retrieve_task,
                    self.synthesize_task
                ],
                process="sequential",  # Changed from hierarchical for speed
                verbose=True,
                memory=False
            )
            
            logger.info("🚀 Starting multi-agent orchestration...")
            result = query_crew.kickoff(inputs=inputs)
            
            # Extract answer from CrewOutput
            answer = str(result).strip() if result else "No answer generated"
            
            logger.info(f"Raw crew result type: {type(result)}")
            logger.info(f"Raw result (first 500 chars): {answer[:500]}")
            
            # Handle CrewOutput object
            if hasattr(result, 'output'):
                answer = str(result.output).strip()
            
            # Clean up CrewAI formatting artifacts
            if "Final Answer:" in answer:
                answer = answer.split("Final Answer:")[-1].strip()
            
            # Remove thought/action patterns
            lines = []
            for line in answer.split('\n'):
                line = line.strip()
                if line and not any(x in line for x in ['Thought:', 'Action:', 'Observation:', 'Tool:', 'Tool Input:']):
                    lines.append(line)
            
            answer = ' '.join(lines).strip() if lines else answer
            
            # Clean up document references
            import re
            sources_match = re.search(r'Sources?\s*:\s*([\[\d,\s\]]+)', answer, re.IGNORECASE)
            sources_text = None
            
            if sources_match:
                sources_str = sources_match.group(1)
                source_nums = re.findall(r'\[?(\d+)\]?', sources_str)
                if source_nums:
                    unique_sources = sorted(set(source_nums))
                    sources_text = f"(Sources: Document {', '.join(unique_sources)})"
                answer = re.sub(r'Sources?\s*:\s*[\[\d,\s\]]*', '', answer, flags=re.IGNORECASE)
            
            answer = ' '.join(answer.split()).strip()
            
            if sources_text:
                answer = f"{answer} {sources_text}"
            
            # Store answer in shared memory if enabled
            if use_shared_memory:
                memory = get_shared_memory()
                memory.store_answer(answer, agent="synthesis_agent", sources=None)
                memory.print_stats()
                logger.info("✅ Answer stored in shared memory")
            
            logger.info("✅ Multi-agent query workflow completed successfully")
            
            return {
                "success": True,
                "workflow": "query",
                "query": query,
                "result": answer,
                "top_k": top_k
            }
        except Exception as e:
            logger.error(f"❌ Query workflow failed: {e}")
            import traceback
            traceback.print_exc()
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
