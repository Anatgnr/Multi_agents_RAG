import sys
import os
import pytest
from unittest.mock import patch, MagicMock, call
from pathlib import Path

# Ajouter src au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from main import RAGPipeline, cmd_ingest, cmd_query, cmd_reset, cmd_stats


class TestRAGPipeline:
    """Tests pour la classe RAGPipeline."""
    
    @pytest.fixture
    def pipeline(self):
        """Fixture : initialiser un pipeline."""
        with patch("main.ReaderAgent"), \
             patch("main.ChunkerAgent"), \
             patch("main.WeaviateClient"), \
             patch("main.EmbeddingAgent"), \
             patch("main.Retriever"), \
             patch("main.Answerer"):
            return RAGPipeline()
    
    def test_pipeline_init(self):
        """Teste l'initialisation du pipeline."""
        with patch("main.ReaderAgent") as mock_reader, \
             patch("main.ChunkerAgent") as mock_chunker, \
             patch("main.WeaviateClient") as mock_weaviate, \
             patch("main.EmbeddingAgent") as mock_embedder, \
             patch("main.Retriever") as mock_retriever, \
             patch("main.Answerer") as mock_answerer:
            
            pipeline = RAGPipeline()
            
            # Vérifier que tous les composants sont initialisés
            mock_reader.assert_called_once()
            mock_chunker.assert_called_once()
            mock_weaviate.assert_called_once()
            mock_embedder.assert_called_once()
            mock_retriever.assert_called_once()
            mock_answerer.assert_called_once()
    
    def test_ingest_file_not_found(self, pipeline):
        """Teste l'erreur si le fichier n'existe pas."""
        with pytest.raises(FileNotFoundError):
            pipeline.ingest_file("/nonexistent/file.pdf")
    
    @patch("main.store_chunks")
    @patch("main.compute_embeddings")
    def test_ingest_file_success(self, mock_compute, mock_store, pipeline):
        """Teste l'ingestion réussie d'un fichier."""
        # Setup
        mock_file = Path(__file__).parent / "data" / "text_for_chunking.txt"
        if not mock_file.exists():
            pytest.skip("Fichier de test non disponible")
        
        mock_pages = [{"text": "Test content", "source": str(mock_file), "page": 1}]
        mock_chunks = [
            {"chunk_id": "1", "text": "Test", "source": str(mock_file), "page": 1}
        ]
        mock_embeddings = [[0.1] * 384]  # Dummy embeddings
        
        pipeline.reader.load.return_value = mock_pages
        pipeline.chunker.split_into_chunks.return_value = mock_chunks
        mock_compute.return_value = mock_embeddings
        mock_store.return_value = 1
        
        # Execute
        num_stored = pipeline.ingest_file(str(mock_file))
        
        # Verify
        assert num_stored == 1
        pipeline.reader.load.assert_called_once()
        pipeline.chunker.split_into_chunks.assert_called_once()
        mock_compute.assert_called_once()
        mock_store.assert_called_once()
    
    def test_answer_question_no_results(self, pipeline):
        """Teste la réponse si aucun document n'est trouvé."""
        pipeline.retriever.search.return_value = []
        
        result = pipeline.answer_question("Test question")
        
        assert "answer" in result
        assert result["num_chunks"] == 0
        assert result["sources"] == []
    
    def test_answer_question_success(self, pipeline):
        """Teste la synthèse réussie d'une réponse."""
        mock_docs = [
            {"source": "doc1.pdf", "page": 1, "text": "Content 1"},
            {"source": "doc2.pdf", "page": 2, "text": "Content 2"},
        ]
        mock_answer = "Ceci est la réponse."
        
        pipeline.retriever.search.return_value = mock_docs
        pipeline.answerer.generate_answer.return_value = mock_answer
        
        result = pipeline.answer_question("Test question", top_k=5)
        
        assert result["answer"] == mock_answer
        assert len(result["sources"]) == 2
        assert result["num_chunks"] == 2
        
        pipeline.retriever.search.assert_called_once_with("Test question", top_k=5)
        pipeline.answerer.generate_answer.assert_called_once()
    
    def test_reset_weaviate(self, pipeline):
        """Teste la réinitialisation de Weaviate."""
        pipeline.reset_weaviate()
        
        pipeline.weaviate_client.reset.assert_called_once()
    
    def test_get_stats(self, pipeline):
        """Teste les statistiques."""
        pipeline.weaviate_client.count_chunks.return_value = 42
        pipeline.weaviate_client.url = "http://localhost:8080"
        
        stats = pipeline.get_stats()
        
        assert stats["total_chunks"] == 42
        assert stats["weaviate_url"] == "http://localhost:8080"


class TestCLICommands:
    """Tests pour les commandes CLI."""
    
    @pytest.fixture
    def mock_pipeline(self):
        """Fixture : mock pipeline."""
        return MagicMock()
    
    def test_cmd_ingest_success(self, mock_pipeline, capsys):
        """Teste la commande ingest avec succès."""
        mock_pipeline.ingest_file.return_value = 10
        args = MagicMock(file="test.pdf", chunk_size=None, overlap=None)
        
        cmd_ingest(args, mock_pipeline)
        
        captured = capsys.readouterr()
        assert "✅ Ingestion réussie: 10 chunks" in captured.out
        mock_pipeline.ingest_file.assert_called_once_with(
            file_path="test.pdf",
            chunk_size=None,
            overlap=None
        )
    
    def test_cmd_ingest_error(self, mock_pipeline):
        """Teste la commande ingest avec erreur."""
        mock_pipeline.ingest_file.side_effect = FileNotFoundError("File not found")
        args = MagicMock(file="nonexistent.pdf", chunk_size=None, overlap=None)
        
        with pytest.raises(SystemExit) as exc_info:
            cmd_ingest(args, mock_pipeline)
        
        assert exc_info.value.code == 1
    
    def test_cmd_query_success(self, mock_pipeline, capsys):
        """Teste la commande query avec succès."""
        mock_pipeline.answer_question.return_value = {
            "answer": "Réponse test",
            "sources": ["doc1.pdf", "doc2.pdf"],
            "num_chunks": 2,
            "retrieved_docs": []
        }
        args = MagicMock(question="Test?", top_k=5, verbose=False)
        
        cmd_query(args, mock_pipeline)
        
        captured = capsys.readouterr()
        assert "Réponse test" in captured.out
        assert "Sources (2)" in captured.out
        assert "Chunks utilisés: 2" in captured.out
    
    def test_cmd_query_verbose(self, mock_pipeline, capsys):
        """Teste la commande query en mode verbose."""
        mock_pipeline.answer_question.return_value = {
            "answer": "Réponse",
            "sources": [],
            "num_chunks": 1,
            "retrieved_docs": [
                {"source": "doc.pdf", "page": 1, "text": "Content", "score": 0.95}
            ]
        }
        args = MagicMock(question="Test?", top_k=5, verbose=True)
        
        cmd_query(args, mock_pipeline)
        
        captured = capsys.readouterr()
        assert "[DEBUG] Documents récupérés:" in captured.out
        assert "Score: 0.950" in captured.out
    
    def test_cmd_reset_success(self, mock_pipeline, capsys):
        """Teste la commande reset."""
        args = MagicMock()
        
        cmd_reset(args, mock_pipeline)
        
        captured = capsys.readouterr()
        assert "✅ Weaviate réinitialisé" in captured.out
        mock_pipeline.reset_weaviate.assert_called_once()
    
    def test_cmd_stats_success(self, mock_pipeline, capsys):
        """Teste la commande stats."""
        mock_pipeline.get_stats.return_value = {
            "total_chunks": 100,
            "weaviate_url": "http://localhost:8080"
        }
        args = MagicMock()
        
        cmd_stats(args, mock_pipeline)
        
        captured = capsys.readouterr()
        assert "Total chunks: 100" in captured.out
        assert "Weaviate URL: http://localhost:8080" in captured.out
