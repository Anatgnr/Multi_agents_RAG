# Architecture StackEasy - Documentation Technique

## 📋 Table des Matières

1. [Vision Globale](#vision-globale)
2. [Stack Technique](#stack-technique)
3. [Pipeline RAG](#pipeline-rag)
4. [Modules Détaillés](#modules-détaillés)
5. [Flux de Données](#flux-de-données)
6. [Décisions Architecturales](#décisions-architecturales)
7. [Performance & Scalabilité](#performance--scalabilité)
8. [Roadmap Technique](#roadmap-technique)

---

## 🎯 Vision Globale

StackEasy est un système **RAG (Retrieval-Augmented Generation)** modulaire et découplé qui suit le pattern :

```
Document Input → Processing → Vectorization → Retrieval → Synthesis → User Response
```

**Principaux Objectifs :**
- ✅ Zéro dépendance cloud (100% local)
- ✅ Séparation des responsabilités (chaque module fait une chose)
- ✅ Testabilité complète (40+ tests)
- ✅ Extensibilité (facile d'ajouter de nouveaux agents)
- ✅ Performance acceptable (< 25s par cycle complet)

---

## 🏗️ Stack Technique

| Couche | Composant | Version | Raison |
|--------|-----------|---------|--------|
| **Vector DB** | Weaviate | 1.34.2 | Open-source, API v4, vecteurs 768-dim natifs |
| **Embeddings** | Ollama + nomic-embed-text | Latest | 768-dim, local, rapide (0.5s/doc) |
| **LLM** | Ollama + llama3.2 | Latest | Capable de raisonnement, local, gratuit |
| **Runtime** | Python | 3.11.14 | Support async, excellente écosystème ML |
| **CLI** | argparse | Built-in | Minimal, pas de deps externes |
| **Testing** | pytest | 7.4.0 | Standard Python, excellent support |
| **Orchestration** | CrewAI | 0.30.0 | Future (non intégré pour l'instant) |

### Pourquoi Pas les Alternatives ?

| Décision | Alternative | Trade-off |
|----------|-------------|-----------|
| **Weaviate** (au lieu de Pinecone) | Pinecone, Qdrant | Weaviate = open-source, local, gratuit ; Pinecone = cloud, coûteux |
| **Ollama** (au lieu d'API cloud) | OpenAI, Anthropic | Ollama = 0€, latence ~3s ; Cloud = coûteux, dépendance réseau |
| **nomic-embed-text** (au lieu de text-embedding-3) | OpenAI embeddings | Nomic = 768-dim, libre ; OpenAI = 1536-dim, payant |
| **Python** (au lieu de Go/Rust) | Go, Rust | Python = riche écosystème ML ; Rust = performance mais complexe |

---

## 🔄 Pipeline RAG

### Vue d'Ensemble

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        StackEasy RAG Pipeline                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │  PHASE 1: INGESTION (Une seule fois par document)              │   │
│  ├─────────────────────────────────────────────────────────────────┤   │
│  │                                                                   │   │
│  │  1. Reader                    2. Chunker                         │   │
│  │  ┌──────────┐               ┌──────────┐                        │   │
│  │  │ PDF/DOCX │ ──────────→   │ 300-word │ ──────────→           │   │
│  │  │ TXT/MD   │   (pages)      │ chunks   │  (overlap)            │   │
│  │  └──────────┘               └──────────┘                        │   │
│  │                                  ↓                               │   │
│  │  3. EmbeddingAgent            4. Ingestor                       │   │
│  │  ┌──────────┐               ┌──────────┐                        │   │
│  │  │ 768-dim  │ ──────────→   │ Weaviate │                       │   │
│  │  │ embeddings   (nomic)      │ Storage  │                       │   │
│  │  └──────────┘               └──────────┘                        │   │
│  │                                  ↓                               │   │
│  │                           [DocumentChunk Collection]             │   │
│  │                                                                   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │  PHASE 2: QUERY (Pour chaque question utilisateur)             │   │
│  ├─────────────────────────────────────────────────────────────────┤   │
│  │                                                                   │   │
│  │  5. Retriever                 6. Answerer                       │   │
│  │  ┌──────────┐               ┌──────────┐                        │   │
│  │  │ Question │ ──────────→   │ LLM      │                       │   │
│  │  │ (embed)  │  (vector      │ Synthesis│ ──────────→           │   │
│  │  │ (search) │   search)     │          │  (llama3.2)           │   │
│  │  └──────────┘               └──────────┘                        │   │
│  │                                  ↓                               │   │
│  │                          [Synthesized Answer]                    │   │
│  │                                                                   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

### Étapes du Pipeline

#### Phase 1 : Ingestion (Offline, une seule fois)

```python
# 1. Reader : Extrait le texte du document
pages = ReaderAgent().load("document.pdf")
# Output: [{"text": "...", "source": "document.pdf", "page": 1}, ...]

# 2. Chunker : Divise en chunks avec chevauchement
chunks = ChunkerAgent(chunk_size=300, overlap=50).chunk(pages)
# Output: [{"text": "...", "chunk_id": "uuid", "chunk_index": 0, ...}, ...]

# 3. EmbeddingAgent : Génère les vecteurs
embeddings = EmbeddingAgent().embedding_for_chunks(chunks)
# Output: [[0.1, 0.2, ..., 768-dim], ...]

# 4. Ingestor : Stocke dans Weaviate
num_stored = store_chunks(chunks, embeddings, weaviate_client)
# Output: count of stored chunks
```

#### Phase 2 : Query (Online, pour chaque requête utilisateur)

```python
# 5. Retriever : Recherche sémantique
query_vector = EmbeddingAgent().embedding_for_text(query)
retrieved_docs = Retriever().search(query_vector, top_k=5)
# Output: [{"text": "...", "source": "...", "score": 0.85}, ...]

# 6. Answerer : Synthèse LLM
prompt = build_prompt(query, retrieved_docs)
answer = Answerer().generate_answer(prompt)
# Output: "Réponse synthétique basée sur les documents..."
```

---

## 🧩 Modules Détaillés

### 1. ReaderAgent (`src/ingestion/Reader_agent.py`)

**Rôle** : Extraire le texte brut de différents formats.

**API** :
```python
class ReaderAgent:
    def load(file_path: str) -> List[Dict]:
        """Returns: [{"source", "page", "text"}, ...]"""
```

**Formats Supportés** :
- ✅ PDF (extraction par page)
- ✅ DOCX (extraction des paragraphes)
- ✅ TXT (lecture directe)
- ✅ Markdown (lecture directe)

**Caractéristiques** :
- Gère les erreurs d'encodage (UTF-8 fallback)
- Extraction par page pour les PDFs
- Pas de nettoyage agressif (préservation du contexte)

---

### 2. ChunkerAgent (`src/ingestion/Chunker_agent.py`)

**Rôle** : Diviser le texte en chunks avec chevauchement.

**API** :
```python
class ChunkerAgent:
    def __init__(self, chunk_size: int = 300, overlap: int = 50):
        pass
    
    def split_into_chunks(text: str, source: str, page: int = None) -> List[Dict]:
        """Returns chunks with metadata: chunk_id, chunk_index, start_token, end_token"""
```

**Stratégie** :
```
Original text: "word1 word2 word3 word4 word5 word6 word7 word8"
chunk_size=3, overlap=1

Chunk 0: [word1 word2 word3]
          ├─ start_token: 0
          └─ end_token: 3

Chunk 1: [word3 word4 word5]  ← overlap = 1 word
          ├─ start_token: 2
          └─ end_token: 5
```

**Métadonnées Générées** :
- `chunk_id` : UUID unique
- `chunk_index` : Position dans le document
- `start_token` / `end_token` : Pour traçabilité
- `source`, `page` : Origine du chunk

---

### 3. EmbeddingAgent (`src/embeddings/Embedding_agent.py`)

**Rôle** : Générer les vecteurs 768-dimensionnels via Ollama.

**API** :
```python
class EmbeddingAgent:
    def embedding_for_text(text: str) -> List[float]:
        """Returns 768-dim vector"""
    
    def embedding_for_chunks(chunks: List[Dict]) -> List[List[float]]:
        """Returns list of 768-dim vectors"""
```

**Modèle** : `nomic-embed-text`
- **Dimension** : 768
- **Performance** : ~0.5s per document
- **Coût** : 0€ (local)

**Intégration Ollama** :
```bash
POST http://localhost:11434/api/embeddings
{
  "model": "nomic-embed-text",
  "prompt": "text to embed"
}
```

---

### 4. WeaviateClient (`src/vectorStore/weaviat_client.py`)

**Rôle** : Abstraction complète de Weaviate (CRUD + search).

**API Principale** :
```python
class WeaviateClient:
    def add_chunk(chunk: Dict, embedding: List[float]) -> bool:
        """Insert single chunk"""
    
    def add_chunks(chunks: List[Dict], embeddings: List[List[float]]) -> int:
        """Batch insert chunks"""
    
    def query_similar(vector: List[float], limit: int = 5) -> List[Dict]:
        """Semantic search by vector"""
    
    def count_chunks() -> int:
        """Total chunks stored"""
    
    def reset() -> None:
        """Delete and recreate schema"""
```

**Schéma Weaviate** :
```
Collection: DocumentChunk
├── Properties:
│   ├── text (String)
│   ├── source (String)
│   ├── page (Int)
│   ├── chunk_id (String)
│   ├── chunk_index (Int)
│   ├── start_token (Int)
│   └── end_token (Int)
└── Vector: self_provided (768-dim)
```

**Gestion des Erreurs** :
- Validation des vecteurs (dimension, type)
- Retry automatique sur failure temporaire
- Logging détaillé des opérations

---

### 5. Ingestor (`src/vectorStore/ingestor.py`)

**Rôle** : Orchestration du pipeline embedding → storage.

**API** :
```python
def compute_embeddings(chunks: List[Dict], embedder=None) -> List[List[float]]:
    """Compute embeddings for chunks"""

def store_chunks(chunks: List[Dict], embeddings: List[List[float]], 
                 weaviate_client=None, reset: bool = False) -> int:
    """Store chunks and embeddings in Weaviate"""
```

**Séparation des Responsabilités** :
- `compute_embeddings()` : Embedding uniquement
- `store_chunks()` : Storage uniquement
- Permet de modifier l'un sans affecter l'autre

---

### 6. Retriever (`src/retrevial/Retrieval.py`)

**Rôle** : Recherche sémantique dans Weaviate.

**API** :
```python
class Retriever:
    def __init__(self, weaviate_client, embedder, class_name: str = "DocumentChunk"):
        pass
    
    def search(query: str, top_k: int = 5) -> List[Dict]:
        """Retrieve top-k most similar documents"""
```

**Flux** :
1. Embed la query via `EmbeddingAgent`
2. Recherche les K vecteurs les plus proches dans Weaviate
3. Normalise les résultats

**Output** :
```python
[
    {
        "text": "...",
        "source": "document.pdf",
        "page": 1,
        "chunk_id": "uuid",
        "score": 0.85  # Distance cosinus
    },
    ...
]
```

---

### 7. Answerer (`src/reasoning/answerer.py`)

**Rôle** : Synthèse des réponses via LLM Ollama.

**API** :
```python
class Answerer:
    def generate_answer(query: str, retrieved_docs: List[Dict]) -> str:
        """Generate answer using LLM"""
```

**Prompt Engineering** :
```
Tu es un expert du RAG. Réponds strictement à partir des documents fournis.

### Contexte :
[Document 1]
[Document 2]
...

### Question :
{user_question}

### Consignes :
- Réponds uniquement à partir du contexte
- Ne fais aucune supposition
- Si la réponse n'est pas dans le contexte, dis "Je ne trouve pas..."
```

**Fallback** :
- Support `/api/chat` (format standard)
- Support `/api/generate` (format alternatif)
- Validation de réponses vides
- Timeout configurable (défaut: 60s)

---

## 📊 Flux de Données

### Vue Complète des Transformations

```
┌─────────────────────────────────────────────────────────────────┐
│                    INGESTION DATA FLOW                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  PDF File                                                       │
│    │                                                             │
│    └─→ [Reader]                                                │
│         │ Extracts pages                                         │
│         ↓                                                         │
│    List[{"text": str, "source": str, "page": int}]             │
│         │                                                         │
│         └─→ [Chunker]                                           │
│              │ Splits with overlap                               │
│              ↓                                                     │
│    List[{"text": str, "chunk_id": str, "chunk_index": int, ...}]│
│              │                                                     │
│              └─→ [EmbeddingAgent]                               │
│                   │ Generates vectors                            │
│                   ↓                                                │
│    List[List[float]] (768-dim vectors)                          │
│                   │                                                │
│                   └─→ [Ingestor + WeaviateClient]              │
│                        │ Stores in DB                            │
│                        ↓                                          │
│                   Weaviate Collection                            │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                       QUERY DATA FLOW                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  User Question                                                  │
│    │                                                             │
│    └─→ [EmbeddingAgent]                                         │
│         │ Embeds query                                          │
│         ↓                                                         │
│    List[float] (768-dim query vector)                           │
│         │                                                         │
│         └─→ [Retriever + WeaviateClient]                       │
│              │ Vector search (cosine similarity)                 │
│              ↓                                                     │
│    List[Dict] (top-5 chunks with scores)                       │
│              │                                                     │
│              └─→ [Answerer]                                     │
│                   │ Builds prompt + calls LLM                   │
│                   ↓                                                │
│              Synthesized Answer                                  │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Décisions Architecturales

### 1. Pourquoi Weaviate ?

**Choix** : Weaviate 1.34.2 avec Weaviate Cloud Service non utilisé (100% local)

**Alternatives Évaluées** :
- ❌ **Pinecone** : Cloud-only, coûteux ($0.30/1M vectors/mois)
- ❌ **Qdrant** : Excellent mais plus complexe à déployer
- ✅ **Weaviate** : Open-source, Docker, API v4 moderne, vecteurs natifs

**Trade-off** :
- Avantage : 0€ coût, contrôle total, pas de latence réseau
- Inconvénient : Scalabilité limitée (optimal jusqu'à ~100k vecteurs)

---

### 2. Pourquoi Ollama ?

**Choix** : Ollama pour embeddings et LLM

**Alternatives Évaluées** :
- ❌ **OpenAI API** : $0.02/1K tokens (embedding) + LLM coûteux
- ❌ **Hugging Face** : Require GPU, plus de latence
- ✅ **Ollama** : Gratuit, local, ~3s latence acceptable

**Trade-off** :
- Avantage : 0€ coût, contrôle total, données privées
- Inconvénient : Latence ~3s pour llama3.2, qualité < GPT-4

---

### 3. Chunking Overlap

**Choix** : 300 words par chunk, 50 words chevauchement

```
Document: "...word1 word2 word3 ... word305 word306..."
chunk_size=300, overlap=50

Chunk 0: [word1...word300]
Chunk 1: [word251...word550]   ← 50 words overlap
Chunk 2: [word501...word800]   ← 50 words overlap
```

**Justification** :
- **+20% stockage** : Nécessaire
- **+contexte** : Preserve semantic boundaries
- **−hallucination** : LLM a plus de contexte pour répondre

---

### 4. Séparation Reader/Chunker/Embedder

**Architecture Choisie** : Trois modules indépendants

```python
# ✅ Indépendance complète
pages = reader.load(file)
chunks = chunker.split_into_chunks(pages)
embeddings = embedder.embedding_for_chunks(chunks)
store_chunks(chunks, embeddings)
```

**Avantages** :
- Chaque module testable indépendamment
- Easy to swap readers (PDF, DOCX, etc.)
- Easy to swap embedders (OpenAI, Hugging Face)

**Alternative Rejetée** : Pipeline monolithique
```python
# ❌ Couplage tight
pipeline.ingest(file)  # Implicitly uses Reader → Chunker → Embedder
```

---

### 5. CLI via argparse

**Choix** : argparse (standard Python)

**Alternatives** :
- ❌ **Click** : Ajoute une dépendance externe
- ❌ **Typer** : Modern mais plus lourd
- ✅ **argparse** : Built-in Python, suffisant

**Commandes Implémentées** :
```bash
python main.py ingest --file doc.pdf
python main.py query --question "Q?" --top-k 5
python main.py reset
python main.py stats
```

---

## ⚡ Performance & Scalabilité

### Benchmarks Réels

| Opération | Temps | Bottleneck |
|-----------|-------|-----------|
| **Read PDF (1 page)** | ~0.1s | I/O |
| **Chunking (3 chunks)** | ~0.01s | Negligible |
| **Embedding (3 chunks)** | ~6s | Ollama (nomic-embed) |
| **Storage (3 chunks)** | ~0.2s | Weaviate batch |
| **Vector Search** | ~2s | Weaviate (768-dim HNSW) |
| **LLM Synthesis** | ~3-5s | Ollama (llama3.2) |
| **Total E2E** | ~20-25s | LLM latency |

### Limites de Scalabilité

| Aspect | Limite | Justification |
|--------|--------|---------------|
| **Documents** | ~10k | Weaviate local storage |
| **Chunks** | ~100k | Optimal HNSW index performance |
| **Avg Response Time** | ~25s | LLM latency dominant |
| **Concurrent Users** | ~5-10 | Single Ollama instance |

### Optimisations Futures

1. **Caching** : Redis pour requêtes fréquentes
2. **Batching** : Traiter plusieurs requêtes en parallèle
3. **Distillation** : Fine-tuner un modèle plus petit
4. **Hybrid Search** : Combiner BM25 + vecteurs

---

## 🚀 Roadmap Technique

### Phase 1 (Actuelle) ✅
- [x] Core RAG pipeline
- [x] Weaviate integration
- [x] Ollama embeddings + LLM
- [x] CLI interface
- [x] Tests complètes

### Phase 2 (Q1 2025)
- [ ] CrewAI agents supervisor
- [ ] Web API (FastAPI)
- [ ] Authentication (JWT)
- [ ] Hybrid search (BM25 + vectors)

### Phase 3 (Q2 2025)
- [ ] Redis caching
- [ ] Streaming responses
- [ ] Dashboard monitoring
- [ ] Multi-language support

### Phase 4 (Q3+ 2025)
- [ ] Fine-tuning pipeline
- [ ] Knowledge graph integration
- [ ] Multi-modal embeddings
- [ ] Distributed deployment

---

## 📐 Diagrammes C4

### Level 1 : System Context

```
┌─────────────────────────────────────────────────────┐
│                                                     │
│  ┌─────────────┐          ┌──────────────────────┐ │
│  │   User      │──────→   │    StackEasy RAG     │ │
│  │             │←─────    │    System            │ │
│  └─────────────┘          └──────────────────────┘ │
│                                   │                │
│                    ┌──────────────┼──────────────┐ │
│                    ↓              ↓              ↓ │
│              ┌──────────┐  ┌──────────┐  ┌─────────┐
│              │ Weaviate │  │  Ollama  │  │   FS    │
│              │   DB     │  │(Embedder)│  │ (Docs)  │
│              └──────────┘  └──────────┘  └─────────┘
│                                                     │
└─────────────────────────────────────────────────────┘
```

### Level 2 : Container Diagram

```
┌────────────────────────────────────────────────────┐
│                  StackEasy System                   │
├────────────────────────────────────────────────────┤
│                                                     │
│  ┌────────────────────────────────────────────┐   │
│  │         src/ (Python Package)              │   │
│  ├────────────────────────────────────────────┤   │
│  │                                             │   │
│  │  ┌──────────────────────────────────────┐ │   │
│  │  │  main.py (CLI Orchestrator)         │ │   │
│  │  └──────────────────────────────────────┘ │   │
│  │                    │                       │   │
│  │     ┌──────────────┼──────────────┐       │   │
│  │     ↓              ↓              ↓       │   │
│  │  ┌────────┐  ┌─────────┐  ┌──────────┐  │   │
│  │  │ Reader │  │ Chunker │  │ Embedder │  │   │
│  │  └────────┘  └─────────┘  └──────────┘  │   │
│  │                                           │   │
│  │  ┌──────────────────────────────────────┐ │   │
│  │  │  vectorStore/ (Weaviate Wrapper)    │ │   │
│  │  │  ├─ WeaviateClient                  │ │   │
│  │  │  └─ Ingestor                        │ │   │
│  │  └──────────────────────────────────────┘ │   │
│  │                                             │   │
│  │  ┌──────────────────────────────────────┐ │   │
│  │  │  retrevial/ (Retrieval)              │ │   │
│  │  └──────────────────────────────────────┘ │   │
│  │                                             │   │
│  │  ┌──────────────────────────────────────┐ │   │
│  │  │  reasoning/ (Answerer)               │ │   │
│  │  └──────────────────────────────────────┘ │   │
│  │                                             │   │
│  └────────────────────────────────────────────┘   │
│                                                     │
└────────────────────────────────────────────────────┘
```

---

## 🔗 Références

- [Weaviate Docs](https://weaviate.io/developers/weaviate/)
- [Ollama GitHub](https://github.com/ollama/ollama)
- [RAG Pattern](https://docs.anthropic.com/en/docs/build-a-chatbot)
- [Vector Embeddings](https://huggingface.co/docs/transformers/tasks/sentence_similarity)

---

**Last Updated**: 2025-12-04
**Status**: Production Ready ✅
