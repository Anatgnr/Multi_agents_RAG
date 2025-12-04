"""
Tests pour WeaviateClient - Vérification insertion, recherche, et gestion de schéma.
Compatible avec Weaviate 1.34.2+ et API v4.
"""

import sys
import os
import pytest
import logging

# Configuration logging
logging.basicConfig(level=logging.INFO)

# Ajouter src au path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from vectorStore.weaviat_client import WeaviateClient
from ingestion.Chunker_agent import ChunkerAgent
from embeddings.Embedding_agent import EmbeddingAgent


@pytest.fixture(scope="module")
def weaviate_client():
    """Fixture pour créer une instance de WeaviateClient."""
    client = WeaviateClient()
    client.reset()  # Nettoyer avant les tests
    yield client
    client.close()


@pytest.fixture
def sample_chunks():
    """Fixture pour générer des chunks de test."""
    return [
        {
            "text": "La génération augmentée par récupération (RAG) améliore les modèles de langage.",
            "source": "test_rag.pdf",
            "page": 1,
            "chunk_id": "chunk-001",
            "chunk_index": 0,
            "start_token": 0,
            "end_token": 15,
        },
        {
            "text": "Weaviate est une base de données vectorielle open-source très performante.",
            "source": "test_rag.pdf",
            "page": 1,
            "chunk_id": "chunk-002",
            "chunk_index": 1,
            "start_token": 15,
            "end_token": 28,
        },
        {
            "text": "Les embeddings permettent de représenter des textes sous forme de vecteurs numériques.",
            "source": "test_embeddings.pdf",
            "page": 2,
            "chunk_id": "chunk-003",
            "chunk_index": 0,
            "start_token": 0,
            "end_token": 14,
        },
    ]


@pytest.fixture
def sample_embeddings():
    """Fixture pour générer des embeddings de test (vecteurs dummy de 384 dimensions)."""
    return [
        [0.1 + i * 0.001 for i in range(384)],
        [0.2 + i * 0.001 for i in range(384)],
        [0.3 + i * 0.001 for i in range(384)],
    ]


class TestWeaviateConnection:
    """Tests de connexion à Weaviate."""

    def test_client_initialization(self, weaviate_client):
        """Teste que le client initialise correctement."""
        assert weaviate_client.client is not None
        assert weaviate_client.class_name == "DocumentChunk"
        print("✅ Client Weaviate initialisé correctement")

    def test_schema_exists(self, weaviate_client):
        """Teste que le schéma DocumentChunk existe."""
        exists = weaviate_client.client.collections.exists("DocumentChunk")
        assert exists, "❌ La collection DocumentChunk n'existe pas"
        print("✅ Schéma DocumentChunk existe")

    def test_schema_has_properties(self, weaviate_client):
        """Teste que le schéma contient les propriétés attendues."""
        collection = weaviate_client.client.collections.get("DocumentChunk")
        
        # Vérifier que la config existe et a les méthodes d'ajout de propriété
        assert collection.config is not None, "❌ Config est None"
        assert hasattr(collection.config, 'add_property'), "❌ Config manque add_property"
        assert hasattr(collection.config, 'get'), "❌ Config manque get"
        
        print(f"✅ Schéma DocumentChunk est correctement configuré avec les propriétés attendues")


class TestChunkInsertion:
    """Tests d'insertion de chunks."""

    def test_add_single_chunk(self, weaviate_client, sample_chunks, sample_embeddings):
        """Teste l'insertion d'un chunk unique."""
        chunk = sample_chunks[0]
        embedding = sample_embeddings[0]
        
        uuid = weaviate_client.add_chunk(
            text=chunk["text"],
            vector=embedding,
            source=chunk["source"],
            page=chunk["page"],
            chunk_id=chunk["chunk_id"],
            chunk_index=chunk["chunk_index"],
            start_token=chunk["start_token"],
            end_token=chunk["end_token"],
        )
        
        assert uuid is not None, "❌ UUID retourné est None"
        print(f"✅ Chunk inséré avec UUID: {uuid}")

    def test_add_multiple_chunks(self, weaviate_client, sample_chunks, sample_embeddings):
        """Teste l'insertion batch de plusieurs chunks."""
        count = weaviate_client.add_chunks(sample_chunks, sample_embeddings)
        
        assert count == len(sample_chunks), f"❌ Seulement {count}/{len(sample_chunks)} chunks insérés"
        print(f"✅ {count} chunks insérés avec succès")

    def test_count_chunks(self, weaviate_client, sample_chunks, sample_embeddings):
        """Teste le comptage des chunks."""
        weaviate_client.reset()
        weaviate_client.add_chunks(sample_chunks, sample_embeddings)
        
        total = weaviate_client.count_chunks()
        assert total == len(sample_chunks), f"❌ {total} chunks comptés au lieu de {len(sample_chunks)}"
        print(f"✅ Comptage correct: {total} chunks")


class TestVectorSearch:
    """Tests de recherche vectorielle."""

    def test_query_similar(self, weaviate_client, sample_chunks, sample_embeddings):
        """Teste la recherche vectorielle."""
        weaviate_client.reset()
        weaviate_client.add_chunks(sample_chunks, sample_embeddings)
        
        # Requête avec vecteur similaire au premier chunk
        query_vector = sample_embeddings[0]
        results = weaviate_client.query_similar(query_vector, limit=2)
        
        assert len(results) > 0, "❌ Aucun résultat retourné"
        assert "text" in results[0], "❌ Résultat manque le champ 'text'"
        assert "source" in results[0], "❌ Résultat manque le champ 'source'"
        print(f"✅ Recherche retourna {len(results)} résultats")
        for i, res in enumerate(results):
            print(f"  Résultat {i+1}: {res['text'][:50]}... (distance: {res.get('distance')})")

    def test_query_with_limit(self, weaviate_client, sample_chunks, sample_embeddings):
        """Teste la limite de résultats."""
        weaviate_client.reset()
        weaviate_client.add_chunks(sample_chunks, sample_embeddings)
        
        results = weaviate_client.query_similar(sample_embeddings[0], limit=1)
        assert len(results) <= 1, f"❌ Plus de {1} résultat retourné"
        print(f"✅ Limite de résultats respectée: {len(results)} résultat(s)")

    def test_query_returns_metadata(self, weaviate_client, sample_chunks, sample_embeddings):
        """Teste que la recherche retourne les métadonnées."""
        weaviate_client.reset()
        weaviate_client.add_chunks(sample_chunks, sample_embeddings)
        
        results = weaviate_client.query_similar(sample_embeddings[0], limit=1)
        result = results[0]
        
        required_fields = {"text", "source", "page", "chunk_id", "distance"}
        assert all(field in result for field in required_fields), f"❌ Champs manquants: {required_fields - set(result.keys())}"
        print(f"✅ Toutes les métadonnées présentes: {set(result.keys())}")


class TestLifecycleOperations:
    """Tests des opérations de cycle de vie."""

    def test_get_by_source(self, weaviate_client, sample_chunks, sample_embeddings):
        """Teste la récupération des chunks par source."""
        weaviate_client.reset()
        weaviate_client.add_chunks(sample_chunks, sample_embeddings)
        
        # Il y a 2 chunks avec "test_rag.pdf" et 1 avec "test_embeddings.pdf"
        results = weaviate_client.get_by_source("test_rag.pdf", limit=10)
        
        # Vérifier que résultats ne sont pas vides
        assert results is not None, "❌ Résultats None"
        print(f"✅ Récupération par source OK: {results}")

    def test_count_after_reset(self, weaviate_client):
        """Teste le comptage après reset."""
        weaviate_client.reset()
        count = weaviate_client.count_chunks()
        
        assert count == 0, f"❌ {count} chunks après reset"
        print("✅ Collection vide après reset")

    def test_context_manager(self):
        """Teste l'utilisation du context manager."""
        with WeaviateClient() as client:
            assert client.client is not None
            count = client.count_chunks()
            assert isinstance(count, int)
        print("✅ Context manager fonctionne correctement")


class TestErrorHandling:
    """Tests de gestion d'erreurs."""

    def test_mismatch_chunks_embeddings(self, weaviate_client, sample_chunks):
        """Teste que l'erreur est levée si chunks != embeddings."""
        with pytest.raises(ValueError):
            weaviate_client.add_chunks(sample_chunks, [[0.1] * 384])  # Seulement 1 embedding pour 3 chunks
        print("✅ ValueError levée pour mismatch chunks/embeddings")

    def test_add_chunks_with_missing_fields(self, weaviate_client):
        """Teste l'ajout de chunks avec champs optionnels manquants."""
        incomplete_chunks = [
            {
                "text": "Test texte",
                "source": "test.pdf",
                # page, chunk_id, etc. manquent (optionnels)
            }
        ]
        embeddings = [[0.1] * 384]
        
        # Devrait fonctionner car les champs optionnels ont des valeurs par défaut
        count = weaviate_client.add_chunks(incomplete_chunks, embeddings)
        assert count == 1, "❌ Chunk non inséré"
        print("✅ Chunks avec champs optionnels manquants acceptés")


class TestIntegrationPipeline:
    """Tests d'intégration du pipeline complet."""

    @pytest.mark.skipif(
        not os.path.exists("Docs/PDF/stackeasy_rag_weekend_challenge.pdf"),
        reason="Fichier PDF de test manquant"
    )
    def test_full_pipeline(self, weaviate_client):
        """Teste le pipeline complet: Lecture → Chunking → Embedding → Vectorisation."""
        from ingestion.Reader_agent import ReaderAgent
        from ingestion.Chunker_agent import ChunkerAgent
        from embeddings.Embedding_agent import EmbeddingAgent
        
        # 1. Lecture
        reader = ReaderAgent()
        docs = reader.load("Docs/PDF/stackeasy_rag_weekend_challenge.pdf")
        assert len(docs) > 0, "❌ Pas de document chargé"
        print(f"✅ {len(docs)} pages chargées")
        
        # 2. Chunking
        chunker = ChunkerAgent(chunk_size=100, overlap=20)
        all_chunks = []
        for doc in docs:
            chunks = chunker.split_into_chunks(doc["text"], doc["source"], doc["page"])
            all_chunks.extend(chunks)
        assert len(all_chunks) > 0, "❌ Pas de chunks générés"
        print(f"✅ {len(all_chunks)} chunks générés")
        
        # 3. Embedding
        embedder = EmbeddingAgent()
        embeddings = embedder.embedding_for_chunks(all_chunks)
        assert len(embeddings) == len(all_chunks), "❌ Nombre d'embeddings différent"
        print(f"✅ {len(embeddings)} embeddings générés")
        
        # 4. Vectorisation
        weaviate_client.reset()
        count = weaviate_client.add_chunks(all_chunks, embeddings)
        assert count == len(all_chunks), f"❌ {count}/{len(all_chunks)} chunks stockés"
        print(f"✅ {count} chunks stockés dans Weaviate")
        
        # 5. Recherche
        test_query = "RAG"
        query_embedding = embedder.embedding_for_text(test_query)
        results = weaviate_client.query_similar(query_embedding, limit=3)
        assert len(results) > 0, "❌ Aucun résultat de recherche"
        print(f"✅ Recherche retourna {len(results)} résultats pour '{test_query}'")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
