# 🚀 StackEasy RAG - Quick Start

## Launch Options

### Option 1: Windows Batch (Easiest) ⭐
```batch
run_app.bat
```

### Option 2: Shell Script (Linux/Mac)
```bash
bash run_app.sh
```

### Option 3: Manual Launch
```bash
conda activate StackEasy_env
python run_app.py
```

## What Happens

1. ✅ Checks if `StackEasy_env` conda environment exists
2. 🚀 Starts Streamlit development server
3. 🌐 Automatically opens browser at `http://localhost:8501`
4. 💻 Web interface ready for use

## Browser Access

If browser doesn't open automatically, manually visit:
```
http://localhost:8501
```

## Stop the Server

Press `Ctrl+C` in the terminal window

## Features

### 📤 Upload Documents
- Support: PDF, DOCX, TXT, MD
- Configure chunk size & overlap
- Batch upload multiple files

### 💬 Chat with Documents
- Ask questions about your documents
- Real-time responses via Ollama LLM
- Conversation history

### 📊 Statistics
- View vector database stats
- Monitor stored chunks
- Reset database option

## Requirements

Before launching, ensure:
- ✅ Docker running (for Weaviate): `docker-compose up -d`
- ✅ Ollama running: `ollama serve` (in another terminal)
- ✅ Models available: `ollama pull llama3.2 nomic-embed-text`
- ✅ Python environment: `conda activate StackEasy_env`

## Troubleshooting

**"Port 8501 already in use"**
```bash
# Find and kill the process
netstat -ano | findstr :8501
taskkill /PID <PID> /F
```

**"Streamlit not found"**
```bash
conda run -n StackEasy_env pip install streamlit
```

**"Connection to Weaviate failed"**
```bash
docker-compose up -d  # Restart Docker services
docker logs weaviate   # Check logs
```

---

For detailed documentation, see [WEBAPP_GUIDE.md](WEBAPP_GUIDE.md)
