@echo off
REM StackEasy RAG - Web Interface Launcher
REM Enhanced with dependency checks and better error handling

setlocal enabledelayedexpansion
title StackEasy RAG Web Interface
color 0A

echo.
echo ========================================
echo   StackEasy RAG - Web Interface
echo ========================================
echo.

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM Check if conda environment exists
echo Checking conda environment...
conda run -n StackEasy_env python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: StackEasy_env conda environment not found!
    echo Please create it first with:
    echo   conda create -n StackEasy_env python=3.11
    echo Then install dependencies:
    echo   pip install -r requirements.txt
    pause
    exit /b 1
)

echo ✅ Conda environment found
echo.

echo Checking dependencies...
echo   Checking Weaviate at http://localhost:8080...
conda run -n StackEasy_env python -c "import requests; requests.get('http://localhost:8080/v1/meta', timeout=2)" >nul 2>&1
if errorlevel 1 (
    echo   ⚠️  Weaviate not responding - start with: docker-compose up -d
) else (
    echo   ✅ Weaviate is running
)

echo   Checking Ollama at http://localhost:11434...
conda run -n StackEasy_env python -c "import requests; requests.get('http://localhost:11434/api/tags', timeout=2)" >nul 2>&1
if errorlevel 1 (
    echo   ⚠️  Ollama not responding - start with: ollama serve
) else (
    echo   ✅ Ollama is running
)

echo.
echo Launching StackEasy RAG...
echo.
echo The interface will open at: http://localhost:8501
echo   - Upload Documents tab
echo   - Chat with AI tab
echo   - View Documents tab
echo   - Statistics tab
echo.
echo Press Ctrl+C to stop the server
echo.

REM Run the Python launcher script
conda run -n StackEasy_env python "%SCRIPT_DIR%run_app.py"

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start the application
    echo Check the error messages above
    pause
)

endlocal

