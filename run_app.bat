@echo off
REM StackEasy RAG - Quick Launch Script

title StackEasy RAG Web Interface
color 0A

echo.
echo ========================================
echo   StackEasy RAG - Web Interface
echo ========================================
echo.

REM Check if conda environment exists
conda run -n StackEasy_env python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: StackEasy_env conda environment not found!
    echo Please create it first with: conda create -n StackEasy_env python=3.11
    pause
    exit /b 1
)

echo Launching StackEasy RAG...
echo.
echo The interface will open at: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server
echo.

cd /d "%~dp0"
conda run -n StackEasy_env python run_app.py

pause
