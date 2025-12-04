#!/bin/bash

# StackEasy RAG - Web Interface Launcher
# Enhanced with dependency checks and better error handling

echo ""
echo "=========================================="
echo "  StackEasy RAG - Web Interface"
echo "=========================================="
echo ""

# Check if conda environment exists
echo "Checking conda environment..."
conda run -n StackEasy_env python --version > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "ERROR: StackEasy_env conda environment not found!"
    echo "Please create it first with:"
    echo "  conda create -n StackEasy_env python=3.11"
    echo "Then install dependencies:"
    echo "  pip install -r requirements.txt"
    exit 1
fi

echo "✅ Conda environment found"
echo ""

echo "Checking dependencies..."
echo "   Checking Weaviate at http://localhost:8080..."
conda run -n StackEasy_env python -c "import requests; requests.get('http://localhost:8080/v1/meta', timeout=2)" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "   ⚠️  Weaviate not responding - start with: docker-compose up -d"
else
    echo "   ✅ Weaviate is running"
fi

echo "   Checking Ollama at http://localhost:11434..."
conda run -n StackEasy_env python -c "import requests; requests.get('http://localhost:11434/api/tags', timeout=2)" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "   ⚠️  Ollama not responding - start with: ollama serve"
else
    echo "   ✅ Ollama is running"
fi

echo ""
echo "Launching StackEasy RAG..."
echo ""
echo "The interface will open at: http://localhost:8501"
echo "  - Upload Documents tab"
echo "  - Chat with AI tab"
echo "  - View Documents tab"
echo "  - Statistics tab"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

cd "$(dirname "$0")"
conda run -n StackEasy_env python run_app.py
