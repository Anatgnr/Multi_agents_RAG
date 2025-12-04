### Test de la fonctionnalité de retrieval avec Weaviate et un embedder dummy
import os
import sys
# Ajouter src au path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))


import pytest
from retrevial.Retrieval import Retriever
from vectorStore.weaviat_client import WeaviateClient
from weaviate.classes.config import Property, Configure

# ---------------------------
# DummyEmbedder (pas d'Ollama)
# ---------------------------
class DummyEmbedder:
    def embed_text(self, text: str):
        # Renvoie un vecteur stable pour éviter le bruit dans les tests
        return [0.1] * 384


# ---------------------------
# FIXTURE : client Weaviate
# ---------------------------
@pytest.fixture(scope="module")
def weaviate_test_client():
    client = WeaviateClient()
    # reset via le wrapper pour garantir que le schéma corresponde au wrapper
    client.reset()
    # utiliser le client interne (weaviate client) pour opérations de setup
    c = client.client

    # INSÉRER 3 chunks factices
    collection = c.collections.get("DocumentChunk")

    collection.data.insert(
        properties={
            "text": "Le RAG utilise une base vectorielle pour retrouver le bon contexte.",
            "source": "rag.pdf",
            "page": 1,
        },
        vector=[0.1] * 384,
    )

    collection.data.insert(
        properties={
            "text": "Weaviate est un moteur de recherche vectoriel rapide.",
            "source": "weaviate.pdf",
            "page": 3,
        },
        vector=[0.2] * 384,
    )

    collection.data.insert(
        properties={
            "text": "Ollama permet d'exécuter des modèles LLM localement.",
            "source": "ollama.pdf",
            "page": 2,
        },
        vector=[0.05] * 384,
    )

    return client


# ---------------------------
# FIXTURE : retriever
# ---------------------------
@pytest.fixture
def retriever(weaviate_test_client):
    embedder = DummyEmbedder()
    return Retriever(
        weaviate_client=weaviate_test_client,
        embedder=embedder,
        class_name="DocumentChunk"
    )


# ---------------------------
# TEST PRINCIPAL
# ---------------------------
def test_retrieval_basic(retriever):
    """
    Test du retriever :
    - embed la query via DummyEmbedder
    - envoie la recherche via query_similar du wrapper
    - récupère les docs formatés
    """
    results = retriever.search("C'est quoi Weaviate ?", top_k=2)

    # Vérifications basiques
    assert isinstance(results, list), "❌ Le résultat doit être une liste"
    assert len(results) == 2, "❌ On doit récupérer exactement top_k résultats"
    assert "text" in results[0], "❌ Le chunk doit contenir 'text'"
    assert "source" in results[0]
    assert "page" in results[0]

    # Affichage debug
    print("\nRésultats de retrivial :")
    for r in results:
        print(r)
