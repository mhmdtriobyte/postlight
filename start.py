#!/usr/bin/env python3
"""
Postlight - API Testing Tool
Start script to run both backend and frontend servers.
"""

import subprocess
import sys
import os
import time
import signal
from pathlib import Path

# Get the directory where this script is located
BASE_DIR = Path(__file__).parent.absolute()
BACKEND_DIR = BASE_DIR / "postlight" / "backend"
FRONTEND_DIR = BASE_DIR / "postlight" / "frontend"

processes = []


def cleanup(signum=None, frame=None):
    """Clean up all child processes."""
    print("\n\nShutting down Postlight...")
    for proc in processes:
        try:
            proc.terminate()
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
    sys.exit(0)


def check_node_modules():
    """Check if node_modules exists, if not run npm install."""
    node_modules = FRONTEND_DIR / "node_modules"
    if not node_modules.exists():
        print("Installing frontend dependencies...")
        subprocess.run(
            ["npm", "install"],
            cwd=FRONTEND_DIR,
            shell=True,
            check=True
        )


def main():
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, cleanup)
    signal.signal(signal.SIGTERM, cleanup)

    print("=" * 50)
    print("  Postlight - Modern API Testing Tool")
    print("=" * 50)
    print()

    # Check and install frontend dependencies if needed
    try:
        check_node_modules()
    except Exception as e:
        print(f"Warning: Could not install frontend dependencies: {e}")
        print("You may need to run 'npm install' manually in postlight/frontend/")

    # Start backend server
    print("Starting backend server on http://localhost:8000...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "postlight.backend.main:app",
         "--host", "0.0.0.0", "--port", "8000", "--reload"],
        cwd=BASE_DIR,
    )
    processes.append(backend_proc)

    # Give backend a moment to start
    time.sleep(2)

    # Start frontend server
    print("Starting frontend server on http://localhost:3000...")
    frontend_proc = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=FRONTEND_DIR,
        shell=True,
    )
    processes.append(frontend_proc)

    print()
    print("=" * 50)
    print("  Postlight is running!")
    print("=" * 50)
    print()
    print("  Frontend: http://localhost:3000")
    print("  Backend:  http://localhost:8000")
    print("  API Docs: http://localhost:8000/docs")
    print()
    print("  Press Ctrl+C to stop")
    print()

    # Wait for processes
    try:
        while True:
            # Check if processes are still running
            if backend_proc.poll() is not None:
                print("Backend server stopped unexpectedly!")
                cleanup()
            if frontend_proc.poll() is not None:
                print("Frontend server stopped unexpectedly!")
                cleanup()
            time.sleep(1)
    except KeyboardInterrupt:
        cleanup()


if __name__ == "__main__":
    main()
