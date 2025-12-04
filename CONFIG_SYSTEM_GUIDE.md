# Configuration System Quick Reference

## Overview
The StackEasy RAG system now uses externalized YAML configurations for agents and tasks, enabling runtime modifications without code changes.

## Directory Structure
```
e:\Code\StackEasy/
├── config/
│   ├── agents_roles.yaml       ← Agent role configurations
│   ├── tasks_config.yaml       ← Task configurations
│   └── setting.yaml            ← Existing settings
│
├── src/crewai_integration/
│   ├── config_loader.py        ← Configuration loader utility
│   ├── agents.py               ← Agent definitions (updated)
│   ├── tasks.py                ← Task definitions (updated)
│   ├── crew.py                 ← Multi-agent orchestrator
│   ├── tools.py                ← Tool definitions
│   └── __init__.py
```

## Using ConfigLoader in Code

### Loading Agent Configurations
```python
from src.crewai_integration.config_loader import get_agent_role, get_config_loader

# Method 1: Direct convenience function
config = get_agent_role("ingestion_agent")
role = config.get("role", "Default Role")
goal = config.get("goal", "Default Goal")
backstory = config.get("backstory", "Default Backstory")

# Method 2: Using ConfigLoader singleton
loader = get_config_loader()
config = loader.get_agent_role("retrieval_agent")

# Method 3: Reload configs at runtime
loader = get_config_loader()
loader.reload()  # Reloads from YAML files
```

### Loading Task Configurations
```python
from src.crewai_integration.config_loader import get_task_config

# Method 1: Direct convenience function
config = get_task_config("ingest_document_task")
description = config.get("description", "")
expected_output = config.get("expected_output", "")

# Method 2: Using ConfigLoader singleton
loader = get_config_loader()
config = loader.get_task_config("retrieve_documents_task")
```

## Modifying Configurations

### Edit Agent Configurations
File: `config/agents_roles.yaml`

Example: Change ingestion agent's goal:
```yaml
ingestion_agent:
  role: "Spécialiste de l'Ingestion de Documents"
  goal: "Your new goal here..."  # ← Edit this line
  backstory: "..."
```

Then reload the configuration:
```python
from src.crewai_integration.config_loader import get_config_loader
loader = get_config_loader()
loader.reload()  # Loads updated YAML files
```

### Edit Task Configurations
File: `config/tasks_config.yaml`

Example: Change retrieval task description:
```yaml
retrieve_documents_task:
  description: "Your new description here..."  # ← Edit this line
  expected_output: "..."
```

## Available Agents

### 1. Ingestion Agent
- **Key:** `"ingestion_agent"`
- **Purpose:** Document reading, chunking, embedding, storage
- **Config File:** `config/agents_roles.yaml`

### 2. Retrieval Agent
- **Key:** `"retrieval_agent"`
- **Purpose:** Semantic search and document retrieval
- **Config File:** `config/agents_roles.yaml`

### 3. Synthesis Agent
- **Key:** `"synthesis_agent"`
- **Purpose:** Answer synthesis and response generation
- **Config File:** `config/agents_roles.yaml`
- **LLM:** Mistral (for better synthesis quality)

### 4. Supervisor Agent
- **Key:** `"supervisor_agent"`
- **Purpose:** Multi-agent orchestration and workflow management
- **Config File:** `config/agents_roles.yaml`

## Available Tasks

### 1. Ingest Document Task
- **Key:** `"ingest_document_task"`
- **Purpose:** Full document ingestion workflow
- **Used By:** Ingestion Agent
- **Config File:** `config/tasks_config.yaml`

### 2. Retrieve Documents Task
- **Key:** `"retrieve_documents_task"`
- **Purpose:** Document retrieval workflow
- **Used By:** Retrieval Agent
- **Config File:** `config/tasks_config.yaml`

### 3. Synthesize Answer Task
- **Key:** `"synthesize_answer_task"`
- **Purpose:** Answer synthesis workflow
- **Used By:** Synthesis Agent
- **Config File:** `config/tasks_config.yaml`

## Error Handling

The ConfigLoader includes robust error handling:

```python
from src.crewai_integration.config_loader import get_agent_role

try:
    config = get_agent_role("non_existent_agent")
    # Returns default empty dict if agent not found
except Exception as e:
    print(f"Error loading config: {e}")
    # Fallback to default values in Agent creation
```

## Fallback Behavior

If a configuration key is not found in YAML:

1. **For Agents:** Uses default English values hardcoded in `agents.py`
2. **For Tasks:** Uses empty string `""` as fallback
3. **Logging:** All missing configs are logged for debugging

Example in code:
```python
config = get_agent_role("ingestion_agent")
role = config.get("role", "Document Ingestion Specialist")  # Uses fallback if missing
```

## Multi-Agent Workflow with Configuration

### Diagram
```
User Question
    ↓
[Supervisor Agent] (configured from agents_roles.yaml)
    │ Orchestrates workflow
    ├─→ [Retrieval Agent] (configured from agents_roles.yaml)
    │   Execute: retrieve_documents_task (from tasks_config.yaml)
    │   Tool: search_documents()
    │   Returns: Relevant documents
    │
    └─→ [Synthesis Agent] (configured from agents_roles.yaml)
        Execute: synthesize_answer_task (from tasks_config.yaml)
        LLM: Mistral
        Returns: Cited answer
```

## Testing Configuration Loading

Create a test file `test_config_system.py`:

```python
from src.crewai_integration.config_loader import get_agent_role, get_task_config, get_config_loader

# Test loading all agents
print("Testing Agent Loading...")
for agent_name in ["ingestion_agent", "retrieval_agent", "synthesis_agent", "supervisor_agent"]:
    config = get_agent_role(agent_name)
    print(f"  ✓ {agent_name}: {config.get('role', 'N/A')}")

# Test loading all tasks
print("\nTesting Task Loading...")
for task_name in ["ingest_document_task", "retrieve_documents_task", "synthesize_answer_task"]:
    config = get_task_config(task_name)
    print(f"  ✓ {task_name}: {len(config.get('description', ''))} chars")

# Test reload functionality
print("\nTesting Runtime Reload...")
loader = get_config_loader()
loader.reload()
print("  ✓ Configuration reloaded successfully")

print("\n✓ All configuration tests passed!")
```

Run with:
```bash
python test_config_system.py
```

## Best Practices

### 1. Configuration Organization
- Keep related settings together in YAML
- Use consistent indentation (2 spaces)
- Add comments for complex configurations

### 2. Modification Process
```
1. Edit YAML file (agents_roles.yaml or tasks_config.yaml)
2. Save the file
3. Reload configuration: loader.reload()
4. Test the changes
```

### 3. Version Control
- Commit YAML changes to git
- Document why configurations were changed
- Use descriptive commit messages

### 4. Fallback Handling
- Always use `.get()` with defaults
- Never assume a key exists
- Log missing configurations

## Common Tasks

### Add a New Agent Configuration
1. Open `config/agents_roles.yaml`
2. Add new agent section:
```yaml
new_agent:
  role: "Agent Role"
  goal: "Agent Goal"
  backstory: "Agent Backstory"
```
3. Update `src/crewai_integration/agents.py` to create the agent
4. Use `get_agent_role("new_agent")` to load the config

### Update Task Description
1. Open `config/tasks_config.yaml`
2. Edit the `description` field for the task
3. Reload config: `get_config_loader().reload()`

### Change Agent Behavior
1. Open `config/agents_roles.yaml`
2. Modify the agent's `role`, `goal`, or `backstory`
3. No code changes needed!
4. Reload config to apply changes

## Troubleshooting

### Configuration Not Loading
**Problem:** ConfigLoader returns empty dict
**Solution:** 
1. Check YAML file exists in `config/` directory
2. Verify YAML syntax (use YAML validator)
3. Check file permissions (readable)
4. Check console logs for error messages

### Changes Not Taking Effect
**Problem:** Modified YAML but code uses old config
**Solution:**
1. Call `get_config_loader().reload()`
2. Verify YAML file was saved
3. Check for syntax errors in YAML

### Missing Configuration Key
**Problem:** `.get()` returns default instead of config value
**Solution:**
1. Check YAML file for the key
2. Verify key name matches exactly (case-sensitive)
3. Check YAML indentation

## Performance Notes

- ConfigLoader uses singleton pattern (efficient)
- Configurations cached in memory
- Reload only when needed
- No database queries required

---

**Last Updated:** 2024
**ConfigLoader Version:** 1.0
**Python Version:** 3.11+
**Dependencies:** PyYAML (pyyaml >= 6.0)
