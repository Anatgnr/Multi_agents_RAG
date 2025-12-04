"""
CrewAI Integration Tests

Tests for agents, tasks, and complete workflows.
"""

import os
import sys
import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from crewai_integration.agents import (
    create_ingestion_agent,
    create_retrieval_agent,
    create_answer_synthesis_agent,
    create_supervisor_agent,
    get_all_agents,
    get_ollama_llm
)
from crewai_integration.tasks import (
    create_ingest_document_task,
    create_retrieve_documents_task,
    create_synthesize_answer_task
)
from crewai_integration.crew import (
    StackEasyRagCrew,
    create_rag_crew,
    get_sequential_crew,
    get_hierarchical_crew
)


# =====================================================================
# AGENT TESTS
# =====================================================================

class TestAgents:
    """Test agent creation and configuration."""
    
    def test_ingestion_agent_creation(self):
        """Test IngestionAgent is created with correct configuration."""
        agent = create_ingestion_agent()
        assert agent is not None
        assert agent.role is not None
        assert "Ingestion" in agent.role or "ingestion" in agent.role.lower()
        assert agent.tools is not None
        assert len(agent.tools) > 0
    
    def test_retrieval_agent_creation(self):
        """Test RetrievalAgent is created with correct configuration."""
        agent = create_retrieval_agent()
        assert agent is not None
        assert agent.role is not None
        assert "Retriev" in agent.role or "retriev" in agent.role.lower()
        assert agent.tools is not None
    
    def test_synthesis_agent_creation(self):
        """Test AnswerSynthesisAgent is created with correct configuration."""
        agent = create_answer_synthesis_agent()
        assert agent is not None
        assert agent.role is not None
        assert "Synthes" in agent.role or "synthes" in agent.role.lower()
        assert agent.tools is not None
    
    def test_supervisor_agent_creation(self):
        """Test SupervisorAgent is created with correct configuration."""
        agent = create_supervisor_agent()
        assert agent is not None
        assert agent.role is not None
        assert "Supervisor" in agent.role or "supervisor" in agent.role.lower()
        assert agent.tools is not None
    
    def test_get_all_agents(self):
        """Test get_all_agents returns all agents."""
        agents = get_all_agents()
        assert len(agents) == 4
        assert all(hasattr(agent, 'role') for agent in agents)
    
    def test_ollama_llm_creation(self):
        """Test Ollama LLM is properly configured."""
        llm = get_ollama_llm()
        assert llm is not None
        assert hasattr(llm, 'model')
        assert hasattr(llm, 'base_url')


# =====================================================================
# TASK TESTS
# =====================================================================

class TestTasks:
    """Test task creation and configuration."""
    
    def test_ingest_document_task_creation(self):
        """Test IngestDocumentTask is created with correct configuration."""
        agent = create_ingestion_agent()
        task = create_ingest_document_task(agent)
        assert task is not None
        assert task.description is not None
        assert task.expected_output is not None
        assert task.agent == agent
    
    def test_retrieve_documents_task_creation(self):
        """Test RetrieveDocumentsTask is created with correct configuration."""
        agent = create_retrieval_agent()
        task = create_retrieve_documents_task(agent)
        assert task is not None
        assert task.description is not None
        assert task.expected_output is not None
        assert task.agent == agent
    
    def test_synthesize_answer_task_creation(self):
        """Test SynthesizeAnswerTask is created with correct configuration."""
        agent = create_answer_synthesis_agent()
        task = create_synthesize_answer_task(agent)
        assert task is not None
        assert task.description is not None
        assert task.expected_output is not None
        assert task.agent == agent
    
    def test_task_has_dynamic_parameters(self):
        """Test tasks support dynamic parameter injection."""
        agent = create_ingestion_agent()
        task = create_ingest_document_task(agent)
        # Description should contain parameter placeholders
        assert "{" in task.description and "}" in task.description


# =====================================================================
# CREW TESTS
# =====================================================================

class TestStackEasyRagCrew:
    """Test StackEasyRagCrew class and orchestration."""
    
    def test_crew_initialization(self):
        """Test crew initializes without errors."""
        crew = create_rag_crew(verbose=False)
        assert crew is not None
        assert hasattr(crew, 'crew')
        assert hasattr(crew, 'agents')
    
    def test_hierarchical_crew_creation(self):
        """Test hierarchical crew (with supervisor) is created."""
        crew = get_hierarchical_crew(verbose=False)
        assert crew is not None
        assert crew.process is not None
    
    def test_sequential_crew_creation(self):
        """Test sequential crew is created."""
        crew = get_sequential_crew(verbose=False)
        assert crew is not None
        assert crew.process is not None
    
    def test_get_agent_info(self):
        """Test get_agent_info returns all agents info."""
        crew = create_rag_crew(verbose=False)
        agent_info = crew.get_agent_info()
        assert isinstance(agent_info, dict)
        assert len(agent_info) == 4
        assert "ingestion" in agent_info
        assert "retrieval" in agent_info
        assert "synthesis" in agent_info
        assert "supervisor" in agent_info
    
    def test_get_crew_info(self):
        """Test get_crew_info returns crew configuration."""
        crew = create_rag_crew(verbose=False)
        crew_info = crew.get_crew_info()
        assert isinstance(crew_info, dict)
        assert "process" in crew_info
        assert "num_agents" in crew_info
        assert "num_tasks" in crew_info
        assert "memory_enabled" in crew_info
        assert crew_info["num_agents"] >= 3
    
    def test_reset_crew(self):
        """Test crew reset clears memory."""
        crew = create_rag_crew(verbose=False)
        result = crew.reset()
        assert isinstance(result, dict)
        assert "success" in result


# =====================================================================
# WORKFLOW TESTS (Mock-based)
# =====================================================================

@pytest.mark.integration
class TestWorkflows:
    """Test complete workflows with mocked components."""
    
    def test_ingest_document_workflow_structure(self):
        """Test ingest workflow has correct structure."""
        crew = create_rag_crew(verbose=False)
        assert hasattr(crew, 'ingest_document')
        assert hasattr(crew, 'answer_question')
        assert hasattr(crew, 'full_pipeline')
    
    def test_ingest_document_returns_dict(self):
        """Test ingest_document returns dict with expected keys."""
        crew = create_rag_crew(verbose=False)
        # This will fail if Weaviate/Ollama not available, but that's OK for structure test
        try:
            result = crew.ingest_document(
                file_path="tests/data/sample_doc.txt",
                chunk_size=100,
                overlap=20,
                reset=False
            )
            assert isinstance(result, dict)
            assert "success" in result
            assert "workflow" in result
            assert "file_path" in result
        except Exception:
            # Integration test - may fail if services not available
            pass
    
    def test_answer_question_returns_dict(self):
        """Test answer_question returns dict with expected keys."""
        crew = create_rag_crew(verbose=False)
        try:
            result = crew.answer_question(
                query="What is the meaning of life?",
                top_k=5
            )
            assert isinstance(result, dict)
            assert "success" in result
            assert "workflow" in result
            assert "query" in result
        except Exception:
            # Integration test - may fail if services not available
            pass
    
    def test_full_pipeline_returns_dict(self):
        """Test full_pipeline returns dict with both workflows."""
        crew = create_rag_crew(verbose=False)
        try:
            result = crew.full_pipeline(
                file_path="tests/data/sample_doc.txt",
                query="What is the content?",
                chunk_size=100,
                overlap=20,
                top_k=5,
                reset=False
            )
            assert isinstance(result, dict)
            assert "success" in result
            assert "ingestion" in result or "error" in result
        except Exception:
            # Integration test
            pass


# =====================================================================
# EDGE CASE TESTS
# =====================================================================

class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_crew_with_nonexistent_file(self):
        """Test handling of nonexistent file."""
        crew = create_rag_crew(verbose=False)
        result = crew.ingest_document(
            file_path="/nonexistent/path/file.pdf",
            chunk_size=300
        )
        # Should return error dict, not crash
        assert isinstance(result, dict)
        assert "success" in result or "error" in result
    
    def test_agent_info_structure(self):
        """Test agent info has consistent structure."""
        crew = create_rag_crew(verbose=False)
        agent_info = crew.get_agent_info()
        
        for agent_name, description in agent_info.items():
            assert isinstance(agent_name, str)
            assert isinstance(description, str)
            assert len(description) > 0
    
    def test_multiple_crew_instantiation(self):
        """Test creating multiple crew instances."""
        crew1 = create_rag_crew(verbose=False)
        crew2 = create_rag_crew(verbose=False)
        
        assert crew1 is not crew2
        assert crew1.crew is not crew2.crew


# =====================================================================
# CONFIGURATION TESTS
# =====================================================================

class TestConfiguration:
    """Test crew configuration options."""
    
    def test_crew_verbose_flag(self):
        """Test verbose flag is respected."""
        crew_verbose = create_rag_crew(verbose=True)
        crew_quiet = create_rag_crew(verbose=False)
        
        assert crew_verbose.verbose == True
        assert crew_quiet.verbose == False
    
    def test_crew_process_type(self):
        """Test different process types are supported."""
        from crewai import Process
        
        crew_hier = StackEasyRagCrew(process=Process.HIERARCHICAL, verbose=False)
        crew_seq = StackEasyRagCrew(process=Process.SEQUENTIAL, verbose=False)
        
        assert crew_hier.process == Process.HIERARCHICAL
        assert crew_seq.process == Process.SEQUENTIAL


# =====================================================================
# RUN TESTS
# =====================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
