#!/usr/bin/env python
"""
Example: Using Shared Memory with Multi-Agent StackEasy

This example demonstrates how to use the shared memory system
for inter-agent communication in the StackEasy RAG system.
"""

import os
import sys
import logging

# Setup path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s'
)
logger = logging.getLogger(__name__)


def example_1_basic_memory():
    """Example 1: Basic memory operations."""
    print("\n" + "="*60)
    print("Example 1: Basic Shared Memory Operations")
    print("="*60)
    
    from src.crewai_integration.shared_memory import get_shared_memory
    
    # Get memory instance
    memory = get_shared_memory()
    
    # Store a query
    print("\n📝 Storing user query...")
    memory.store_query("Qu'est-ce que StackEasy?", top_k=5)
    
    # Retrieve the query
    print("📖 Retrieving query...")
    query = memory.get_query()
    print(f"   Query: {query['query']}")
    print(f"   Top-K: {query['top_k']}")
    
    # Get statistics
    print("\n📊 Memory Statistics:")
    memory.print_stats()


def example_2_document_storage():
    """Example 2: Document storage and retrieval."""
    print("\n" + "="*60)
    print("Example 2: Document Storage and Retrieval")
    print("="*60)
    
    from src.crewai_integration.shared_memory import get_shared_memory
    
    memory = get_shared_memory()
    memory.clear()  # Start fresh
    
    # Store documents
    print("\n📚 Storing documents...")
    documents = [
        {
            "text": "StackEasy est un système RAG multi-agent basé sur CrewAI.",
            "source": "guide.pdf",
            "page": 1
        },
        {
            "text": "La mémoire partagée permet la communication entre agents.",
            "source": "architecture.md",
            "page": 2
        }
    ]
    
    memory.store_documents(documents, agent="Retrieval Agent")
    print(f"   Stored {len(documents)} documents")
    
    # Retrieve documents
    print("\n📖 Retrieving documents...")
    retrieved = memory.get_documents()
    for i, doc in enumerate(retrieved):
        print(f"   [{i}] {doc['source']} (Page {doc['page']})")
    
    # Get statistics
    print("\n📊 Memory Statistics:")
    memory.print_stats()


def example_3_workflow_history():
    """Example 3: Workflow history tracking."""
    print("\n" + "="*60)
    print("Example 3: Workflow History Tracking")
    print("="*60)
    
    from src.crewai_integration.shared_memory import get_shared_memory
    
    memory = get_shared_memory()
    memory.clear()
    
    # Simulate agent actions
    print("\n🚀 Simulating agent workflow...")
    
    memory.record_agent_action(
        agent="User",
        action="Submitted query",
        details={"query": "Qu'est-ce que StackEasy?", "timestamp": "2024-12-04"}
    )
    
    memory.record_agent_action(
        agent="Retrieval Agent",
        action="Searching Weaviate",
        details={"top_k": 5, "query_length": 20}
    )
    
    memory.record_agent_action(
        agent="Retrieval Agent",
        action="Retrieved documents",
        details={"document_count": 5}
    )
    
    memory.record_agent_action(
        agent="Synthesis Agent",
        action="Synthesizing answer",
        details={"model": "mistral", "temperature": 0.5}
    )
    
    memory.record_agent_action(
        agent="Synthesis Agent",
        action="Answer generated",
        details={"answer_length": 250}
    )
    
    # Display history
    print("\n📋 Workflow History:")
    history = memory.get_workflow_history()
    for i, event in enumerate(history, 1):
        print(f"\n{i}. [{event['agent']}] {event['action']}")
        if event['details']:
            for key, value in event['details'].items():
                print(f"   - {key}: {value}")


def example_4_context_building():
    """Example 4: Context building for agents."""
    print("\n" + "="*60)
    print("Example 4: Context Building for Agents")
    print("="*60)
    
    from src.crewai_integration.shared_memory import get_shared_memory
    
    memory = get_shared_memory()
    memory.clear()
    
    # Setup memory with query and documents
    print("\n📝 Setting up memory context...")
    memory.store_query("Comment utiliser StackEasy?", top_k=3)
    
    documents = [
        {
            "text": "StackEasy utilise CrewAI pour l'orchestration multi-agent.",
            "source": "guide_utilisateur.pdf",
            "page": 5
        },
        {
            "text": "La mémoire partagée facilite la communication entre agents.",
            "source": "architecture.md",
            "page": 3
        }
    ]
    memory.store_documents(documents)
    
    # Build context for retrieval agent
    print("\n🔍 Retrieval Agent Context:")
    retrieval_context = memory.build_retrieval_context()
    print(retrieval_context)
    
    # Build context for synthesis agent
    print("\n✍️  Synthesis Agent Context:")
    synthesis_context = memory.build_synthesis_context()
    print(synthesis_context)


def example_5_memory_stats():
    """Example 5: Memory statistics and monitoring."""
    print("\n" + "="*60)
    print("Example 5: Memory Statistics and Monitoring")
    print("="*60)
    
    from src.crewai_integration.shared_memory import get_shared_memory
    
    memory = get_shared_memory()
    memory.clear()
    
    # Build up memory
    print("\n📝 Building memory content...")
    memory.store_query("Test query", top_k=5)
    
    docs = [{"text": "Doc 1", "source": "file.pdf", "page": 1}]
    memory.store_documents(docs)
    
    memory.store_answer("This is a test answer")
    
    memory.record_agent_action("Agent1", "Action 1")
    memory.record_agent_action("Agent2", "Action 2")
    
    # Get and display statistics
    print("\n📊 Full Statistics:")
    memory.print_stats()
    
    # Get agent-specific history
    print("\n📋 Agent-Specific History:")
    print("\nAgent1 Actions:")
    agent1_history = memory.get_agent_history("Agent1")
    for event in agent1_history:
        print(f"  - {event['action']}")
    
    print("\nAgent2 Actions:")
    agent2_history = memory.get_agent_history("Agent2")
    for event in agent2_history:
        print(f"  - {event['action']}")


def example_6_singleton_pattern():
    """Example 6: Singleton pattern - same instance everywhere."""
    print("\n" + "="*60)
    print("Example 6: Singleton Pattern")
    print("="*60)
    
    from src.crewai_integration.shared_memory import get_shared_memory, reset_shared_memory
    
    # Get first instance
    print("\n🔗 Getting first memory instance...")
    memory1 = get_shared_memory()
    memory1.store_query("Test query 1", top_k=5)
    
    # Get second instance
    print("🔗 Getting second memory instance...")
    memory2 = get_shared_memory()
    
    # They should be the same object
    print(f"\n✅ memory1 is memory2: {memory1 is memory2}")
    
    # Data stored in memory1 is accessible from memory2
    print(f"✅ Query stored in memory1: {memory2.get_query()['query']}")
    
    # Reset and create new instance
    print("\n🔄 Resetting memory...")
    reset_shared_memory()
    
    memory3 = get_shared_memory()
    print(f"✅ memory1 is not memory3: {memory1 is not memory3}")
    print(f"✅ memory3 is empty: {memory3.get_query() is None}")


def example_7_multi_agent_simulation():
    """Example 7: Simulate complete multi-agent workflow."""
    print("\n" + "="*60)
    print("Example 7: Multi-Agent Workflow Simulation")
    print("="*60)
    
    from src.crewai_integration.shared_memory import get_shared_memory
    
    memory = get_shared_memory()
    memory.clear()
    
    print("\n🚀 Starting simulated multi-agent workflow...\n")
    
    # User Input
    print("👤 [USER] Submitting question...")
    user_query = "Qu'est-ce que la mémoire partagée?"
    memory.store_query(user_query, top_k=3)
    memory.record_agent_action("User", "Query submitted", {"query": user_query})
    
    # Retrieval Agent
    print("\n🔍 [RETRIEVAL AGENT] Processing query...")
    query = memory.get_query()
    print(f"   Retrieved query: {query['query']}")
    
    documents = [
        {
            "text": "La mémoire partagée permet aux agents de partager le contexte.",
            "source": "doc1.pdf",
            "page": 1
        },
        {
            "text": "Elle améliore la qualité des réponses en évitant les recherches dupliquées.",
            "source": "doc2.pdf",
            "page": 2
        }
    ]
    
    memory.store_documents(documents, agent="Retrieval Agent")
    memory.record_agent_action(
        "Retrieval Agent",
        f"Retrieved {len(documents)} documents",
        {"query": query['query'], "count": len(documents)}
    )
    print(f"   Stored {len(documents)} documents in memory")
    
    # Synthesis Agent
    print("\n✍️  [SYNTHESIS AGENT] Generating answer...")
    docs = memory.get_documents()
    q = memory.get_query()
    
    print(f"   Retrieved {len(docs)} documents from memory")
    print(f"   Query: {q['query']}")
    
    answer = f"La mémoire partagée est un système qui permet aux agents de StackEasy de partager le contexte. "
    answer += f"Elle améliore la qualité des réponses et évite les recherches redondantes."
    
    memory.store_answer(answer, agent="Synthesis Agent", sources=[0, 1])
    memory.record_agent_action(
        "Synthesis Agent",
        "Answer generated",
        {"answer_length": len(answer)}
    )
    print(f"   Generated answer ({len(answer)} chars)")
    
    # Results
    print("\n📊 Workflow Complete!")
    memory.print_stats()
    
    print("\n📋 Complete Workflow Timeline:")
    history = memory.get_workflow_history()
    for i, event in enumerate(history, 1):
        print(f"{i}. [{event['agent']}] {event['action']}")


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("🧠 StackEasy Shared Memory Examples")
    print("="*60)
    
    try:
        # Run examples
        example_1_basic_memory()
        example_2_document_storage()
        example_3_workflow_history()
        example_4_context_building()
        example_5_memory_stats()
        example_6_singleton_pattern()
        example_7_multi_agent_simulation()
        
        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
