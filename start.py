"""
Decisio – Startup Script
Run both the FastAPI backend and Streamlit frontend.
Usage: python start.py
"""
import subprocess
import sys
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def start_api():
    """Start FastAPI backend."""
    print("Starting Decisio API server on http://localhost:8000 ...")
    return subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"],
        cwd=ROOT,
    )

def start_ui():
    """Start Streamlit frontend."""
    print("Starting Decisio UI on http://localhost:8501 ...")
    return subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(ROOT / "frontend" / "app.py"),
         "--server.port", "8501", "--server.headless", "true"],
        cwd=ROOT,
    )

if __name__ == "__main__":
    api_proc = start_api()
    print("Waiting for API to initialize (ETL pipeline may take 30–60 seconds)...")
    time.sleep(5)
    ui_proc = start_ui()

    print("\n" + "=" * 60)
    print("   Decisio is running!")
    print("   API Docs  ->  http://localhost:8000/docs")
    print("   Dashboard ->  http://localhost:8501")
    print("=" * 60 + "\n")
    print("Press Ctrl+C to stop both servers.")

    try:
        api_proc.wait()
    except KeyboardInterrupt:
        print("\nShutting down...")
        api_proc.terminate()
        ui_proc.terminate()
