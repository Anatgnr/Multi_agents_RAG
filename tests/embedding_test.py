### Embeddings tests
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
import pytest
import requests
from embeddings.Embedding_agent import EmbeddingAgent

from unittest.mock import patch

# Configuration pour les tests
os.environ["OLLAMA_URL"] = "http://localhost:11434"
os.environ["OLLAMA_EMBED_MODEL"] = "nomic-embed-text"

@pytest.fixture(scope="module")
def agent():
    """Fixture pour créer une instance de EmbeddingAgent."""
    return EmbeddingAgent()

def test_embedding_for_text(agent):
    """Teste la génération d'embedding pour un texte simple."""
    text = "La génération augmentée par récupération (RAG) améliore les modèles de langage."
    embedding = agent.embedding_for_text(text)

    # Vérifie que l'embedding est une liste non vide de floats
    assert isinstance(embedding, list), "L'embedding doit être une liste."
    assert len(embedding) > 0, "L'embedding ne doit pas être vide."
    assert all(isinstance(x, float) for x in embedding), "L'embedding doit contenir des floats."
    print(f"✅ Embedding généré avec succès pour le texte. Dimensions: {len(embedding)}")

def test_embedding_for_chunks(agent):
    """Teste la génération d'embeddings pour une liste de chunks."""
    chunks = [
        {"text": "La génération augmentée par récupération (RAG) améliore les modèles de langage."},
        {"text": "Weaviate est une base de données vectorielle open-source."},
        {"text": "Les embeddings permettent de représenter des textes sous forme de vecteurs."}
    ]
    embeddings = agent.embedding_for_chunks(chunks)

    # Vérifie que chaque chunk a un embedding valide
    assert len(embeddings) == len(chunks), "Le nombre d'embeddings doit correspondre au nombre de chunks."
    for i, embedding in enumerate(embeddings):
        assert isinstance(embedding, list), f"L'embedding du chunk {i} doit être une liste."
        assert len(embedding) > 0, f"L'embedding du chunk {i} ne doit pas être vide."
        assert all(isinstance(x, float) for x in embedding), f"L'embedding du chunk {i} doit contenir des floats."
    print(f"✅ Embeddings générés avec succès pour {len(chunks)} chunks.")

def test_error_handling():
    """Teste la gestion des erreurs (par exemple, si Ollama n'est pas disponible)."""
    agent = EmbeddingAgent()

    # Remplace requests.post par une fonction qui lève une exception
    with patch('requests.post') as mock_post:
        mock_post.side_effect = requests.exceptions.ConnectionError("Failed to connect")

        with pytest.raises(requests.exceptions.ConnectionError):
            agent.embedding_for_text("test")




