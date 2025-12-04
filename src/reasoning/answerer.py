import os
import requests
import logging
from typing import List, Dict, Any

# Configuration depuis variables d'env (comme EmbeddingAgent)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

logger = logging.getLogger(__name__)


class Answerer:
    """
    Answerer utilisant un LLM Ollama pour synthétiser une réponse
    basée sur des documents récupérés depuis Weaviate.
    
    Compatible avec le pipeline RAG : Retriever → Answerer.
    """

    def __init__(
        self,
        model: str = OLLAMA_MODEL,
        ollama_url: str = OLLAMA_URL,
        temperature: float = 0.2,
        max_tokens: int = 512,
        timeout: int = 60,
    ):
        """
        Args:
            model: Nom du modèle Ollama (ex: "llama3", "mistral")
            ollama_url: URL de base du serveur Ollama
            temperature: Température (0.0 = déterministe, 1.0 = créatif)
            max_tokens: Tokens max dans la réponse
            timeout: Timeout en secondes pour appel Ollama
        """
        self.model = model
        self.ollama_url = ollama_url
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.logger = logging.getLogger(__name__)

    # ---------------------------------------------------------
    # Formatage du contexte (chunks → texte + citations)
    # ---------------------------------------------------------
    def _format_context(self, docs: List[Dict[str, Any]]) -> str:
        if not docs:
            return "Aucun contexte fourni."

        formatted_chunks = []
        for i, d in enumerate(docs):
            formatted_chunks.append(
                f"[{i}] (source: {d.get('source')}, page: {d.get('page')})\n{d.get('text')}"
            )

        return "\n\n".join(formatted_chunks)

    # ---------------------------------------------------------
    # Construction du prompt (contexte + question)
    # ---------------------------------------------------------
    def _build_prompt(self, query: str, docs: List[Dict[str, Any]]) -> str:
        context_text = self._format_context(docs)

        return f"""
Tu es un expert du RAG. Réponds strictement à partir des documents fournis.

### Contexte :
{context_text}

### Question :
{query}

### Consignes importantes :
- Réponds uniquement à partir du contexte.
- Ne fais aucune supposition.
- Si la réponse n'est pas dans le contexte, dis "Je ne trouve pas cette information dans les documents fournis."
- À la fin, liste les sources utilisées sous forme :
Sources : [0], [3], [5]
"""

    # ---------------------------------------------------------
    # Appel LLM Ollama
    # ---------------------------------------------------------
    def _call_ollama(self, prompt: str) -> str:
        """Appelle Ollama via l'endpoint /api/chat avec fallback.
        
        Supporte deux formats de réponse Ollama :
        - /api/chat : {"message": {"content": "..."}}
        - /api/generate : {"response": "..."}
        """
        chat_url = f"{self.ollama_url}/api/chat"
        
        try:
            self.logger.debug(f"Appel Ollama ({self.model}) via {chat_url}")
            response = requests.post(
                chat_url,
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "stream": False,
                    "temperature": self.temperature,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()

            # Tenter format /api/chat d'abord
            answer = data.get("message", {}).get("content")
            if not answer:
                # Fallback format /api/generate
                answer = data.get("response")
            
            if not answer:
                self.logger.warning(f"Réponse Ollama vide : {data}")
                raise ValueError("Aucun contenu dans la réponse Ollama")
            
            return answer.strip()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Erreur appel Ollama {self.model}: {e}")
            raise
        except (KeyError, ValueError) as e:
            self.logger.error(f"Erreur parsing réponse Ollama: {e}")
            raise

    # ---------------------------------------------------------
    # Méthode principale
    # ---------------------------------------------------------
    def generate_answer(
        self,
        query: str,
        retrieved_docs: List[Dict[str, Any]],
    ) -> str:
        """
        Génère une réponse synthétique basée sur :
        - la question utilisateur
        - les chunks retournés par Retrieval
        """

        prompt = self._build_prompt(query, retrieved_docs)

        self.logger.info("🧠 Génération de la réponse via Ollama…")

        answer = self._call_ollama(prompt)

        self.logger.info("✔️ Réponse générée avec succès.")
        return answer
