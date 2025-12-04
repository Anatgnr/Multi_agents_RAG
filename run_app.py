#!/usr/bin/env python3
"""
StackEasy RAG - Streamlit Launcher

Run the web interface with proper environment configuration.
Checks dependencies and handles errors gracefully.
"""

import os
import subprocess
import sys
import requests
import time

def check_weaviate():
    """Check if Weaviate is running."""
    try:
        response = requests.get("http://localhost:8080/v1/meta", timeout=2)
        return response.status_code == 200
    except:
        return False

def check_ollama():
    """Check if Ollama is running."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        return response.status_code == 200
    except:
        return False

def main():
    """Launch Streamlit app."""
    
    print("\n" + "="*50)
    print("🚀 StackEasy RAG - Web Interface Launcher")
    print("="*50 + "\n")
    
    # Check dependencies
    print("📋 Checking dependencies...\n")
    
    weaviate_ok = check_weaviate()
    ollama_ok = check_ollama()
    
    if not weaviate_ok:
        print("⚠️  Weaviate is not running at http://localhost:8080")
        print("   Start it with: docker-compose up -d")
        print("   Or ensure it's running on port 8080\n")
    else:
        print("✅ Weaviate is running")
    
    if not ollama_ok:
        print("⚠️  Ollama is not running at http://localhost:11434")
        print("   Start it with: ollama serve")
        print("   Or ensure it's running on port 11434\n")
    else:
        print("✅ Ollama is running")
    
    if not weaviate_ok or not ollama_ok:
        print("⚠️  Warning: Some services are not available")
        print("   The app may not work properly\n")
        response = input("Continue anyway? (y/n) [y]: ").strip().lower()
        if response == 'n':
            print("Cancelled.")
            return
    
    # Set environment variables to skip onboarding
    os.environ["STREAMLIT_SERVER_HEADLESS"] = "true"
    os.environ["STREAMLIT_LOGGER_LEVEL"] = "warning"
    os.environ["STREAMLIT_CLIENT_SHOW_ERROR_DETAILS"] = "false"
    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    
    print("\n📱 Interface will open at http://localhost:8501")
    print("📊 Documents tab at http://localhost:8501?page=Documents")
    print("💬 Chat tab at http://localhost:8501?page=Chat")
    print("\n⌨️  Press Ctrl+C to stop\n")
    print("="*50 + "\n")
    
    # Run streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run",
            os.path.join(os.path.dirname(__file__), "app.py"),
            "--logger.level=warning",
            "--client.showErrorDetails=false",
            "--browser.gatherUsageStats=false",
            "--server.port=8501"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
