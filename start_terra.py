"""
TERRA AI - Master Launch Script
Starts the FastAPI backend and React + Vite frontend dashboard.
"""

import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.resolve()

def start_services():
    print("=" * 65)
    print("         TERRA AI - MASTER SERVICE ORCHESTRATOR")
    print("=" * 65)
    
    # 1. Check Ollama
    print("[1/3] Checking Ollama Engine (127.0.0.1:11434)...")
    try:
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:11434/api/version", timeout=3) as res:
            if res.status == 200:
                print("      -> Ollama is ONLINE and healthy!")
    except Exception:
        print("      [!] Warning: Ollama not responding on port 11434. Make sure Ollama is running.")

    # 2. Check / Start FastAPI Backend
    print("\n[2/3] Checking / Starting FastAPI Backend on http://127.0.0.1:8000...")
    api_proc = None
    try:
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:8000/api/health", timeout=1) as res:
            if res.status == 200:
                print("      -> FastAPI Backend is ALREADY running on http://127.0.0.1:8000!")
    except Exception:
        python_exe = sys.executable
        api_cmd = [python_exe, "-m", "uvicorn", "api._main:app", "--host", "127.0.0.1", "--port", "8000", "--reload"]
        api_proc = subprocess.Popen(api_cmd, cwd=str(PROJECT_ROOT))
        time.sleep(2)
        print("      -> FastAPI Backend started! (PID: %d)" % api_proc.pid)

    # 3. Check / Start React + Vite Dashboard
    print("\n[3/3] Checking / Starting React + Vite Cyber Dashboard on http://localhost:5173...")
    vite_proc = None
    try:
        import urllib.request
        with urllib.request.urlopen("http://localhost:5173", timeout=1) as res:
            if res.status == 200:
                print("      -> React Dashboard is ALREADY live on http://localhost:5173!")
    except Exception:
        frontend_dir = PROJECT_ROOT / "frontend"
        npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
        vite_proc = subprocess.Popen([npm_cmd, "run", "dev"], cwd=str(frontend_dir))
        time.sleep(3)
        print("      -> React Dashboard is LIVE at: http://localhost:5173")

    print("\n" + "=" * 65)
    print("   TERRA AI SYSTEM READY & OPERATIONAL!")
    print("   - Web Dashboard : http://localhost:5173")
    print("   - API Docs      : http://127.0.0.1:8000/docs")
    print("   - Terminal Chat : python run_terra.py --voice")
    print("=" * 65)
    print("\nPress Ctrl+C anytime to stop all services.\n")

    try:
        webbrowser.open("http://localhost:5173")
        if api_proc:
            api_proc.wait()
        if vite_proc:
            vite_proc.wait()
        if not api_proc and not vite_proc:
            print("[*] Both services are already running in the background.")
            print("[*] Opened http://localhost:5173 in your default browser.")
            input("\nPress Enter to exit this launcher window...")
    except KeyboardInterrupt:
        print("\n[*] Shutting down TERRA AI services...")
        if api_proc:
            api_proc.terminate()
        if vite_proc:
            vite_proc.terminate()
        print("[*] Services stopped cleanly. Goodbye!")

if __name__ == "__main__":
    start_services()

