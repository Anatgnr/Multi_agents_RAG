# StackEasy Examples

This directory contains practical examples demonstrating various features of the StackEasy RAG system.

## Examples

### 1. Shared Memory Examples (`shared_memory_examples.py`)

Comprehensive demonstrations of the shared memory system for multi-agent workflows.

**What it covers:**
- Basic memory operations (store/retrieve)
- Document storage and retrieval
- Workflow history tracking
- Context building for agents
- Memory statistics and monitoring
- Singleton pattern usage
- Complete multi-agent workflow simulation

**Run the examples:**
```bash
cd e:\Code\StackEasy
conda run -n StackEasy_env python examples/shared_memory_examples.py
```

**Example outputs include:**
- Memory statistics (total keys, categories, history)
- Workflow timeline with agent actions
- Context strings for retrieval and synthesis agents
- Complete simulated multi-agent workflow

**Key Learning Points:**
1. How to access shared memory as a singleton
2. Storing and retrieving context between agents
3. Tracking workflow history
4. Building agent-specific context from memory
5. Monitoring memory usage

---

## Running Examples

### Prerequisites
```bash
# Activate StackEasy environment
conda activate StackEasy_env

# Ensure dependencies are installed
pip install -r requirements.txt
```

### Basic Usage
```bash
# From StackEasy root directory
cd e:\Code\StackEasy
python examples/shared_memory_examples.py
```

### Expected Output
```
============================================================
🧠 StackEasy Shared Memory Examples
============================================================

============================================================
Example 1: Basic Shared Memory Operations
============================================================

📝 Storing user query...
📖 Retrieving query...
   Query: Qu'est-ce que StackEasy?
   Top-K: 5

📊 Memory Statistics:
==================================================
🧠 Shared Memory Statistics
==================================================
Total Keys: 1
By Category: {'query': 1}
History Events: 0
Keys: user_query
==================================================

...

✅ All examples completed successfully!
```

---

## Using Examples in Your Code

### Import Shared Memory
```python
from src.crewai_integration.shared_memory import get_shared_memory

# Get singleton instance
memory = get_shared_memory()

# Use it!
memory.store_query("Your question?", top_k=5)
```

### With Full RAG Workflow
```python
from src.crewai_integration.crew import create_rag_crew

# Create crew
crew = create_rag_crew(process="hierarchical")

# Query with shared memory enabled
result = crew.answer_question(
    query="Qu'est-ce que StackEasy?",
    top_k=5,
    use_shared_memory=True  # Enable shared memory
)

# Access memory results
from src.crewai_integration.shared_memory import get_shared_memory
memory = get_shared_memory()
print(memory.get_answer())
```

---

## Shared Memory Features Demonstrated

### 1. **Basic Operations**
```python
memory.store("key", "value", agent="MyAgent")
value = memory.retrieve("key")
memory.delete("key")
memory.clear()
```

### 2. **Query Management**
```python
memory.store_query("Question?", top_k=5)
query = memory.get_query()
print(query['query'], query['top_k'])
```

### 3. **Document Management**
```python
documents = [{"text": "...", "source": "file.pdf", "page": 1}]
memory.store_documents(documents)
docs = memory.get_documents()
```

### 4. **Answer Management**
```python
memory.store_answer("This is the answer", sources=[0, 1])
answer = memory.get_answer()
```

### 5. **Workflow Tracking**
```python
memory.record_agent_action("Agent1", "Did something", {"detail": "value"})
history = memory.get_workflow_history()
agent_history = memory.get_agent_history("Agent1")
```

### 6. **Context Building**
```python
context = memory.build_retrieval_context()
context = memory.build_synthesis_context()
```

### 7. **Statistics**
```python
stats = memory.get_stats()
memory.print_stats()
```

---

## Integration with Web App

When using the web app (`app.py`), shared memory is automatically enabled:

1. **Upload Tab** - Ingest documents
2. **Chat Tab** - Ask questions (uses shared memory)
   - Query stored in memory
   - Documents retrieved and stored
   - Answer synthesized and stored
   - All history tracked
3. **Documents Tab** - Browse ingested documents
4. **Statistics Tab** - View memory usage

---

## Advanced Usage

### Custom Memory Operations
```python
memory = get_shared_memory()

# Store custom data
memory.store(
    key="custom_analysis",
    value={"insights": "..."},
    agent="CustomAgent",
    category="analysis"
)

# Record custom action
memory.record_agent_action(
    agent="CustomAgent",
    action="Analysis complete",
    details={"insights_count": 5}
)
```

### Accessing Agent-Specific History
```python
memory = get_shared_memory()

# Get actions by specific agent
retrieval_actions = memory.get_agent_history("Retrieval Agent")
synthesis_actions = memory.get_agent_history("Synthesis Agent")

# Process history
for action in retrieval_actions:
    print(f"[{action['timestamp']}] {action['action']}")
```

### Memory Statistics
```python
memory = get_shared_memory()

stats = memory.get_stats()
print(f"Total stored items: {stats['total_keys']}")
print(f"By category: {stats['categories']}")
print(f"Workflow events: {stats['total_history_events']}")

# Or print formatted
memory.print_stats()
```

---

## Troubleshooting

### Memory Not Persisting Between Queries
- **Solution:** Memory clears at the start of each query
- This is intentional to avoid cross-query contamination
- Use `reset_shared_memory()` to manually reset if needed

### Memory Growing Too Large
- **Solution:** Clear memory with `memory.clear()` between sessions
- History is kept for debugging; can be cleared with `memory.clear()`

### Thread Safety Issues
- **Solution:** SharedMemory uses locks internally
- Safe for multi-threaded access
- No additional locking needed in user code

---

## File Structure

```
examples/
├── shared_memory_examples.py    # All shared memory examples
└── README.md                    # This file
```

---

## Related Documentation

- **[SHARED_MEMORY_GUIDE.md](../SHARED_MEMORY_GUIDE.md)** - Complete API reference
- **[SHARED_MEMORY_IMPLEMENTATION.md](../SHARED_MEMORY_IMPLEMENTATION.md)** - Implementation details
- **[Architecture.md](../Architecture.md)** - System architecture overview

---

## Contributing

When adding new examples:
1. Follow the existing structure (header comments, clear sections)
2. Add docstrings explaining what the example demonstrates
3. Include output examples in comments
4. Update this README with the new example

---

## Support

For issues or questions about the examples:
1. Check the documentation files above
2. Review the example code comments
3. Refer to the StackEasy architecture guide

---

**Last Updated:** 2024-12-04
**Version:** 1.0
**Status:** ✅ Ready for use
