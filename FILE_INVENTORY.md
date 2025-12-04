# StackEasy RAG Multi-Agent Project - File Inventory

## Project Structure Overview

```
StackEasy/
├── src/                           # Source code
├── tests/                         # Test suite
├── config/                        # Configuration files
├── Docs/                          # Documentation
├── Plan/                          # Project planning
├── docker-compose.yaml            # Docker configuration
├── requirements.txt               # Python dependencies
├── README.md                      # Project overview
├── Architecture.md                # Technical architecture
├── pytest.ini                     # Pytest configuration
└── FILE_INVENTORY.md              # This file
```

---

## 📂 Core Source Files (src/)

### 🚀 Main Entry Point

| File | Purpose | Status |
|------|---------|--------|
| `src/main.py` | CLI entry point with 6 commands (ingest, query, pipeline, reset, stats, info) | ✅ Active |

### 🤖 CrewAI Integration (src/crewai_integration/)

| File | Purpose | Status |
|------|---------|--------|
| `src/crewai_integration/__init__.py` | Package initialization | ✅ Active |
| `src/crewai_integration/tools.py` | 12 tools for agents (ingestion, retrieval, synthesis, utility) | ✅ Active |
| `src/crewai_integration/agents.py` | 4 agents (Ingestion, Retrieval, Synthesis, Supervisor) | ✅ Active |
| `src/crewai_integration/tasks.py` | Task definitions for agents | ✅ Active |
| `src/crewai_integration/crew.py` | Main Crew orchestrator class | ✅ Active |

### 📄 Document Ingestion (src/ingestion/)

| File | Purpose | Status |
|------|---------|--------|
| `src/ingestion/Reader_agent.py` | Reads documents (PDF, DOCX, TXT, MD) | ✅ Active (used by tools) |
| `src/ingestion/Chunker_agent.py` | Chunks text with configurable size & overlap | ✅ Active (used by tools) |
| `src/ingestion/pdf_reader.py` | PDF parsing utility | ✅ Active |
| `src/ingestion/docx_reader.py` | DOCX parsing utility | ✅ Active |
| `src/ingestion/txt_reader.py` | TXT parsing utility | ✅ Active |
| `src/ingestion/md_reader.py` | Markdown parsing utility | ✅ Active |
| `src/ingestion/Why.md` | Documentation for ingestion module | 📖 Reference |

### 🧠 Embeddings (src/embeddings/)

| File | Purpose | Status |
|------|---------|--------|
| `src/embeddings/Embedding_agent.py` | 768-dim embeddings via Ollama (nomic-embed-text) | ✅ Active (used by tools) |
| `src/embeddings/why.md` | Documentation for embeddings module | 📖 Reference |

### 🔍 Retrieval (src/retrevial/)

| File | Purpose | Status |
|------|---------|--------|
| `src/retrevial/Retrieval.py` | Semantic search in Weaviate | ✅ Active (used by tools) |
| `src/retrevial/why.md` | Documentation for retrieval module | 📖 Reference |

### 💡 Reasoning & Synthesis (src/reasoning/)

| File | Purpose | Status |
|------|---------|--------|
| `src/reasoning/answerer.py` | LLM-based answer synthesis via Ollama | ✅ Active (used by tools) |

### 🗄️ Vector Database (src/vectorStore/)

| File | Purpose | Status |
|------|---------|--------|
| `src/vectorStore/weaviat_client.py` | Weaviate v4 client wrapper (CRUD + search) | ✅ Active (core dependency) |
| `src/vectorStore/ingestor.py` | Orchestrates embedding & storage | ✅ Active (used by tools) |

---

## 🧪 Test Suite (tests/)

| File | Purpose | Status |
|------|---------|--------|
| `tests/crewai_test.py` | CrewAI agents, tasks, crew tests (10+ tests) | ✅ Active |
| `tests/weaviate_client_test.py` | Weaviate client tests (15 tests) | ✅ Passing |
| `tests/answerer_test.py` | Answer synthesis tests (14 tests) | ✅ Passing |
| `tests/retrievial_test.py` | Retrieval/search tests | ✅ Ready |
| `tests/chunker_test.py` | Text chunking tests | ✅ Ready |
| `tests/embedding_test.py` | Embedding generation tests | ✅ Ready |
| `tests/reader_agent_test.py` | Document reading tests | ✅ Ready |
| `tests/data/sample_doc.txt` | Test document sample | 📄 Test data |
| `tests/data/text_for_chunking.txt` | Sample text for chunking tests | 📄 Test data |

---

## ⚙️ Configuration Files

| File | Purpose | Location |
|------|---------|----------|
| `requirements.txt` | Python package dependencies | Root |
| `pytest.ini` | Pytest configuration (integration marks) | Root |
| `docker-compose.yaml` | Weaviate containerization | Root |
| `config/setting.yaml` | Project settings | config/ |
| `config/agents_config.yaml` | Agent configurations | config/ |

---

## 📚 Documentation Files

| File | Purpose | Location |
|------|---------|----------|
| `README.md` | Project overview, installation, usage | Root |
| `Architecture.md` | Technical architecture, design decisions | Root |
| `Plan/plan.md` | Project planning & roadmap | Plan/ |
| `src/ingestion/Why.md` | Ingestion module rationale | src/ingestion/ |
| `src/embeddings/why.md` | Embeddings module rationale | src/embeddings/ |
| `src/retrevial/why.md` | Retrieval module rationale | src/retrevial/ |
| `Docs/PDF/stackeasy_rag_weekend_challenge.pdf` | Weekend challenge document | Docs/PDF/ |

---

## 🔧 Key Dependencies

### Core Stack
- **CrewAI 0.30.0** - Agent orchestration framework
- **Weaviate 1.34.2** - Vector database (self-provided 768-dim vectors)
- **Ollama** - Local LLM (llama3.2) + embeddings (nomic-embed-text)

### Supporting Libraries
- **LiteLLM 1.80.7** - Fallback LLM compatibility layer
- **pypdf** - PDF parsing
- **python-docx** - DOCX parsing
- **requests** - HTTP communication
- **pyyaml** - Configuration management
- **pytest** - Testing framework

### Protocol Compatibility
- **protobuf 4.25.8** - Protocol buffer support (compatible with Weaviate)
- **grpcio 1.64.3** - gRPC support (compatible with protobuf)

---

## 📊 Data Flow Architecture

```
Documents (PDF/DOCX/TXT/MD)
    ↓
Reader_agent → Extract text + metadata
    ↓
Chunker_agent → Split text with overlap (300 words, 50-word overlap)
    ↓
Embedding_agent → Generate 768-dim embeddings (nomic-embed-text via Ollama)
    ↓
weaviat_client → Store in Weaviate vector DB
    ↓
[Retrieval]
    ↓
Query → Retrieval.py → Semantic search in Weaviate
    ↓
Top-k results → answerer.py → LLM synthesis via Ollama
    ↓
Answer with citations
```

---

## 🤖 Agent-Tool Mapping

### IngestionAgent
- Tools: read_document, chunk_text, compute_embeddings_tool, store_in_weaviate
- Files used: Reader_agent, Chunker_agent, Embedding_agent, ingestor, weaviat_client

### RetrievalAgent
- Tools: search_documents
- Files used: Retrieval.py, weaviat_client

### AnswerSynthesisAgent
- Tools: format_context, call_ollama_llm, generate_answer
- Files used: answerer.py

### SupervisorAgent (optional)
- Tools: get_weaviate_stats, reset_weaviate
- Files used: weaviat_client

---

## ✅ File Status Legend

| Symbol | Meaning |
|--------|---------|
| ✅ Active | Currently used in production |
| 🔄 WIP | Work in progress |
| 📖 Reference | Documentation/reference only |
| 📄 Test data | Test fixtures |
| ⚠️ Deprecated | No longer used |

---

## 📈 Total File Count

- **Python files**: 20+
- **Test files**: 8
- **Configuration files**: 4
- **Documentation files**: 8
- **Total active files**: ~40

---

## 🎯 Next Steps

- [x] Clean project structure
- [x] Implement CrewAI integration
- [x] Create main.py with CLI
- [ ] Update Architecture.md with CrewAI details
- [ ] Run full pipeline test
- [ ] Document workflows

---

**Last Updated**: December 4, 2025  
**Version**: v0.2-crewai  
**Status**: ✅ Ready for testing
