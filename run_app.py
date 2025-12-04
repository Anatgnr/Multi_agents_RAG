#!/usr/bin/env python3
"""
StackEasy RAG - Streamlit Launcher

Run the web interface with proper environment configuration.
"""

import os
import subprocess
import sys

def main():
    """Launch Streamlit app."""
    
    # Set environment variables
    os.environ["STREAMLIT_SERVER_HEADLESS"] = "false"
    os.environ["STREAMLIT_LOGGER_LEVEL"] = "warning"
    
    print("🚀 Starting StackEasy RAG Web Interface...")
    print("📱 Opening browser at http://localhost:8501")
    print("Press Ctrl+C to stop\n")
    
    # Run streamlit
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        os.path.join(os.path.dirname(__file__), "app.py"),
        "--logger.level=warning",
        "--client.showErrorDetails=false"
    ])

if __name__ == "__main__":
    main()
