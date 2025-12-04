#!/usr/bin/env python3
"""
StackEasy Multi-Agent RAG Pipeline - Main CLI Entry Point

Orchestration via CrewAI avec agents spécialisés:
- IngestionAgent: Lecture, chunking, embedding, stockage
- RetrievalAgent: Recherche sémantique
- AnswerSynthesisAgent: Génération de réponses
- SupervisorAgent: Gestion du workflow

Usage:
    python main.py ingest --file data.pdf [--chunk-size 300] [--overlap 50]
    python main.py query --question "Quelle est la capitale ?" [--top-k 5]
    python main.py pipeline --file data.pdf --question "Question ?" [--chunk-size 300]
    python main.py reset
    python main.py stats
"""

import os
import sys
import argparse
import logging
import json
from pathlib import Path
from typing import Dict, Any

# Ajouter src au path
sys.path.insert(0, os.path.dirname(__file__))

from crewai_integration.crew import (
    StackEasyRagCrew,
    get_hierarchical_crew,
    get_sequential_crew
)

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# =====================================================================
# MAIN CLI
# =====================================================================

def ingest_command(args) -> Dict[str, Any]:
    """Handle document ingestion workflow."""
    logger.info(f"📄 Ingestion: {args.file}")
    
    if not os.path.exists(args.file):
        logger.error(f"❌ File not found: {args.file}")
        return {"success": False, "error": "File not found"}
    
    # Create crew
    crew = get_hierarchical_crew(verbose=args.verbose)
    
    # Execute ingestion
    result = crew.ingest_document(
        file_path=args.file,
        chunk_size=args.chunk_size,
        overlap=args.overlap,
        reset=args.reset
    )
    
    if args.verbose:
        print("\n" + "="*70)
        print("INGESTION RESULT")
        print("="*70)
        print(json.dumps(result, indent=2, default=str))
        print("="*70 + "\n")
    else:
        status = "✅ Success" if result["success"] else "❌ Failed"
        print(f"{status} - {args.file}")
    
    return result


def query_command(args) -> Dict[str, Any]:
    """Handle query workflow."""
    logger.info(f"❓ Query: {args.question}")
    
    # Create crew
    crew = get_hierarchical_crew(verbose=args.verbose)
    
    # Execute query
    result = crew.answer_question(
        query=args.question,
        top_k=args.top_k
    )
    
    if args.verbose:
        print("\n" + "="*70)
        print("QUERY RESULT")
        print("="*70)
        print(json.dumps(result, indent=2, default=str))
        print("="*70 + "\n")
    else:
        status = "✅ Success" if result["success"] else "❌ Failed"
        if result["success"]:
            print(f"{status} - Answer generated")
        else:
            print(f"{status} - {result.get('error', 'Unknown error')}")
    
    return result


def pipeline_command(args) -> Dict[str, Any]:
    """Handle complete ingest + query pipeline."""
    logger.info(f"🚀 Full Pipeline: {args.file} + {args.question}")
    
    if not os.path.exists(args.file):
        logger.error(f"❌ File not found: {args.file}")
        return {"success": False, "error": "File not found"}
    
    # Create crew
    crew = get_hierarchical_crew(verbose=args.verbose)
    
    # Execute full pipeline
    result = crew.full_pipeline(
        file_path=args.file,
        query=args.question,
        chunk_size=args.chunk_size,
        overlap=args.overlap,
        top_k=args.top_k,
        reset=args.reset
    )
    
    if args.verbose:
        print("\n" + "="*70)
        print("FULL PIPELINE RESULT")
        print("="*70)
        print(json.dumps(result, indent=2, default=str))
        print("="*70 + "\n")
    else:
        ingest_ok = result.get("ingestion", {}).get("success", False)
        query_ok = result.get("query", {}).get("success", False)
        status = "✅ Success" if (ingest_ok and query_ok) else "❌ Failed"
        print(f"{status} - Pipeline completed")
    
    return result


def reset_command(args) -> Dict[str, Any]:
    """Handle reset workflow."""
    logger.info("🔄 Resetting Weaviate...")
    
    from vectorStore.weaviat_client import WeaviateClient
    
    try:
        client = WeaviateClient()
        client.reset()
        result = {"success": True, "message": "Weaviate reset successfully"}
        print("✅ Weaviate reset successfully")
        return result
    except Exception as e:
        logger.error(f"❌ Reset failed: {e}")
        return {"success": False, "error": str(e)}


def stats_command(args) -> Dict[str, Any]:
    """Handle stats request."""
    logger.info("📊 Fetching Weaviate statistics...")
    
    from vectorStore.weaviat_client import WeaviateClient
    
    try:
        client = WeaviateClient()
        count = client.count_chunks()
        result = {
            "success": True,
            "total_chunks": count,
            "message": f"Total chunks in Weaviate: {count}"
        }
        
        print("\n" + "="*70)
        print("WEAVIATE STATISTICS")
        print("="*70)
        print(f"Total chunks stored: {count}")
        print("="*70 + "\n")
        
        return result
    except Exception as e:
        logger.error(f"❌ Stats fetch failed: {e}")
        return {"success": False, "error": str(e)}


def info_command(args) -> Dict[str, Any]:
    """Display crew information."""
    crew = get_hierarchical_crew(verbose=False)
    
    print("\n" + "="*70)
    print("STACKEASY RAG CREW INFO")
    print("="*70)
    
    print("\n🤖 AGENTS:")
    agent_info = crew.get_agent_info()
    for agent_name, info in agent_info.items():
        print(f"  • {agent_name.capitalize()}: {info}")
    
    print("\n⚙️  CREW CONFIGURATION:")
    crew_info = crew.get_crew_info()
    for key, value in crew_info.items():
        print(f"  • {key.capitalize()}: {value}")
    
    print("="*70 + "\n")
    
    return {"success": True}


# =====================================================================
# ARGUMENT PARSING
# =====================================================================

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="StackEasy Multi-Agent RAG Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Ingest a document
  python main.py ingest --file documents/paper.pdf --chunk-size 300

  # Query the system
  python main.py query --question "What is the main topic?" --top-k 5

  # Full pipeline: ingest then query
  python main.py pipeline --file data.pdf --question "What is discussed?"

  # Reset the vector database
  python main.py reset

  # Get statistics
  python main.py stats

  # Get crew information
  python main.py info
        """
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # ===== INGEST COMMAND =====
    ingest_parser = subparsers.add_parser("ingest", help="Ingest a document")
    ingest_parser.add_argument(
        "-f", "--file",
        required=True,
        help="Path to document (PDF, DOCX, TXT, MD)"
    )
    ingest_parser.add_argument(
        "--chunk-size",
        type=int,
        default=300,
        help="Chunk size in words (default: 300)"
    )
    ingest_parser.add_argument(
        "--overlap",
        type=int,
        default=50,
        help="Overlap between chunks in words (default: 50)"
    )
    ingest_parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset Weaviate before ingestion"
    )
    ingest_parser.set_defaults(func=ingest_command)
    
    # ===== QUERY COMMAND =====
    query_parser = subparsers.add_parser("query", help="Query the RAG system")
    query_parser.add_argument(
        "-q", "--question",
        required=True,
        help="Question to answer"
    )
    query_parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of documents to retrieve (default: 5)"
    )
    query_parser.set_defaults(func=query_command)
    
    # ===== PIPELINE COMMAND =====
    pipeline_parser = subparsers.add_parser(
        "pipeline",
        help="Full pipeline: ingest then query"
    )
    pipeline_parser.add_argument(
        "-f", "--file",
        required=True,
        help="Path to document to ingest"
    )
    pipeline_parser.add_argument(
        "-q", "--question",
        required=True,
        help="Question to answer"
    )
    pipeline_parser.add_argument(
        "--chunk-size",
        type=int,
        default=300,
        help="Chunk size in words (default: 300)"
    )
    pipeline_parser.add_argument(
        "--overlap",
        type=int,
        default=50,
        help="Overlap between chunks (default: 50)"
    )
    pipeline_parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Documents to retrieve (default: 5)"
    )
    pipeline_parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset Weaviate before ingestion"
    )
    pipeline_parser.set_defaults(func=pipeline_command)
    
    # ===== RESET COMMAND =====
    reset_parser = subparsers.add_parser("reset", help="Reset Weaviate")
    reset_parser.set_defaults(func=reset_command)
    
    # ===== STATS COMMAND =====
    stats_parser = subparsers.add_parser("stats", help="Show Weaviate statistics")
    stats_parser.set_defaults(func=stats_command)
    
    # ===== INFO COMMAND =====
    info_parser = subparsers.add_parser("info", help="Show crew information")
    info_parser.set_defaults(func=info_command)
    
    # Parse arguments
    args = parser.parse_args()
    
    # Execute command
    if args.command:
        try:
            args.func(args)
        except Exception as e:
            logger.error(f"❌ Error: {e}", exc_info=True)
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

