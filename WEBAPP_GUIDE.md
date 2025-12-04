# StackEasy RAG - Web Interface Guide

## 🌐 Overview

StackEasy provides a modern, user-friendly web interface built with **Streamlit** that allows you to:

- 📤 **Upload documents** without technical knowledge
- 💬 **Chat with your documents** using natural language
- 📊 **Monitor database statistics** in real-time

## 🚀 Getting Started

### Quick Start

**Windows**:
```batch
run_app.bat
```

**Linux/Mac**:
```bash
bash run_app.sh
```

**Manual**:
```bash
conda activate StackEasy_env
python run_app.py
```

The interface will automatically open at `http://localhost:8501`

---

## 📱 User Interface

### Tab 1: 📤 Upload Documents

Upload documents to ingest into your RAG system.

#### Supported Formats
- 📄 **PDF** - Portable Document Format
- 📘 **DOCX** - Microsoft Word documents
- 📝 **TXT** - Plain text files
- 📋 **MD** - Markdown files

#### Features

**File Upload**
- Drag & drop multiple files
- Or click to select files manually
- See file names, types, and sizes before processing

**Advanced Options** (Expandable)
- **Chunk size** : Words per chunk (100-1000, default 300)
- **Chunk overlap** : Word overlap between chunks (0-200, default 50)
- **Reset before ingestion** : Clear Weaviate before processing

**Processing**
- Click "🚀 Ingest Documents" to start
- Watch progress bars for each file
- View detailed results with success/failure status

#### Example Workflow

1. Drop 3 PDF files onto the upload area
2. Set chunk size to 250 words
3. Set overlap to 40 words
4. Click "🚀 Ingest Documents"
5. Wait for processing (status updates in real-time)
6. See success metrics: Total, Successful, Failed, Success Rate

---

### Tab 2: 💬 Chat

Interact with your documents using natural language.

#### Features

**Database Status**
- See how many chunks are currently stored
- Refresh button to update stats

**Chat Parameters**
- **top-k slider** : Number of documents to retrieve (1-20, default 5)
  - Lower (1-3): More focused, specific answers
  - Higher (10-20): More comprehensive, broader answers

**Chat Interface**
- **User messages** : Your questions in blue
- **Assistant messages** : AI responses in green
- **Conversation history** : Maintained during session
- **Live typing** : See responses as they're generated

#### Example Conversation

```
User: What is the main topic of the documents?
Assistant: The documents primarily discuss... [synthesized answer]

User: Can you provide specific examples?
Assistant: Based on the documents, here are key examples... [cited chunks]

User: How does this relate to X?
Assistant: According to the documents, the relationship is... [contextual answer]
```

#### Tips for Better Answers

- **Be specific** : Instead of "tell me everything", ask "what are the key statistics?"
- **Ask follow-ups** : Build on previous answers
- **Adjust top-k** : Increase for more thorough searches, decrease for focused answers
- **Provide context** : Reference previous answers in new questions

---

### Tab 3: 📊 Statistics

Monitor your vector database.

#### Key Metrics
- **Total Chunks** : Number of document segments stored
- **Embedding Dimension** : 768 (nomic-embed-text standard)
- **Vector DB** : Weaviate v1.34.2

#### Database Information

**Collection: DocumentChunk**
Properties stored for each chunk:
- `text` : The actual text content
- `source` : Source document filename
- `page` : Page number (if applicable)
- `chunk_id` : Unique identifier (UUID)
- `chunk_index` : Sequential index in document
- `start_token` : Starting token position
- `end_token` : Ending token position

**Storage Configuration**
- **Embedding Model** : nomic-embed-text (768 dims)
- **Index Type** : HNSW (Hierarchical Navigable Small World)
- **Storage** : Local Weaviate instance

#### Management

**Reset Database** (⚠️ Danger Zone)
- Permanently clears all chunks from Weaviate
- Use before uploading a new dataset
- Cannot be undone!

---

## 🎯 Typical Workflows

### Workflow 1: Single Document Ingestion

1. **Upload** : Add a PDF to the Upload tab
2. **Process** : Click "🚀 Ingest Documents" and wait
3. **Chat** : Switch to Chat tab and ask questions
4. **Monitor** : Check Statistics tab to see chunks stored

### Workflow 2: Multi-Document Analysis

1. **Upload** : Drag 5 PDFs at once to the Upload tab
2. **Configure** : Adjust chunk size for document type
3. **Process** : Ingest all documents
4. **Chat** : Ask comparative questions across documents
5. **Stats** : Verify all chunks were stored correctly

### Workflow 3: Knowledge Base Update

1. **Stats** : Check current chunk count
2. **Reset** : Clear old data (Danger Zone)
3. **Upload** : Add new documents
4. **Verify** : Chat to confirm new documents are indexed

---

## ⚡ Performance Tips

### For Faster Processing
- Use smaller chunk sizes (100-200 words) for quick ingestion
- Reduce top-k in Chat (3-5 for faster searches)
- Process documents in batches of 1-3 files at a time

### For Better Answers
- Use larger chunk sizes (400-500) for context preservation
- Increase top-k (10-20) for comprehensive answers
- Include document format hints in questions (e.g., "In the PDF report...")

### Resource Optimization
- Close other applications when processing large documents
- Keep Ollama and Weaviate running on separate machines if possible
- Monitor system memory during batch uploads

---

## 🔧 Troubleshooting

### "Vector database not available"
- Ensure Docker is running with `docker-compose up -d`
- Check Weaviate logs: `docker logs weaviate`

### "Chunks are not retrieving answers"
- Increase top-k in Chat tab (try 10-15)
- Check chunk size: too small may fragment context
- Verify documents were uploaded successfully in Statistics

### "Slow response times"
- Reduce top-k to speed up retrieval
- Close other applications to free memory
- Consider splitting large documents before upload

### "Upload fails"
- Check file format (PDF, DOCX, TXT, MD only)
- Ensure file size is reasonable (<100MB)
- Try uploading one file at a time

---

## 📊 Data Flow in Web Interface

```
User Upload
    ↓
[Temporary File Storage]
    ↓
CrewAI IngestionAgent
    ├─ Reader_agent → Extract text + metadata
    ├─ Chunker_agent → Split into chunks
    ├─ Embedding_agent → Generate vectors (768-dim)
    └─ Ingestor → Store in Weaviate
    ↓
[Vector Database Updated]
    ↓
User Chat Query
    ↓
CrewAI RetrievalAgent
    ├─ Embed query (768-dim)
    └─ Search Weaviate (top-k retrieval)
    ↓
CrewAI AnswerSynthesisAgent
    ├─ Format context from retrieved chunks
    └─ Generate answer via Ollama LLM
    ↓
Response Display in Chat
```

---

## 🔐 Security Notes

### File Handling
- Uploaded files are temporarily stored and automatically deleted
- Only text content is extracted (no metadata/macros)
- Files are processed locally, never sent to external servers

### Data Privacy
- All processing happens on your local machine
- Weaviate runs in Docker (isolated container)
- No cloud uploads or external API calls

### Database Safety
- Regular backups recommended before bulk uploads
- Reset function should be used carefully
- Keep Weaviate instance password protected in production

---

## 📚 Additional Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [CrewAI Documentation](https://docs.crewai.com/)
- [Weaviate Documentation](https://weaviate.io/developers/weaviate)
- [Ollama Documentation](https://ollama.ai/)

---

**Last Updated**: December 4, 2025  
**Version**: v0.2  
**Status**: ✅ Production Ready
