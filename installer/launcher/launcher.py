"""
LocalRAG.exe launcher — teachers double-click this.

Startup sequence:
  1. Launch llama-server.exe on port 8081 (BitNet inference engine)
  2. Wait until llama-server health check passes (max 120 s)
  3. Launch FastAPI backend (python.exe run.py) on port 8000
  4. Wait until /api/health returns 200 (max 60 s)
  5. Open default browser at http://localhost:8000
  6. Stay open, forwarding backend stdout/stderr to console
  7. On Ctrl+C or window close: terminate all children cleanly
"""

import os
import sys
import time
import signal
import subprocess
import threading
import webbrowser
from urllib.request import urlopen, Request
from urllib.error import URLError

# ── Resolve install directory ───────────────────────────────────────────────
# When frozen by PyInstaller, sys.executable is LocalRAG.exe.
# The install layout is: LocalRAG.exe is at the root of the install dir.
INSTALL_DIR = os.path.dirname(os.path.abspath(sys.executable))

PYTHON_EXE    = os.path.join(INSTALL_DIR, "python", "python.exe")
LLAMA_SERVER  = os.path.join(INSTALL_DIR, "bin", "llama-server.exe")
BACKEND_DIR   = os.path.join(INSTALL_DIR, "app", "backend")
RUN_PY        = os.path.join(BACKEND_DIR, "run.py")
MODEL_FILE    = os.path.join(INSTALL_DIR, "models", "BitNet-b1.58-2B-4T", "ggml-model-i2_s.gguf")
MODELS_CACHE  = os.path.join(INSTALL_DIR, "models_cache")

LLAMA_PORT   = 8081
BACKEND_PORT = 8000

_processes = []   # track child processes for cleanup


# ── Utility ─────────────────────────────────────────────────────────────────

def log(msg):
    print(msg, flush=True)


def health_check(url, timeout=5):
    """Return True if GET url returns 200 within timeout seconds."""
    try:
        req = Request(url)
        resp = urlopen(req, timeout=timeout)
        return resp.status == 200
    except Exception:
        return False


def wait_for_service(url, label, max_wait=60):
    """Poll url every 2 s until healthy or max_wait exceeded. Returns True on success."""
    elapsed = 0
    while elapsed < max_wait:
        if health_check(url):
            return True
        time.sleep(2)
        elapsed += 2
        if elapsed % 10 == 0:
            log(f"  Still waiting for {label}... ({elapsed}s / {max_wait}s)")
    return False


def stream_output(proc):
    """Forward a subprocess stream to stdout (runs in background thread)."""
    for line in iter(proc.stdout.readline, b""):
        sys.stdout.write(line.decode("utf-8", errors="replace"))
        sys.stdout.flush()


# ── Shutdown ─────────────────────────────────────────────────────────────────

def shutdown(signum=None, frame=None):
    log("\n[Shutdown] Stopping all services...")
    for proc in reversed(_processes):
        try:
            proc.terminate()
            proc.wait(timeout=5)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass
    log("[Shutdown] Done. Goodbye.")
    sys.exit(0)


signal.signal(signal.SIGINT, shutdown)
signal.signal(signal.SIGTERM, shutdown)


# ── Startup ──────────────────────────────────────────────────────────────────

def check_prerequisites():
    missing = []
    if not os.path.exists(PYTHON_EXE):
        missing.append(f"Python not found: {PYTHON_EXE}")
    if not os.path.exists(LLAMA_SERVER):
        missing.append(f"llama-server not found: {LLAMA_SERVER}")
    if not os.path.exists(MODEL_FILE):
        missing.append(f"Model not found: {MODEL_FILE}\n  Please reinstall Local RAG.")
    if not os.path.exists(RUN_PY):
        missing.append(f"Backend not found: {RUN_PY}")
    if missing:
        log("\n[Error] Missing required files:")
        for m in missing:
            log(f"  {m}")
        input("\nPress Enter to exit.")
        sys.exit(1)


def start_llama_server():
    log("[1/3] Starting BitNet inference engine...")
    cmd = [
        LLAMA_SERVER,
        "-m", MODEL_FILE,
        "--port", str(LLAMA_PORT),
        "-c", "1024",      # Smaller KV cache — fits prompts safely on 8 GB RAM
        "-t", "2",         # Fewer threads reduces working-memory pressure
        "-ngl", "0",       # CPU only
        "--no-mmap",       # Avoid Windows memory-mapping issues with large model files
    ]
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            cwd=os.path.join(INSTALL_DIR, "bin"),
        )
        _processes.append(proc)
    except Exception as e:
        log(f"[Error] Could not start inference engine: {e}")
        log("  Check antivirus settings — it may be blocking llama-server.exe")
        input("\nPress Enter to exit.")
        sys.exit(1)

    log("  Waiting for inference engine to load model (this takes ~30s)...")
    if not wait_for_service(f"http://127.0.0.1:{LLAMA_PORT}/health", "BitNet inference engine", max_wait=120):
        log("[Error] Inference engine did not start in time.")
        log("  Try running llama-server.exe manually to see error output.")
        shutdown()
    log("  Inference engine is ready.\n")


def start_backend():
    log("[2/3] Starting API server...")
    env = os.environ.copy()
    env["PRODUCTION"] = "1"
    env["API_PORT"] = str(BACKEND_PORT)
    env["TRANSFORMERS_CACHE"] = MODELS_CACHE
    env["HF_HOME"] = MODELS_CACHE
    env["HF_HUB_OFFLINE"] = "1"
    env["SENTENCE_TRANSFORMERS_HOME"] = MODELS_CACHE
    # Embedded Python doesn't auto-add the script directory to sys.path.
    # PYTHONPATH tells it where to find the 'app' package.
    env["PYTHONPATH"] = BACKEND_DIR

    try:
        proc = subprocess.Popen(
            [PYTHON_EXE, RUN_PY],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            cwd=BACKEND_DIR,
            env=env,
        )
        _processes.append(proc)
    except Exception as e:
        log(f"[Error] Could not start API server: {e}")
        shutdown()

    # Stream backend output in background
    t = threading.Thread(target=stream_output, args=(proc,), daemon=True)
    t.start()

    log("  Waiting for API server...")
    if not wait_for_service(f"http://127.0.0.1:{BACKEND_PORT}/api/health", "API server", max_wait=60):
        log("  Warning: Server is taking longer than expected. Still trying...")
        if not wait_for_service(f"http://127.0.0.1:{BACKEND_PORT}/api/health", "API server", max_wait=60):
            log("[Error] API server failed to start.")
            shutdown()

    log("  API server is ready.\n")


def open_browser():
    log(f"[3/3] Opening browser at http://localhost:{BACKEND_PORT} ...")
    time.sleep(1)
    webbrowser.open(f"http://localhost:{BACKEND_PORT}")


def check_port_conflict(port):
    """Return True if port is already in use."""
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", port)) == 0


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    log("=" * 50)
    log("  Local RAG — Classroom AI")
    log("  Starting up... please wait")
    log("=" * 50)
    log("")

    check_prerequisites()

    # Handle port conflict on backend port
    global BACKEND_PORT
    if check_port_conflict(BACKEND_PORT):
        alt = BACKEND_PORT + 1
        log(f"  Port {BACKEND_PORT} is busy, using {alt} instead.")
        BACKEND_PORT = alt

    start_llama_server()
    start_backend()
    open_browser()

    log("\n" + "=" * 50)
    log("  Local RAG is running!")
    log(f"  Open: http://localhost:{BACKEND_PORT}")
    log("  Close this window or press Ctrl+C to stop.")
    log("=" * 50 + "\n")

    # Keep main thread alive — watch both processes, auto-restart llama-server on crash
    try:
        while True:
            time.sleep(5)

            # Check if backend (FastAPI) has died — unrecoverable, shut down
            if len(_processes) >= 2 and _processes[1].poll() is not None:
                log("[Error] API server has stopped unexpectedly.")
                shutdown()

            # Check if llama-server has crashed — restart it automatically
            if len(_processes) >= 1 and _processes[0].poll() is not None:
                log("\n[Warning] Inference engine crashed. Restarting it...")
                _processes.pop(0)
                start_llama_server()
                log("[Recovery] Inference engine restarted. You can continue using the app.\n")

    except KeyboardInterrupt:
        shutdown()


if __name__ == "__main__":
    main()
