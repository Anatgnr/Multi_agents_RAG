import sys
import os
import pytest

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
from ingestion.Reader_agent import ReaderAgent

@pytest.fixture
def reader_agent():
    return ReaderAgent()

def test_reader_agent_load(reader_agent):
    # Vérifie que le fichier PDF existe
    pdf_path = "Docs/PDF/stackeasy_rag_weekend_challenge.pdf"
    assert os.path.exists(pdf_path), f"Le fichier {pdf_path} n'existe pas."

    # Charge le fichier PDF
    docs = reader_agent.load(pdf_path)

    # Vérifie que le résultat est une liste non vide
    assert len(docs) > 0, "La liste des documents ne doit pas être vide."

    # Vérifie que chaque élément est un dictionnaire avec les clés attendues
    for i, doc in enumerate(docs):
        assert isinstance(doc, dict), f"Le document {i} doit être un dictionnaire."
        assert "source" in doc, f"Le document {i} doit contenir la clé 'source'."
        assert "page" in doc, f"Le document {i} doit contenir la clé 'page'."
        assert "text" in doc, f"Le document {i} doit contenir la clé 'text'."
        assert isinstance(doc["text"], str), f"Le champ 'text' du document {i} doit être une chaîne de caractères."

    print(f"✅ Fichier {pdf_path} chargé avec succès. Nombre de chunks: {len(docs)}")

def test_reader_agent_load_nonexistent_file(reader_agent):
    # Teste le comportement avec un fichier inexistant
    with pytest.raises(FileNotFoundError):
        reader_agent.load("nonexistent_file.pdf")
