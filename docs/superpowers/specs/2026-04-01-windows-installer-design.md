# Windows Installer Design — Local RAG System

## Goal

Package the Local RAG system (FastAPI backend + React frontend + BitNet LLM) as a self-contained Windows installer (.exe) for distribution to teachers. The installer bundles everything including models — no internet required after installation.

## Target Users

Teachers at a school. A few colleagues, not highly technical. Per-user install (no admin rights needed). One single installer file to share.

## Constraints

- The existing running demo must not be broken or modified in a way that stops it working
- First-time internet requirement is acceptable during the **build** process (developer's machine), not on teachers' machines
- All code changes to existing files must be backward-compatible

---

## Architecture Overview

**Approach:** Inno Setup 6 + Embedded Python 3.11 + Pre-built React frontend + PyInstaller launcher

**Why this approach:**
- Embedded Python avoids conflicts with system Python or Conda
- Pre-built frontend eliminates Node.js as a runtime dependency
- Inno Setup is the industry standard for Windows installers, free, well-supported
- PyInstaller launcher is small and reliable for opening console + browser

---

## Section 1: Pre-Packaging Improvements to Existing Code

Four backward-compatible fixes applied before building the installer. Demo remains fully functional.

### Fix 1: Port Consistency
- **Problem:** `frontend/.env` points to `localhost:8090`, `backend/.env` uses port `8000`
- **Fix:** Standardize both to port `8000`
- **Files:** `frontend/.env`, `frontend/src/api/client.js` (fallback URL)

### Fix 2: FastAPI Serves Pre-built Frontend
- **Problem:** Frontend requires a running Vite dev server (Node.js) at runtime
- **Fix:** Mount `frontend/dist/` as StaticFiles in FastAPI so the entire app is served from one URL on port 8000
- **Files:** `backend/app/main.py` — add `StaticFiles` mount for `/` route
- **Build step:** `npm run build` generates `frontend/dist/` before packaging
- **Backward compatibility:** Dev mode still works with `npm run dev` on port 5173

### Fix 3: Production Mode for Uvicorn
- **Problem:** `run.py` uses `reload=True` (dev feature), which breaks inside packaged/frozen apps
- **Fix:** Add `PRODUCTION` environment variable check — disable reload when `PRODUCTION=1`
- **Files:** `backend/run.py`
- **Backward compatibility:** `reload=True` remains default unless `PRODUCTION=1` is set

### Fix 4: Graceful llama-server Dependency
- **Problem:** Backend crashes or returns errors if llama-server isn't already running on port 8081
- **Fix:** `bitnet_interface.py` already handles errors gracefully; add startup retry logic with clear log messages so users see progress while llama-server is warming up
- **Files:** `backend/app/services/bitnet_interface.py`

---

## Section 2: Installer Architecture

### Installation Location
```
C:\Users\<Username>\AppData\Local\LocalRAG\
```
Per-user, no admin rights required. Each teacher installs independently.

### Installed Directory Structure
```
LocalRAG/
├── python/                             # Embedded Python 3.11 (portable)
│   ├── python.exe
│   ├── python311.dll
│   └── Lib/
│       └── site-packages/             # All pip packages pre-installed
├── app/
│   ├── backend/                       # FastAPI backend source
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── config.py
│   │   │   ├── api/
│   │   │   ├── services/
│   │   │   └── models/
│   │   └── run.py
│   └── frontend/
│       └── dist/                      # Pre-built React static files
├── models/
│   └── BitNet-b1.58-2B-4T/
│       └── ggml-model-i2_s.gguf      # 1.2 GB BitNet model
├── bin/
│   ├── llama-server.exe               # BitNet inference engine
│   ├── llama-simple.exe               # Fallback inference binary
│   ├── llama.dll                      # Core GGML library
│   └── ggml.dll                       # Tensor computation library
├── models_cache/                      # HuggingFace embedding model (pre-cached)
│   └── sentence-transformers/
│       └── all-roberta-large-v1/     # ~430 MB, no download needed
├── documents/                         # Teachers upload documents here
├── vector_db/                         # Chroma database (auto-created on first use)
├── LocalRAG.exe                       # Main launcher — what teachers click
└── data/
    ├── icon.ico
    └── banner.bmp
```

### Installer Setup Wizard (Inno Setup 6)
1. Welcome screen with app name and description
2. Install location picker (defaults to `%LOCALAPPDATA%\LocalRAG`)
3. File copy progress (~2.5 GB)
4. Start Menu shortcut: **Local RAG**
5. Desktop shortcut: **Local RAG**
6. Registers uninstaller (visible in Windows "Add/Remove Programs")
7. Optionally launch app on finish

### Installer File
- Filename: `LocalRAG-Setup.exe`
- Estimated size: ~2.5 GB (model + embedding model + Python packages + app)
- No admin rights required for installation

---

## Section 3: Launcher Behavior

`LocalRAG.exe` is a small PyInstaller-built executable. It is the only thing teachers interact with.

### Startup Sequence

```
Teacher double-clicks LocalRAG shortcut
        │
        ▼
Console window opens: "Starting Local RAG..."
        │
        ▼
Step 1: Launch llama-server.exe on port 8081
        └─ Health-ping loop until ready (max 60 seconds)
        └─ Console shows: [1/3] Starting BitNet inference engine...
        │
        ▼
Step 2: Launch FastAPI backend (python.exe run.py) on port 8000
        └─ Health-ping GET /api/health until 200 OK (max 30 seconds)
        └─ Console shows: [2/3] Starting API server...
        │
        ▼
Step 3: Open default browser → http://localhost:8000
        └─ Console shows: [3/3] Opening browser...
        │
        ▼
Console stays open showing live backend logs:
  [INFO] Document received: science.pdf
  [INFO] Chunking... ████████░░ 78% (234/300 chunks)
  [INFO] Embedding chunk 234...
  [INFO] Query: "What is photosynthesis?"
  [INFO] Retrieved 3 relevant chunks
  [INFO] BitNet generating answer...
```

### Console Window Behavior
- Stays visible throughout the session
- Shows real-time progress bars for chunking, embedding, and inference
- Closing the console cleanly shuts down llama-server and FastAPI
- `Ctrl+C` also triggers graceful shutdown

### Error Handling in Launcher
| Error Condition | Displayed Message |
|---|---|
| Model file missing | "Error: Model not found at [path]. Please reinstall Local RAG." |
| Port 8000 already in use | Automatically tries port 8001, logs "Port 8000 busy, using 8001" |
| llama-server fails to start | "Error: Could not start inference engine. Check antivirus settings." |
| Backend takes too long | "Warning: Server is taking longer than expected. Still trying..." |

---

## Section 4: Build Process

### Prerequisites (Developer's Machine Only)
- Windows 10/11 (must build on Windows for Windows installer)
- Inno Setup 6 installed (free, from jrsoftware.org)
- PyInstaller: `pip install pyinstaller`
- Node.js (already present for frontend dev)
- Internet connection (one-time, for embedding model download during build)

### Build Script: `installer/build_installer.py`

Running `python installer/build_installer.py` executes these steps in order:

| Step | Action | Output |
|---|---|---|
| 1 | `npm run build` in `frontend/` | `frontend/dist/` |
| 2 | Download `all-roberta-large-v1` to `installer/models_cache/` | ~430 MB cached |
| 3 | Set up embedded Python 3.11 in `installer/python/` | Portable Python |
| 4 | `pip install -r requirements.txt` into embedded Python | All packages |
| 5 | PyInstaller: build `launcher/launcher.py` → `LocalRAG.exe` | Launcher binary |
| 6 | Assemble payload: copy app, models, bin, cache into `installer/payload/` | Staged files |
| 7 | Run Inno Setup compiler on `installer/setup.iss` | `LocalRAG-Setup.exe` |

### New Files (All in `installer/` — Isolated from Demo)
```
installer/
├── build_installer.py      # Master build script — run this to build
├── setup.iss               # Inno Setup configuration
├── launcher/
│   └── launcher.py         # Source for LocalRAG.exe launcher
├── assets/
│   ├── icon.ico            # App icon
│   └── banner.bmp          # Installer banner image
├── models_cache/           # Pre-downloaded embedding model (git-ignored)
└── output/
    └── LocalRAG-Setup.exe  # Final installer output
```

### Demo Safety Guarantee
- `installer/` is completely isolated — no existing files are modified by the build
- Build script reads from the project but never writes to it
- The demo system continues to work unchanged during and after builds
- The installer uses its own copy of all files

### Estimated Build Time
- First build: ~10–15 minutes (embedding model download + PyInstaller + Inno Setup)
- Subsequent builds: ~5 minutes (model already cached, skips download)

### Estimated Installer Size
| Component | Size |
|---|---|
| BitNet model (GGUF) | 1.2 GB |
| Embedded Python + packages | ~700 MB |
| HuggingFace embedding model | ~430 MB |
| llama.cpp binaries | ~23 MB |
| App source + frontend dist | ~10 MB |
| **Total** | **~2.4 GB** |

---

## HuggingFace Offline Mode

To ensure teachers never need internet, the build script pre-downloads the embedding model and sets `HF_HUB_OFFLINE=1` in the production environment. This tells `sentence-transformers` to load from the local cache only, never attempting a network request.

The `TRANSFORMERS_CACHE` environment variable is set in the launcher to point to `%LOCALAPPDATA%\LocalRAG\models_cache\`, so the pre-cached model is always found.

---

## What Is NOT Changed

- `backend/app/services/` — all RAG logic untouched
- `backend/app/api/` — all endpoints untouched
- `backend/tests/` — all tests continue to pass
- `frontend/src/` — all React components untouched
- `models/` — model file stays in place
- `vector_db/` — Chroma database untouched
- The demo system on `llama-cli-fallback` branch continues to work

---

## Success Criteria

- [ ] Teacher runs `LocalRAG-Setup.exe` on a clean Windows machine — setup completes without error
- [ ] Teacher clicks the Start Menu shortcut — console opens, browser opens, app is usable
- [ ] Teacher uploads a PDF — chunking progress visible in console
- [ ] Teacher asks a question — answer returned with sources
- [ ] Teacher closes console — all processes shut down cleanly
- [ ] No internet connection required after installation
- [ ] Existing demo on developer's machine continues to work unchanged
