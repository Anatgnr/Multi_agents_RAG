#!/bin/bash

# StackEasy RAG - Quick Launch Script

echo "=========================================="
echo "  StackEasy RAG - Web Interface"
echo "=========================================="
echo ""

# Check if conda environment exists
conda run -n StackEasy_env python --version > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "ERROR: StackEasy_env conda environment not found!"
    echo "Please create it first with: conda create -n StackEasy_env python=3.11"
    exit 1
fi

echo "Launching StackEasy RAG..."
echo ""
echo "The interface will open at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

cd "$(dirname "$0")"
conda run -n StackEasy_env python run_app.py
