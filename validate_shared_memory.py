#!/usr/bin/env python
"""
StackEasy Shared Memory System - Validation Script

Validates that all components of the shared memory system are working correctly.
Run this after implementation to ensure everything is properly integrated.
"""

import os
import sys
import logging

# Setup path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "."))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


def check_files_exist():
    """Check that all required files exist."""
    print("\n" + "="*60)
    print("✓ CHECKING FILES")
    print("="*60)
    
    required_files = [
        "src/crewai_integration/shared_memory.py",
        "src/crewai_integration/memory_tools.py",
        "src/crewai_integration/crew.py",
        "SHARED_MEMORY_GUIDE.md",
        "SHARED_MEMORY_IMPLEMENTATION.md",
        "SHARED_MEMORY_SUMMARY.md",
        "examples/shared_memory_examples.py",
        "examples/README.md"
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = os.path.join(os.path.dirname(__file__), file_path)
        exists = os.path.exists(full_path)
        status = "✅" if exists else "❌"
        print(f"{status} {file_path}")
        if not exists:
            all_exist = False
    
    return all_exist


def check_imports():
    """Check that all modules can be imported."""
    print("\n" + "="*60)
    print("✓ CHECKING IMPORTS")
    print("="*60)
    
    try:
        print("📦 Importing shared_memory...", end=" ")
        from src.crewai_integration.shared_memory import (
            SharedMemory,
            get_shared_memory,
            reset_shared_memory
        )
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("📦 Importing memory_tools...", end=" ")
        from src.crewai_integration.memory_tools import (
            MEMORY_TOOLS,
            MEMORY_MANAGEMENT_TOOLS,
            ALL_MEMORY_TOOLS
        )
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
        return False
    
    try:
        print("📦 Importing crew with memory support...", end=" ")
        from src.crewai_integration.crew import create_rag_crew
        print("✅")
    except Exception as e:
        print(f"❌ {e}")
        return False
    
    return True


def check_shared_memory_functionality():
    """Check that shared memory works correctly."""
    print("\n" + "="*60)
    print("✓ CHECKING SHARED MEMORY FUNCTIONALITY")
    print("="*60)
    
    try:
        from src.crewai_integration.shared_memory import get_shared_memory, reset_shared_memory
        
        # Get singleton instance
        print("🔗 Getting singleton instance...", end=" ")
        memory1 = get_shared_memory()
        memory2 = get_shared_memory()
        assert memory1 is memory2, "Singleton pattern failed"
        print("✅")
        
        # Test basic operations
        print("💾 Testing basic storage...", end=" ")
        memory1.store("test_key", "test_value", agent="TestAgent")
        assert memory1.exists("test_key"), "Storage failed"
        print("✅")
        
        # Test retrieval
        print("📖 Testing retrieval...", end=" ")
        value = memory1.retrieve("test_key")
        assert value == "test_value", "Retrieval failed"
        print("✅")
        
        # Test query operations
        print("📝 Testing query operations...", end=" ")
        memory1.clear()
        memory1.store_query("Test query?", top_k=5)
        query = memory1.get_query()
        assert query["query"] == "Test query?", "Query storage failed"
        assert query["top_k"] == 5, "Top-K storage failed"
        print("✅")
        
        # Test document operations
        print("📚 Testing document operations...", end=" ")
        docs = [{"text": "Doc 1", "source": "file.pdf", "page": 1}]
        memory1.store_documents(docs, agent="TestAgent")
        retrieved_docs = memory1.get_documents()
        assert len(retrieved_docs) == 1, "Document storage failed"
        print("✅")
        
        # Test answer operations
        print("✍️  Testing answer operations...", end=" ")
        memory1.store_answer("Test answer", agent="TestAgent", sources=[0])
        answer = memory1.get_answer()
        assert answer == "Test answer", "Answer storage failed"
        print("✅")
        
        # Test history tracking
        print("📋 Testing history tracking...", end=" ")
        memory1.record_agent_action("TestAgent", "Test action")
        history = memory1.get_workflow_history()
        assert len(history) > 0, "History tracking failed"
        print("✅")
        
        # Test context building
        print("🔧 Testing context building...", end=" ")
        context = memory1.build_retrieval_context()
        assert len(context) > 0, "Retrieval context failed"
        context = memory1.build_synthesis_context()
        assert len(context) > 0, "Synthesis context failed"
        print("✅")
        
        # Test statistics
        print("📊 Testing statistics...", end=" ")
        stats = memory1.get_stats()
        assert "total_keys" in stats, "Statistics failed"
        print("✅")
        
        # Clean up
        print("🔄 Cleaning up...", end=" ")
        reset_shared_memory()
        memory3 = get_shared_memory()
        assert memory1 is not memory3, "Reset failed"
        print("✅")
        
        return True
    except Exception as e:
        print(f"❌ {e}")
        import traceback
        traceback.print_exc()
        return False


def check_memory_tools():
    """Check that memory tools are properly defined."""
    print("\n" + "="*60)
    print("✓ CHECKING MEMORY TOOLS")
    print("="*60)
    
    try:
        from src.crewai_integration.memory_tools import (
            MEMORY_TOOLS,
            MEMORY_MANAGEMENT_TOOLS,
            ALL_MEMORY_TOOLS,
            store_query_in_memory,
            get_query_from_memory,
            store_documents_in_memory,
            get_documents_from_memory,
            store_answer_in_memory,
            get_answer_from_memory,
            get_memory_status,
            clear_shared_memory,
            get_workflow_history
        )
        
        print(f"✅ MEMORY_TOOLS: {len(MEMORY_TOOLS)} tools")
        for tool in MEMORY_TOOLS:
            print(f"   - {tool.name}")
        
        print(f"✅ MEMORY_MANAGEMENT_TOOLS: {len(MEMORY_MANAGEMENT_TOOLS)} tools")
        for tool in MEMORY_MANAGEMENT_TOOLS:
            print(f"   - {tool.name}")
        
        print(f"✅ ALL_MEMORY_TOOLS: {len(ALL_MEMORY_TOOLS)} tools total")
        
        return True
    except Exception as e:
        print(f"❌ {e}")
        import traceback
        traceback.print_exc()
        return False


def check_crew_integration():
    """Check that crew properly integrates shared memory."""
    print("\n" + "="*60)
    print("✓ CHECKING CREW INTEGRATION")
    print("="*60)
    
    try:
        from src.crewai_integration.crew import StackEasyRagCrew
        import inspect
        
        # Check answer_question signature
        print("🔍 Checking answer_question method...", end=" ")
        method = StackEasyRagCrew.answer_question
        sig = inspect.signature(method)
        
        # Check for use_shared_memory parameter
        assert "use_shared_memory" in sig.parameters, "use_shared_memory parameter missing"
        
        # Check default value
        param = sig.parameters["use_shared_memory"]
        assert param.default is True, "use_shared_memory should default to True"
        
        print("✅")
        print(f"   ✓ use_shared_memory parameter exists")
        print(f"   ✓ Defaults to True")
        
        return True
    except Exception as e:
        print(f"❌ {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_checks():
    """Run all validation checks."""
    print("\n" + "="*60)
    print("🧠 StackEasy Shared Memory System - Validation")
    print("="*60)
    
    results = {
        "Files": check_files_exist(),
        "Imports": check_imports(),
        "Functionality": check_shared_memory_functionality(),
        "Tools": check_memory_tools(),
        "Crew Integration": check_crew_integration()
    }
    
    # Summary
    print("\n" + "="*60)
    print("📊 VALIDATION SUMMARY")
    print("="*60)
    
    all_passed = True
    for check_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {check_name}")
        if not result:
            all_passed = False
    
    print("="*60)
    
    if all_passed:
        print("\n✅ ALL VALIDATIONS PASSED!")
        print("\n🚀 Shared Memory System is ready for use!")
        print("\nNext steps:")
        print("1. Run examples: python examples/shared_memory_examples.py")
        print("2. Test with crew: python run_app.py")
        print("3. Check documentation: SHARED_MEMORY_GUIDE.md")
        return 0
    else:
        print("\n❌ SOME VALIDATIONS FAILED!")
        print("Please fix the issues listed above.")
        return 1


if __name__ == "__main__":
    try:
        exit_code = run_all_checks()
        sys.exit(exit_code)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
