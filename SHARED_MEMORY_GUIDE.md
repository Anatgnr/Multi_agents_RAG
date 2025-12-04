# Shared Memory System for Multi-Agent StackEasy

## Overview

The StackEasy RAG system now includes a **Shared Memory** system that enables intelligent inter-agent communication and context sharing during multi-agent workflows.

## Architecture

### Shared Memory Components

```
Shared Memory (Singleton)
├── Query Context
│   └── User question + search parameters
├── Retrieved Documents
│   └── Results from retrieval agent
├── Final Answer
│   └── Synthesized response
├── Intermediate Results
│   └── Step-by-step agent outputs
├── Workflow History
│   └── Complete execution trace
└── Statistics
    └── Memory usage metrics
```

### Multi-Agent Communication Flow

```
User Query
    ↓
[SharedMemory.store_query()]
    ↓
Retrieval Agent
├─ Read query from memory: [SharedMemory.get_query()]
├─ Execute search_documents()
└─ Store results: [SharedMemory.store_documents()]
    ↓
Synthesis Agent
├─ Read documents from memory: [SharedMemory.get_documents()]
├─ Read query from memory: [SharedMemory.get_query()]
├─ Generate answer: Mistral LLM
└─ Store answer: [SharedMemory.store_answer()]
    ↓
Final Answer
```

## Core Classes

### SharedMemory

Main class providing memory management for all agents.

**Key Methods:**

```python
# Storage Operations
store(key: str, value: Any, agent: str, category: str)
retrieve(key: str) -> Optional[Any]
exists(key: str) -> bool
delete(key: str) -> bool
clear() -> None

# Specialized Storage
store_query(query: str, top_k: int)
get_query() -> Optional[Dict]

store_documents(documents: List[Dict], agent: str)
get_documents() -> Optional[List[Dict]]

store_answer(answer: str, agent: str, sources: List[int])
get_answer() -> Optional[str]

# Workflow Tracking
record_agent_action(agent: str, action: str, details: Dict)
get_workflow_history() -> List[Dict]
get_agent_history(agent: str) -> List[Dict]

# Context Building
build_retrieval_context() -> str
build_synthesis_context() -> str

# Statistics
get_stats() -> Dict[str, Any]
print_stats() -> None
```

## Memory Tools

Memory-enhanced tools for inter-agent communication.

### Query Tools

```python
@tool("Store User Query in Memory")
store_query_in_memory(query: str, top_k: int = 5)

@tool("Get User Query from Memory")
get_query_from_memory() -> str
```

### Document Tools

```python
@tool("Store Retrieved Documents in Memory")
store_documents_in_memory(documents: List[Dict], retrieval_agent: str)

@tool("Retrieve Documents from Memory")
get_documents_from_memory() -> str
```

### Answer Tools

```python
@tool("Store Final Answer in Memory")
store_answer_in_memory(answer: str, sources: List[int] = None)

@tool("Get Final Answer from Memory")
get_answer_from_memory() -> str
```

### Management Tools

```python
@tool("Get Memory Status")
get_memory_status() -> str

@tool("Clear Memory")
clear_shared_memory() -> str

@tool("Get Workflow History")
get_workflow_history() -> str
```

## Usage in Code

### Initialization

```python
from src.crewai_integration.shared_memory import get_shared_memory

# Get singleton instance
memory = get_shared_memory()

# Clear memory for new query
memory.clear()
```

### Storing Query

```python
from src.crewai_integration.crew import create_rag_crew

crew = create_rag_crew()

# Answer question with shared memory enabled
result = crew.answer_question(
    query="Qu'est-ce que StackEasy?",
    top_k=5,
    use_shared_memory=True  # Enable shared memory
)
```

### In Agents

```python
from src.crewai_integration.shared_memory import get_shared_memory

# In retrieval agent
memory = get_shared_memory()
query = memory.get_query()  # Get user question
documents = search(query['query'])
memory.store_documents(documents)  # Store for synthesis agent

# In synthesis agent
memory = get_shared_memory()
documents = memory.get_documents()  # Get previously retrieved docs
query = memory.get_query()
answer = synthesize(query, documents)
memory.store_answer(answer)
```

## Memory Categories

Memory entries are organized by category:

| Category | Purpose | Keys |
|----------|---------|------|
| `query` | User questions and parameters | `user_query` |
| `documents` | Retrieved documents | `retrieved_documents` |
| `results` | Final answers and outputs | `final_answer` |
| `intermediate` | Step-by-step results | `intermediate_*` |
| `general` | Miscellaneous data | Various |

## Workflow History

All agent actions are tracked in a history log:

```python
memory.record_agent_action(
    agent="Retrieval Agent",
    action="Documents retrieved from Weaviate",
    details={"count": 5, "query": "StackEasy"}
)

# Get complete history
history = memory.get_workflow_history()
# [
#   {
#     "timestamp": "2024-12-04T18:00:00.000000",
#     "agent": "Retrieval Agent",
#     "action": "Documents retrieved from Weaviate",
#     "details": {"count": 5, "query": "StackEasy"}
#   }
# ]
```

## Context Building for Agents

### Retrieval Agent Context

```python
context = memory.build_retrieval_context()
# Returns:
# "Contexte de Récupération:
# Requête utilisateur: Qu'est-ce que StackEasy?
# Nombre de documents attendus: 5"
```

### Synthesis Agent Context

```python
context = memory.build_synthesis_context()
# Returns:
# "Requête utilisateur: Qu'est-ce que StackEasy?
# 
# Documents récupérés (5 total):
# [Document 0]
# Source: guide.pdf
# Page: 2
# Contenu: StackEasy est un système RAG multi-agent..."
```

## Thread Safety

The SharedMemory class uses thread locks for safe concurrent access:

```python
# Thread-safe operations
with memory.lock:
    memory.store("key", "value")
    value = memory.retrieve("key")
```

## Singleton Pattern

SharedMemory uses a singleton pattern to ensure a single instance across the application:

```python
from src.crewai_integration.shared_memory import get_shared_memory, reset_shared_memory

# Get shared instance
memory1 = get_shared_memory()
memory2 = get_shared_memory()

assert memory1 is memory2  # True - same instance

# Reset for new session
reset_shared_memory()
memory3 = get_shared_memory()
assert memory1 is not memory3  # True - new instance
```

## Statistics and Monitoring

### Memory Statistics

```python
memory = get_shared_memory()
stats = memory.get_stats()

# Returns:
# {
#   "total_keys": 3,
#   "categories": {"query": 1, "documents": 1, "results": 1},
#   "total_history_events": 15,
#   "keys": ["user_query", "retrieved_documents", "final_answer"]
# }
```

### Print Statistics

```python
memory.print_stats()

# Output:
# ==================================================
# 🧠 Shared Memory Statistics
# ==================================================
# Total Keys: 3
# By Category: {'query': 1, 'documents': 1, 'results': 1}
# History Events: 15
# Keys: user_query, retrieved_documents, final_answer
# ==================================================
```

## Benefits

### 1. **Better Agent Coordination**
- Agents access shared context directly
- No need to re-process information
- Consistent data across workflow

### 2. **Improved Answer Quality**
- Synthesis agent has full document context
- Better citations and references
- More accurate answers

### 3. **Reduced Overhead**
- Avoid duplicate searches
- Single pass through Weaviate
- Efficient resource usage

### 4. **Complete Traceability**
- Full workflow history
- Agent action tracking
- Debugging and optimization

### 5. **Scalability**
- Foundation for multi-turn conversations
- Support for long-running workflows
- Easy to extend with new agent types

## Example: Complete Workflow with Shared Memory

```python
from src.crewai_integration.crew import create_rag_crew
from src.crewai_integration.shared_memory import get_shared_memory

# Create crew
crew = create_rag_crew(process="hierarchical", verbose=True)

# Query with shared memory
result = crew.answer_question(
    query="Quels sont les bénéfices de StackEasy?",
    top_k=5,
    use_shared_memory=True
)

# Access memory
memory = get_shared_memory()

# Get statistics
print("📊 Memory Statistics:")
memory.print_stats()

# Get workflow history
print("\n📋 Workflow History:")
history = memory.get_workflow_history()
for event in history:
    print(f"[{event['agent']}] {event['action']}")

# Get answer
answer = memory.get_answer()
print(f"\n✅ Final Answer:\n{answer}")
```

## Configuration

### Enable/Disable Shared Memory

```python
# Enable shared memory (default)
result = crew.answer_question(query, use_shared_memory=True)

# Disable shared memory (fallback mode)
result = crew.answer_question(query, use_shared_memory=False)
```

### Custom Memory Operations

```python
memory = get_shared_memory()

# Store custom data
memory.store("custom_key", "custom_value", agent="MyAgent", category="custom")

# Retrieve custom data
value = memory.retrieve("custom_key")

# Record custom action
memory.record_agent_action(
    agent="MyAgent",
    action="Custom action performed",
    details={"custom_field": "custom_data"}
)
```

## Performance

- **Memory Access**: O(1) - Dictionary-based storage
- **Thread Safety**: Lock-based synchronization
- **History Overhead**: Linear growth with workflow length
- **Typical Workflow**: ~10-20 history events

## Future Enhancements

Possible extensions to the shared memory system:

1. **Persistent Memory**
   - Save memory to disk between sessions
   - Redis backend for distributed systems

2. **Memory Compression**
   - Summarize old history entries
   - Archive less relevant data

3. **Multi-Turn Conversations**
   - Maintain context across multiple queries
   - Remember previous answers and documents

4. **Advanced Analytics**
   - Performance metrics
   - Agent efficiency tracking
   - Query/answer quality scoring

5. **Memory Policies**
   - TTL (Time To Live) for entries
   - Size limits and cleanup
   - LRU (Least Recently Used) eviction

---

**Status**: ✅ Implemented and ready for production
**Version**: 1.0
**Last Updated**: 2024-12-04
