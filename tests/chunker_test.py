import sys
import os
import pytest

# Ajouter src au path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
from ingestion.Chunker_agent import ChunkerAgent

@pytest.fixture
def chunker():
    """Fixture pour créer une instance de ChunkerAgent."""
    return ChunkerAgent(chunk_size=50, overlap=10)

def test_chunker(chunker):
    """Teste le découpage de texte en chunks."""
    # Charger le texte de test
    path = os.path.join(os.path.dirname(__file__), "data", "text_for_chunking.txt")
    assert os.path.exists(path), f"Le fichier {path} n'existe pas."

    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    chunks = chunker.split_into_chunks(text, source="test", page=None)

    # Vérifie que le résultat est une liste non vide
    assert len(chunks) > 1, "❌ Chunker n’a généré qu’un seul chunk"

    # Vérifie que chaque chunk a la structure attendue
    for i, chunk in enumerate(chunks):
        assert isinstance(chunk, dict), f"Le chunk {i} doit être un dictionnaire."
        assert "text" in chunk, f"Le chunk {i} doit contenir la clé 'text'."
        assert "source" in chunk, f"Le chunk {i} doit contenir la clé 'source'."
        assert "page" in chunk, f"Le chunk {i} doit contenir la clé 'page'."
        assert "chunk_index" in chunk, f"Le chunk {i} doit contenir la clé 'chunk_index'."
        assert isinstance(chunk["text"], str), f"Le champ 'text' du chunk {i} doit être une chaîne de caractères."
        assert isinstance(chunk["source"], str), f"Le champ 'source' du chunk {i} doit être une chaîne de caractères."
        assert isinstance(chunk["chunk_index"], int), f"Le champ 'chunk_index' du chunk {i} doit être un entier."

    print(f"✅ Chunker OK. Chunks générés : {len(chunks)}")
    for c in chunks[:3]:
        print("----")
        print(c["text"][:200], "...")
        print("index:", c["chunk_index"])
