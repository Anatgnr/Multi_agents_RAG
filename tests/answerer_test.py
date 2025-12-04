import sys
import os
import pytest
import requests
from unittest.mock import patch, MagicMock
from requests.exceptions import Timeout, ConnectionError, HTTPError

# Ajouter src au path pour imports relatifs
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from reasoning.answerer import Answerer


def get_available_ollama_model():
    """Récupère le premier modèle disponible dans Ollama."""
    import os
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    try:
        response = requests.get(f"{ollama_url}/api/tags", timeout=2)
        if response.status_code == 200:
            models = response.json().get("models", [])
            if models:
                return models[0]["name"]  # Retourne le premier modèle
    except (ConnectionError, Timeout, Exception):
        pass
    return None

@pytest.fixture
def answerer():
    return Answerer()

def test_format_context_no_docs(answerer):
    docs = []
    result = answerer._format_context(docs)
    assert result == "Aucun contexte fourni."

def test_format_context_with_docs(answerer):
    docs = [
        {"source": "source1", "page": 1, "text": "Texte 1"},
        {"source": "source2", "page": 2, "text": "Texte 2"},
    ]
    result = answerer._format_context(docs)
    expected = "[0] (source: source1, page: 1)\nTexte 1\n\n[1] (source: source2, page: 2)\nTexte 2"
    assert result == expected

def test_build_prompt(answerer):
    query = "Quelle est la capitale de la France ?"
    docs = [
        {"source": "source1", "page": 1, "text": "Paris est la capitale de la France."}
    ]
    result = answerer._build_prompt(query, docs)
    assert "Quelle est la capitale de la France ?" in result
    assert "Paris est la capitale de la France." in result

@patch("reasoning.answerer.requests.post")
def test_call_ollama_success(mock_post, answerer):
    mock_response = MagicMock()
    mock_response.json.return_value = {"message": {"content": "Ceci est une réponse."}}
    mock_response.raise_for_status = MagicMock()
    mock_post.return_value = mock_response

    prompt = "Test prompt"
    result = answerer._call_ollama(prompt)
    assert result == "Ceci est une réponse."
    # Vérifier que les paramètres sont passés correctement à Ollama
    call_json = mock_post.call_args[1]["json"]
    assert call_json["model"] == answerer.model
    assert call_json["temperature"] == answerer.temperature

@patch("reasoning.answerer.requests.post")
def test_call_ollama_fallback(mock_post, answerer):
    """Teste le fallback quand /api/chat ne retourne pas 'message'."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": "Réponse de fallback."}
    mock_response.raise_for_status = MagicMock()
    mock_post.return_value = mock_response

    prompt = "Test prompt"
    result = answerer._call_ollama(prompt)
    assert result == "Réponse de fallback."

@patch("reasoning.answerer.requests.post")
def test_call_ollama_error(mock_post, answerer):
    mock_post.side_effect = Exception("Erreur réseau")
    prompt = "Test prompt"
    with pytest.raises(Exception, match="Erreur réseau"):
        answerer._call_ollama(prompt)

@patch("reasoning.answerer.Answerer._call_ollama")
def test_generate_answer(mock_call_ollama, answerer):
    mock_call_ollama.return_value = "Réponse générée."
    query = "Quelle est la capitale de la France ?"
    docs = [{"source": "source1", "page": 1, "text": "Paris est la capitale de la France."}]
    result = answerer.generate_answer(query, docs)
    assert result == "Réponse générée."


# ====== TESTS ADDITIONNELS POUR CAS LIMITES ======

@patch("reasoning.answerer.requests.post")
def test_call_ollama_empty_response(mock_post, answerer):
    """Teste l'erreur quand Ollama retourne une réponse vide."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"message": {"content": ""}}
    mock_response.raise_for_status = MagicMock()
    mock_post.return_value = mock_response

    prompt = "Test prompt"
    with pytest.raises(ValueError, match="Aucun contenu"):
        answerer._call_ollama(prompt)


@patch("reasoning.answerer.requests.post")
def test_call_ollama_response_with_whitespace(mock_post, answerer):
    """Teste que les espaces/newlines sont supprimés."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"message": {"content": "  Réponse avec espaces  \n"}}
    mock_response.raise_for_status = MagicMock()
    mock_post.return_value = mock_response

    prompt = "Test prompt"
    result = answerer._call_ollama(prompt)
    assert result == "Réponse avec espaces"


def test_answerer_custom_params(answerer):
    """Teste que les paramètres custom sont stockés."""
    custom_answerer = Answerer(
        model="mistral",
        temperature=0.8,
        max_tokens=1024,
        timeout=30,
    )
    assert custom_answerer.model == "mistral"
    assert custom_answerer.temperature == 0.8
    assert custom_answerer.max_tokens == 1024
    assert custom_answerer.timeout == 30


# ====== TESTS D'INTÉGRATION RÉELS ======

@pytest.mark.integration
def test_ollama_reachable():
    """Teste que Ollama est accessible (optionnel)."""
    import os
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    try:
        response = requests.get(f"{ollama_url}/api/tags", timeout=2)
        assert response.status_code == 200, f"Ollama retourne {response.status_code}"
    except (ConnectionError, Timeout):
        pytest.skip("Ollama non accessible — test d'intégration skippé")


@pytest.mark.integration
def test_answerer_with_real_ollama():
    """Test réel avec Ollama (skip si pas accessible ou pas de modèle)."""
    import os
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    
    try:
        # Vérifier que Ollama est accessible
        requests.get(f"{ollama_url}/api/tags", timeout=2)
    except (ConnectionError, Timeout):
        pytest.skip("Ollama non accessible")
    
    # Récupérer le modèle disponible
    model_name = get_available_ollama_model()
    if not model_name:
        pytest.skip("Aucun modèle disponible dans Ollama")
    
    answerer = Answerer(model=model_name, ollama_url=ollama_url, timeout=30)
    
    # Test simple
    query = "Quelle est la capitale de la France ?"
    docs = [{"source": "test", "page": 1, "text": "Paris est la capitale de la France."}]
    
    result = answerer.generate_answer(query, docs)
    
    # Vérifications
    assert isinstance(result, str)
    assert len(result) > 0
    # On peut attendre "Paris" ou "capital" dans la réponse
    assert any(word in result.lower() for word in ["paris", "capital", "france"])


@patch("reasoning.answerer.requests.post")
def test_call_ollama_timeout(mock_post, answerer):
    """Teste que le timeout est respecté."""
    # Simuler un timeout
    mock_post.side_effect = Timeout("Connexion timeout")
    
    prompt = "Test timeout"
    with pytest.raises(Timeout):
        answerer._call_ollama(prompt)
    
    # Vérifier que timeout a été passé à requests
    call_timeout = mock_post.call_args[1]["timeout"]
    assert call_timeout == answerer.timeout


@patch("reasoning.answerer.requests.post")
def test_call_ollama_connection_error(mock_post, answerer):
    """Teste la gestion erreur de connexion."""
    mock_post.side_effect = ConnectionError("Cannot connect to Ollama")
    
    prompt = "Test connection error"
    with pytest.raises(ConnectionError):
        answerer._call_ollama(prompt)


@patch("reasoning.answerer.Answerer._call_ollama")
def test_generate_answer_with_multiple_docs(mock_call_ollama, answerer):
    """Teste generate_answer avec plusieurs documents."""
    mock_call_ollama.return_value = "Réponse complète."
    
    query = "Résume les 3 points clés"
    docs = [
        {"source": "doc1.pdf", "page": 1, "text": "Point 1: Ceci est important."},
        {"source": "doc2.pdf", "page": 2, "text": "Point 2: Ceci aussi."},
        {"source": "doc3.pdf", "page": 3, "text": "Point 3: Et cetera."},
    ]
    
    result = answerer.generate_answer(query, docs)
    
    assert result == "Réponse complète."
    # Vérifier que le prompt contient tous les docs
    prompt_arg = mock_call_ollama.call_args[0][0]
    assert "Point 1" in prompt_arg
    assert "Point 2" in prompt_arg
    assert "Point 3" in prompt_arg


@patch("reasoning.answerer.requests.post")
def test_call_ollama_malformed_json(mock_post, answerer):
    """Teste résilience si Ollama retourne JSON malformé."""
    mock_response = MagicMock()
    mock_response.json.side_effect = ValueError("Invalid JSON")
    mock_response.raise_for_status = MagicMock()
    mock_post.return_value = mock_response
    
    prompt = "Test malformed"
    with pytest.raises(ValueError):
        answerer._call_ollama(prompt)