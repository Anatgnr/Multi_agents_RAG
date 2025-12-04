#!/usr/bin/env python3
"""
StackEasy RAG Pipeline - Main CLI Entry Point

Orchestration complète : Reader → Chunker → Ingestor → Retriever → Answerer

Usage:
    python main.py ingest --file data.pdf [--chunk-size 300] [--overlap 50]
    python main.py query --question "Quelle est la capitale ?" [--top-k 5]
    python main.py reset  # Réinitialiser Weaviate
"""

import os
import sys
import argparse
import logging
from typing import List, Dict
from pathlib import Path

# Imports internes
from ingestion.Reader_agent import ReaderAgent
from ingestion.Chunker_agent import ChunkerAgent
from vectorStore.weaviat_client import WeaviateClient
from vectorStore.ingestor import compute_embeddings, store_chunks
from embeddings.Embedding_agent import EmbeddingAgent
from retrevial.Retrieval import Retriever
from reasoning.answerer import Answerer

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class RAGPipeline:
    """Orchestrateur central du pipeline RAG."""
    
    def __init__(self):
        """Initialise tous les composants du pipeline."""
        logger.info("🚀 Initialisation du pipeline RAG...")
        
        self.reader = ReaderAgent()
        self.chunker = ChunkerAgent(
            chunk_size=int(os.getenv("CHUNK_SIZE", "300")),
            overlap=int(os.getenv("CHUNK_OVERLAP", "50"))
        )
        self.weaviate_client = WeaviateClient()
        self.embedder = EmbeddingAgent()
        self.retriever = Retriever(
            weaviate_client=self.weaviate_client,
            embedder=self.embedder
        )
        self.answerer = Answerer()
        
        logger.info("✅ Pipeline RAG initialisé")

    # =====================================================================
    # ÉTAPE 1 : INGESTION (Reader → Chunker → Ingestor)
    # =====================================================================
    
    def ingest_file(self, file_path: str, chunk_size: int = None, overlap: int = None) -> int:
        """
        Ingère un fichier complet dans Weaviate.
        
        Args:
            file_path: Chemin du fichier (PDF, DOCX, TXT, MD)
            chunk_size: Taille des chunks (optionnel)
            overlap: Chevauchement entre chunks (optionnel)
        
        Returns:
            Nombre de chunks stockés
        """
        if chunk_size:
            self.chunker.chunk_size = chunk_size
        if overlap:
            self.chunker.overlap = overlap
        
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Fichier non trouvé: {file_path}")
        
        logger.info(f"📖 Lecture du fichier: {file_path}")
        pages = self.reader.load(str(file_path))
        logger.info(f"   → {len(pages)} page(s) extraite(s)")
        
        # Chunking
        logger.info("✂️  Chunking...")
        all_chunks = []
        for page_data in pages:
            chunks = self.chunker.split_into_chunks(
                text=page_data["text"],
                source=page_data["source"],
                page=page_data["page"]
            )
            all_chunks.extend(chunks)
        logger.info(f"   → {len(all_chunks)} chunk(s) créé(s)")
        
        # Embedding
        logger.info("🧠 Calcul des embeddings...")
        embeddings = compute_embeddings(all_chunks, embedder=self.embedder)
        logger.info(f"   → {len(embeddings)} embedding(s) généré(s)")
        
        # Storage
        logger.info("💾 Stockage dans Weaviate...")
        num_stored = store_chunks(all_chunks, embeddings, self.weaviate_client, reset=False)
        logger.info(f"   → {num_stored} chunk(s) stocké(s) ✅")
        
        return num_stored

    # =====================================================================
    # ÉTAPE 2 : RETRIEVAL + SYNTHESIS (Query → Retriever → Answerer)
    # =====================================================================
    
    def answer_question(self, question: str, top_k: int = 5) -> Dict:
        """
        Répond à une question en utilisant le RAG pipeline.
        
        Args:
            question: La question utilisateur
            top_k: Nombre de chunks à récupérer
        
        Returns:
            Dict avec 'answer', 'sources', 'confidence'
        """
        logger.info(f"\n❓ Question: {question}")
        
        # Retrieval
        logger.info(f"🔍 Recherche dans Weaviate (top-{top_k})...")
        retrieved_docs = self.retriever.search(question, top_k=top_k)
        
        if not retrieved_docs:
            logger.warning("   ⚠️  Aucun document pertinent trouvé")
            return {
                "answer": "Je n'ai trouvé aucun document pertinent pour répondre à cette question.",
                "sources": [],
                "num_chunks": 0
            }
        
        logger.info(f"   → {len(retrieved_docs)} document(s) trouvé(s)")
        
        # Synthesis
        logger.info("🎯 Synthèse de la réponse avec LLM...")
        answer = self.answerer.generate_answer(question, retrieved_docs)
        logger.info("   → Réponse générée ✅")
        
        # Extraction des sources
        sources = list(set(doc.get("source") for doc in retrieved_docs))
        
        return {
            "answer": answer,
            "sources": sources,
            "num_chunks": len(retrieved_docs),
            "retrieved_docs": retrieved_docs  # Pour debug
        }

    # =====================================================================
    # MAINTENANCE
    # =====================================================================
    
    def reset_weaviate(self) -> None:
        """Réinitialise complètement Weaviate."""
        logger.info("🔄 Réinitialisation de Weaviate...")
        self.weaviate_client.reset()
        logger.info("✅ Weaviate réinitialisé")

    def get_stats(self) -> Dict:
        """Retourne les stats du vectorstore."""
        count = self.weaviate_client.count_chunks()
        return {
            "total_chunks": count,
            "weaviate_url": self.weaviate_client.url,
        }


# =====================================================================
# CLI COMMANDS
# =====================================================================

def cmd_ingest(args, pipeline: RAGPipeline) -> None:
    """Commande: ingest"""
    try:
        num_chunks = pipeline.ingest_file(
            file_path=args.file,
            chunk_size=args.chunk_size,
            overlap=args.overlap
        )
        print(f"\n✅ Ingestion réussie: {num_chunks} chunks stockés")
    except Exception as e:
        logger.error(f"❌ Erreur ingestion: {e}")
        sys.exit(1)


def cmd_query(args, pipeline: RAGPipeline) -> None:
    """Commande: query"""
    try:
        result = pipeline.answer_question(
            question=args.question,
            top_k=args.top_k
        )
        
        print("\n" + "="*80)
        print(f"RÉPONSE:\n{result['answer']}")
        print("="*80)
        
        if result['sources']:
            print(f"\nSources ({len(result['sources'])}):")
            for source in result['sources']:
                print(f"  - {source}")
        
        print(f"\nChunks utilisés: {result['num_chunks']}")
        
        # Debug: afficher les documents récupérés
        if args.verbose and result.get('retrieved_docs'):
            print("\n[DEBUG] Documents récupérés:")
            for i, doc in enumerate(result['retrieved_docs'], 1):
                score = doc.get('score')
                score_str = f"{score:.3f}" if score is not None else "N/A"
                print(f"\n  [{i}] Score: {score_str}")
                print(f"      Source: {doc.get('source')} (page {doc.get('page')})")
                print(f"      Texte: {doc.get('text')[:100]}...")
        
    except Exception as e:
        logger.error(f"❌ Erreur query: {e}")
        sys.exit(1)


def cmd_reset(args, pipeline: RAGPipeline) -> None:
    """Commande: reset"""
    try:
        pipeline.reset_weaviate()
        print("✅ Weaviate réinitialisé")
    except Exception as e:
        logger.error(f"❌ Erreur reset: {e}")
        sys.exit(1)


def cmd_stats(args, pipeline: RAGPipeline) -> None:
    """Commande: stats"""
    try:
        stats = pipeline.get_stats()
        print("\n📊 Statistiques:")
        print(f"  Total chunks: {stats['total_chunks']}")
        print(f"  Weaviate URL: {stats['weaviate_url']}")
    except Exception as e:
        logger.error(f"❌ Erreur stats: {e}")
        sys.exit(1)


def main():
    """Entrée principale CLI."""
    parser = argparse.ArgumentParser(
        description="StackEasy RAG Pipeline - Orchestration complète",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
  # Ingérer un PDF
  python main.py ingest --file data/rapport.pdf

  # Poser une question
  python main.py query --question "Quel est le total des ventes ?" --top-k 5

  # Réinitialiser Weaviate
  python main.py reset

  # Voir les stats
  python main.py stats
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commandes disponibles")
    
    # ===================== INGEST =====================
    ingest_parser = subparsers.add_parser("ingest", help="Ingérer un fichier")
    ingest_parser.add_argument("--file", required=True, help="Chemin du fichier (PDF, DOCX, TXT, MD)")
    ingest_parser.add_argument("--chunk-size", type=int, default=None, help="Taille des chunks (défaut: 300)")
    ingest_parser.add_argument("--overlap", type=int, default=None, help="Chevauchement (défaut: 50)")
    ingest_parser.set_defaults(func=cmd_ingest)
    
    # ===================== QUERY =====================
    query_parser = subparsers.add_parser("query", help="Poser une question")
    query_parser.add_argument("--question", required=True, help="La question à poser")
    query_parser.add_argument("--top-k", type=int, default=5, help="Nombre de chunks à récupérer (défaut: 5)")
    query_parser.add_argument("--verbose", "-v", action="store_true", help="Mode verbose (affiche debug)")
    query_parser.set_defaults(func=cmd_query)
    
    # ===================== RESET =====================
    reset_parser = subparsers.add_parser("reset", help="Réinitialiser Weaviate")
    reset_parser.set_defaults(func=cmd_reset)
    
    # ===================== STATS =====================
    stats_parser = subparsers.add_parser("stats", help="Afficher les stats")
    stats_parser.set_defaults(func=cmd_stats)
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Initialiser le pipeline une seule fois
    pipeline = RAGPipeline()
    
    # Exécuter la commande
    args.func(args, pipeline)


if __name__ == "__main__":
    main()

