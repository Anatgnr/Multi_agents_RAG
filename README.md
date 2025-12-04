# StackEasy - RAG System

**StackEasy** est un système **RAG (Retrieval-Augmented Generation)** moderne et production-ready conçu pour récupérer des informations pertinentes dans une base de documents et générer des réponses synthétiques via un LLM local.

## 🎯 Caractéristiques Principales

- **Multi-format** : Supporte PDF, DOCX, TXT, Markdown
- **Vectorisation locale** : Embeddings via Ollama (nomic-embed-text)
- **Stockage vectoriel** : Weaviate v1.34.2 (vector database)
- **LLM local** : Synthèse via Ollama (llama3.2, mistral, etc.)
- **CLI intuitive** : Interface en ligne de commande simple et puissante
- **Tests complets** : 40+ tests unitaires et d'intégration
- **Séparation des concerns** : Architecture modulaire et maintenable

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        StackEasy Pipeline                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Reader (PDF, DOCX, TXT, MD)                                    │
│     ↓                                                             │
│  Chunker (split + overlap)                                      │
│     ↓                                                             │
│  EmbeddingAgent (nomic-embed-text via Ollama)                   │
│     ↓                                                             │
│  Ingestor (compute + store)                                     │
│     ↓                                                             │
│  Weaviate (vectorstore, 768-dim)                                │
│     ↓                                                             │
│  Retriever (semantic search)                                    │
│     ↓                                                             │
│  Answerer (LLM synthesis via Ollama)                            │
│     ↓                                                             │
│  User Response                                                   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## 📋 Prérequis

- **Python** 3.11+
- **Docker** (pour Weaviate)
- **Ollama** (local LLM + embeddings)

### Services Obligatoires

```bash
# 1. Lancer Weaviate (Docker)
docker-compose up -d

# 2. Lancer Ollama
ollama serve

# 3. Télécharger les modèles (dans un autre terminal)
ollama pull llama3.2
ollama pull nomic-embed-text
```

## 🚀 Installation

### 1. Cloner et configurer

```bash
git clone <repo>
cd StackEasy
conda create -n StackEasy_env python=3.11
conda activate StackEasy_env
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer les variables d'environnement

```bash
# .env (optionnel, sinon les defaults sont utilisés)
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
OLLAMA_EMBED_MODEL=nomic-embed-text
CHUNK_SIZE=300
CHUNK_OVERLAP=50
```

## 💻 Utilisation

### CLI Interface

#### 1️⃣ Ingérer un document

```bash
python src/main.py ingest --file path/to/document.pdf
```

**Options :**
- `--file` : Chemin du fichier (requis)
- `--chunk-size` : Taille des chunks en mots (défaut: 300)
- `--overlap` : Chevauchement entre chunks (défaut: 50)

**Exemple :**
```bash
python src/main.py ingest --file data/rapport2024.pdf --chunk-size 250 --overlap 30
```

#### 2️⃣ Poser une question

```bash
python src/main.py query --question "Quelle est la réponse ?" --top-k 5 --verbose
```

**Options :**
- `--question` : La question à poser (requis)
- `--top-k` : Nombre de chunks à récupérer (défaut: 5)
- `--verbose` : Affiche les documents récupérés et les scores

**Exemple :**
```bash
python src/main.py query --question "Quel est le chiffre d'affaires ?" --top-k 3 --verbose
```

#### 3️⃣ Réinitialiser Weaviate

```bash
python src/main.py reset
```

#### 4️⃣ Voir les statistiques

```bash
python src/main.py stats
```

### Exemple Complet

```bash
# 1. Réinitialiser (première utilisation)
python src/main.py reset

# 2. Ingérer un document
python src/main.py ingest --file docs/manual.pdf

# 3. Poser une question
python src/main.py query --question "Comment ça marche ?" --verbose

# 4. Vérifier les stats
python src/main.py stats
```

## 📦 Structure du Projet

```
StackEasy/
├── src/
│   ├── main.py                    # CLI orchestrator
│   ├── ingestion/
│   │   ├── Reader_agent.py        # Document reader
│   │   ├── Chunker_agent.py       # Text chunking
│   │   └── *.py
│   ├── embeddings/
│   │   └── Embedding_agent.py     # Ollama embeddings
│   ├── vectorStore/
│   │   ├── weaviat_client.py      # Weaviate wrapper
│   │   └── ingestor.py            # Storage orchestration
│   ├── retrevial/
│   │   └── Retrieval.py           # Semantic search
│   └── reasoning/
│       └── answerer.py             # LLM synthesis
├── tests/
│   ├── main_test.py               # Main CLI tests (13 tests)
│   ├── answerer_test.py           # Answerer tests (14 tests)
│   ├── weaviate_client_test.py    # Weaviate tests (15 tests)
│   ├── ingestor_test.py
│   ├── retrievial_test.py
│   └── data/
│       └── sample_doc.txt
├── config/
│   ├── agents_config.yaml         # Agent configuration
│   └── setting.yaml               # Global settings
├── docker-compose.yaml             # Weaviate setup
├── requirements.txt                # Python dependencies
├── pytest.ini                       # Pytest configuration
└── README.md                        # This file
```

## 🌐 Interface Web (Streamlit)

### Démarrage rapide

Lancez l'interface web avec une seule commande:

**Windows** :
```bash
run_app.bat
```

**Linux/Mac** :
```bash
bash run_app.sh
```

**Manuel** :
```bash
conda activate StackEasy_env
python run_app.py
```

L'interface s'ouvrira automatiquement à `http://localhost:8501`

### Fonctionnalités de l'Interface

#### 📤 Onglet "Upload Documents"
- **Téléchargement de fichiers** : Drag & drop ou sélection manuelle
- **Format supportés** : PDF, DOCX, TXT, MD
- **Options avancées** :
  - Taille des chunks (100-1000 mots)
  - Overlap entre chunks (0-200 mots)
  - Option de réinitialisation de la BD avant ingestion
- **Suivi en temps réel** : Progression de traitement et résultats

#### 💬 Onglet "Chat"
- **Chat interactif** : Posez des questions sur vos documents
- **Historique** : Conversation conservée pendant la session
- **Paramétrage** : Ajustez le nombre de documents récupérés (top-k)
- **Réponses intelligentes** : Synthèse via LLM sur les documents pertinents

#### 📊 Onglet "Statistics"
- **Statistiques de la BD** : Nombre de chunks, dimensions, modèle
- **Infos de stockage** : Détails du schéma Weaviate
- **Gestion** : Options de réinitialisation de la base

### Exemple d'utilisation

1. **Initialiser** : Réinitialiser la BD (⚠️ Danger Zone)
2. **Charger** : Télécharger 1+ documents via l'onglet Upload
3. **Attendre** : Laisser les agents traiter (chunking, embedding, stockage)
4. **Interroger** : Passer à l'onglet Chat et poser des questions
5. **Vérifier** : Voir les stats dans l'onglet Statistics

---

## 🧪 Tests

### Lancer tous les tests

```bash
pytest tests/ -v
```

### Lancer les tests unitaires uniquement

```bash
pytest tests/ -v -m "not integration"
```

### Lancer avec couverture

```bash
pytest tests/ --cov=src --cov-report=html
```

### Tests disponibles

| Fichier | Tests | Type |
|---------|-------|------|
| `main_test.py` | 13 | Unit + CLI |
| `answerer_test.py` | 14 | Unit + Intégration |
| `weaviate_client_test.py` | 15 | Unit + Intégration |
| `ingestor_test.py` | N | Unit |
| `retrievial_test.py` | N | Unit |

**Total : 40+ tests**

## ⚙️ Configuration Avancée

### Variables d'Environnement

| Variable | Défaut | Description |
|----------|--------|-------------|
| `OLLAMA_URL` | `http://localhost:11434` | URL du serveur Ollama |
| `OLLAMA_MODEL` | `llama3` | Modèle LLM principal |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Modèle d'embedding |
| `CHUNK_SIZE` | `300` | Taille des chunks (words) |
| `CHUNK_OVERLAP` | `50` | Chevauchement entre chunks |
| `WEAVIATE_URL` | `http://localhost:8080` | URL de Weaviate |

### Fichiers de Configuration

#### `config/agents_config.yaml`
```yaml
reader:
  supported_formats: [pdf, docx, txt, md]

chunker:
  chunk_size: 300
  overlap: 50

embedder:
  model: nomic-embed-text
  dimension: 768

answerer:
  model: llama3.2
  temperature: 0.2
  max_tokens: 512
```

## 🔧 Troubleshooting

### Erreur : "Ollama non accessible"
```
❌ Connexion refusée à Ollama
```

**Solution :**
```bash
# Vérifier que Ollama est lancé
ollama serve

# Ou spécifier une autre URL
export OLLAMA_URL=http://192.168.1.100:11434
```

### Erreur : "Vector dimension mismatch"
```
❌ new node has a vector with length 768. Existing nodes have vectors with length 384
```

**Solution :**
```bash
python src/main.py reset
# Puis relancer l'ingestion
```

### Erreur : "Weaviate non accessible"
```
❌ Connection refused to http://localhost:8080
```

**Solution :**
```bash
# Vérifier que Weaviate est lancé
docker-compose up -d

# Ou vérifier les logs
docker-compose logs weaviate
```

## 📊 Performances

- **Ingestion** : ~15 secondes pour 3 chunks (embedding inclus)
- **Retrieval** : ~2 secondes pour query + search
- **Synthesis** : ~3-5 secondes pour génération LLM
- **Total E2E** : ~20-25 secondes par cycle

## 🎓 Concepts Clés

### Chunking
Divise les documents en fragments avec chevauchement pour préserver le contexte.

```python
ChunkerAgent(chunk_size=300, overlap=50)  # 300 mots, 50 mots de chevauchement
```

### Embedding
Convertit les chunks en vecteurs 768-dimensionnels via `nomic-embed-text`.

```python
embeddings = EmbeddingAgent().embedding_for_chunks(chunks)
```

### Vector Search
Recherche sémantique dans Weaviate : trouve les chunks les plus proches du contexte.

```python
results = Retriever.search("Quelle est la réponse ?", top_k=5)
```

### LLM Synthesis
Utilise un LLM local pour synthétiser une réponse basée sur les chunks récupérés.

```python
answer = Answerer().generate_answer(question, retrieved_docs)
```

## 🤝 Contribution

Les contributions sont bienvenues ! Pour contribuer :

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 📧 Support

Pour toute question ou problème :
1. Consultez la documentation dans `Docs/`
2. Ouvrez une issue sur le repository
3. Contactez l'équipe de développement

## 🙏 Remerciements

- **Weaviate** : Vector database
- **Ollama** : LLM local et embeddings
- **CrewAI** : Framework d'agents (futur)

## 📅 Roadmap

- [ ] Intégration CrewAI pour agents supervisés
- [ ] Hybrid search (BM25 + vectors)
- [ ] Caching Redis
- [ ] Web API (FastAPI)
- [ ] Dashboard de monitoring
- [ ] Support du streaming de réponses
- [ ] Fine-tuning des modèles

---

**Made with ❤️ for Knowledge Retrieval**
