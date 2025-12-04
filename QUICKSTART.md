# 🚀 StackEasy RAG - How to Run the Web Interface

## Option 1: Windows (Easiest) ⭐

### Double-click to start:
```
run_app.bat
```

**What happens:**
1. Checks if environment is set up ✓
2. Launches Streamlit server
3. Opens browser at http://localhost:8501

**To stop:** Press `Ctrl+C` in the terminal window

---

## Option 2: Manual Command

### For any OS:
```bash
conda activate StackEasy_env
python run_app.py
```

### On Linux/Mac:
```bash
bash run_app.sh
```

---

## Prerequisites

Make sure these services are running **BEFORE** launching the app:

### 1. Weaviate (Vector Database)
```bash
docker-compose up -d
```

Check: `docker ps` should show weaviate container

### 2. Ollama (LLM & Embeddings)
```bash
ollama serve
```

In another terminal, download models:
```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

---

## Troubleshooting

### Q: "Port 8501 already in use"
**A:** Another Streamlit instance is running. Kill it:
```bash
# Windows
netstat -ano | findstr :8501
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8501
kill -9 <PID>
```

### Q: App starts but can't upload files
**A:** Weaviate is not running. Run:
```bash
docker-compose up -d
```

### Q: App closes immediately on Windows
**A:** The batch file is fixed. Try again, or use manual command:
```bash
python run_app.py
```

### Q: "No module named streamlit"
**A:** Install it:
```bash
conda run -n StackEasy_env pip install streamlit
```

---

## Web Interface Overview

Once launched, you'll see 3 tabs:

### 📤 Upload Documents
- Drag & drop PDF, DOCX, TXT, MD files
- Configure chunk size & overlap
- Batch process multiple documents

### 💬 Chat
- Ask questions about your documents
- Get real-time answers
- See conversation history

### 📊 Statistics
- View number of stored chunks
- Monitor database status
- Reset database if needed

---

## Default Settings

| Setting | Value |
|---------|-------|
| **URL** | http://localhost:8501 |
| **Port** | 8501 |
| **Host** | localhost |
| **Max upload** | 500 MB |
| **Chunk size** | 300 words (configurable) |
| **Embedding dim** | 768 |

---

## Next Steps

1. ✅ Services running (Weaviate, Ollama)
2. ✅ Launch app (`run_app.bat` or `python run_app.py`)
3. ✅ Open browser at http://localhost:8501
4. ✅ Upload a document
5. ✅ Ask a question in the Chat tab
6. ✅ Check Statistics tab

---

**Enjoy using StackEasy RAG!** 🎉

For detailed guide, see [WEBAPP_GUIDE.md](WEBAPP_GUIDE.md)
