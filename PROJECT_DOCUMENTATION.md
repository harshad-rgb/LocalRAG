# BitNet Local RAG — Complete Project Documentation

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Tech Stack](#3-tech-stack)
4. [How It Works — Step by Step](#4-how-it-works--step-by-step)
5. [Setup & Running Instructions](#5-setup--running-instructions)
6. [Problems Faced & How We Solved Them](#6-problems-faced--how-we-solved-them)
7. [Current Blockers & Limitations](#7-current-blockers--limitations)
8. [How to Reduce Latency](#8-how-to-reduce-latency)
9. [How to Increase Accuracy](#9-how-to-increase-accuracy)
10. [How to Make It More Lightweight](#10-how-to-make-it-more-lightweight)
11. [File Structure](#11-file-structure)
12. [API Reference](#12-api-reference)
13. [Configuration Reference](#13-configuration-reference)
14. [Future Roadmap](#14-future-roadmap)

---

## 1. Project Overview

This project is a **fully offline, local Retrieval-Augmented Generation (RAG) system** built on top of Microsoft's BitNet 1.58-bit LLM. It allows users to upload documents (PDF, DOCX, TXT) and ask questions — the system retrieves relevant content from the documents and generates answers using the local LLM.

**Key characteristics:**
- Runs 100% offline — zero internet required after setup
- Runs on CPU only — no GPU needed
- Lightweight — BitNet uses 1.58-bit quantized weights (ternary: -1, 0, +1)
- Dual mode — answers from documents (RAG) or general knowledge (fallback)
- Web interface — React frontend for easy interaction

**Target use case:** Offline AI assistant for a smartpanel OPS in classroom/educational environments.

---

## 2. Architecture

```
                    User (Browser)
                         |
                         v
              React Frontend (port 5173)
                         |
                         v
              FastAPI Backend (port 8090)
                    /          \
                   /            \
                  v              v
    ChromaDB + Embeddings    llama-server (port 8081)
    (Sentence Transformers)  (BitNet model in memory)
    (all-roberta-large-v1)   (1.2 GB, 2B params)
```

### Three Processes Running:

| Process | Port | Purpose | Must Start First? |
|---------|------|---------|-------------------|
| `llama-server.exe` | 8081 | Keeps BitNet model loaded in memory, serves inference via HTTP | Yes (start first) |
| `python run.py` (FastAPI) | 8090 | RAG logic, document management, embedding search, API endpoints | Yes (start second) |
| `npm run dev` (React) | 5173 | Web UI for uploading documents and asking questions | Optional (for web UI) |

---

## 3. Tech Stack

### Model & Inference
| Component | Technology | Size |
|-----------|-----------|------|
| LLM Model | BitNet-b1.58-2B-4T | 1.2 GB (GGUF format) |
| Quantization | 1.58-bit ternary (-1, 0, +1) | Smallest possible |
| Inference Engine | bitnet.cpp (Microsoft's fork of llama.cpp) | Built from source |
| Inference Server | llama-server.exe (HTTP API) | 1.8 MB binary |
| Inference Speed | ~8 tokens/second on CPU | - |

### Backend
| Component | Technology | Version |
|-----------|-----------|---------|
| API Framework | FastAPI | >= 0.104.1 |
| ASGI Server | Uvicorn | >= 0.24.0 |
| Validation | Pydantic | >= 2.5.0 |
| Vector Database | ChromaDB | >= 0.4.24 |
| Embeddings | Sentence-Transformers (all-roberta-large-v1) | >= 2.2.2 |
| PDF Parsing | pypdf | >= 3.0.1 |
| DOCX Parsing | python-docx | >= 0.8.11 |
| ML Runtime | PyTorch | >= 2.1.1 |
| Environment | Python 3.9 (Conda: bitnet-cpp) | - |

### Frontend
| Component | Technology | Version |
|-----------|-----------|---------|
| UI Framework | React | 18.2.0 |
| Build Tool | Vite | 5.0.0 |
| Runtime | Node.js (LTS) | - |

---

## 4. How It Works — Step by Step

### Document Upload Flow
```
User uploads PDF/DOCX/TXT
         |
         v
Document Processor: Extract text from file
         |
         v
Chunker: Split text into ~500-word chunks with 50-word overlap
         |
         v
Embedding Model: Convert each chunk into a 1024-dim vector
         |
         v
ChromaDB: Store chunks + vectors + metadata on disk
         |
         v
Response: "Document uploaded, X chunks created"
```

### Question Answering Flow
```
User asks: "What is photosynthesis?"
         |
         v
Embedding Model: Convert question into a vector (~1 sec)
         |
         v
ChromaDB: Cosine similarity search → top 3 matching chunks (~0.1 sec)
         |
         v
    Found relevant chunks?
       /          \
      YES          NO
       |            |
       v            v
   RAG Mode     General Mode
       |            |
       v            v
   Build prompt:    Build prompt:
   "Context: [chunks]    "Question: [question]
    Question: [question]  Answer:"
    Answer:"
       |            |
       v            v
   HTTP POST to llama-server:8081/completion
       |
       v
   llama-server generates tokens (~8 tok/sec, ~30-50 sec)
       |
       v
   Clean answer: remove special tokens, cut repetition, strip logs
       |
       v
   Return JSON: { answer, sources, mode, processing_time }
```

---

## 5. Setup & Running Instructions

### Prerequisites
- Windows 10/11
- Anaconda (with `bitnet-cpp` environment)
- Node.js (LTS)
- ~6-7 GB disk space

### Step 1: Start llama-server (Terminal 1)
```powershell
Set-Location "C:\Users\Harshad Khandare\Downloads\LocalLLM\BitNet"
& ".\build\bin\Release\llama-server.exe" -m ".\models\BitNet-b1.58-2B-4T\ggml-model-i2_s.gguf" --host 127.0.0.1 --port 8081 -c 2048 -t 4 -ngl 0 -b 1
```
Wait for: `HTTP server is listening, hostname: 127.0.0.1, port: 8081`

### Step 2: Start FastAPI Backend (Terminal 2)
```powershell
Set-Location "C:\Users\Harshad Khandare\Downloads\LocalLLM\BitNet\backend"
& "C:\Users\Harshad Khandare\anaconda3\envs\bitnet-cpp\python.exe" run.py
```
Wait for: `Uvicorn running on http://127.0.0.1:8090`

### Step 3: Start React Frontend (Terminal 3)
```powershell
Set-Location "C:\Users\Harshad Khandare\Downloads\LocalLLM\BitNet\frontend"
& "C:\Program Files\nodejs\npm.cmd" run dev
```
Wait for: `Local: http://localhost:5173`

### Step 4: Use
- Open `http://localhost:5173` in browser
- Upload documents in "Upload Documents" tab
- Ask questions in "Ask Questions" tab
- API docs available at `http://localhost:8090/docs`

---

## 6. Problems Faced & How We Solved Them

### Problem 1: `llama-cli.exe` Crashes in Conversation Mode

**Symptom:** `llama-cli.exe` with `-cnv` flag crashes immediately with exit code `18446744072635810000` (Windows access violation `0xC0000005`).

**Root Cause:** The build used Clang 20.1.8 from Visual Studio, which has a compiler optimization bug with certain SIMD intrinsics in llama.cpp's conversation mode code path. The crash occurs during KV-cache initialization specific to multi-turn chat.

**Solution:** We use `llama-cli.exe` for single-shot prompts only (without `-cnv`). For terminal chat, we wrote `chat.py` using `llama-simple.exe`. For RAG, we switched to `llama-server.exe` which handles HTTP requests without conversation mode.

**Impact:** Cannot use native multi-turn chat. Workaround adds complexity but functions correctly.

---

### Problem 2: `__BITNETPROMPTEND__` Garbage in Output

**Symptom:** Responses contained repeated strings like `__BITNETPROMPTEND__.___.com__PROMPT_END__` — nonsensical text mixed into valid responses.

**Root Cause:** Special token leakage. The model's tokenizer has internal control tokens (prompt boundary markers). When `llama-simple.exe` doesn't suppress these, the model sees them as regular text and hallucinates around them — generating repetitive patterns of URLs and marker strings.

**Solution:** Added regex-based filtering: `re.sub(r'<\|[^|]*\|>', '', raw)` to strip all special tokens, plus a repetition detection regex `(.{3,40}?)\s*(\1\s*){2,}` that cuts off looping patterns.

**Impact:** Output is now clean. The regex occasionally cuts slightly too aggressively on edge cases.

---

### Problem 3: "(no response)" After 3-4 Chat Turns

**Symptom:** Terminal chat worked for first 3-4 messages, then every subsequent message returned "(no response)".

**Root Cause:** Context window overflow. `llama-simple.exe` defaults to a 512-token context window. Each turn appended the full conversation history to the prompt. After 3-4 turns, the prompt consumed all 512 tokens, leaving zero tokens for generation — the model output nothing.

**Solution (three-pronged):**
1. Added `-c 2048` flag (on binaries that support it) to increase context window
2. Limited history to last 2 exchanges (4 messages) only
3. Truncated stored responses to 150 characters max in history

**Impact:** Chat works indefinitely. History is limited but functional.

---

### Problem 4: Windows Console Encoding Crashes

**Symptom:** Emoji characters in model responses (e.g., smiley faces) caused `UnicodeEncodeError` and crashed the chat script.

**Root Cause:** Windows PowerShell defaults to `cp1252` encoding, which cannot handle UTF-8 emoji/unicode characters that the model generates.

**Solution:** Added encoding fix at script startup:
```python
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
```

**Impact:** All unicode characters now display correctly or are safely replaced.

---

### Problem 5: Script Fails When Run From Different Directory

**Symptom:** Running `chat.py` from Cursor IDE caused `FileNotFoundError` because the working directory differed from the BitNet folder.

**Root Cause:** Original script used relative paths like `build/bin/Release/llama-simple.exe`. When the working directory changed, these paths broke.

**Solution:** Switched to absolute paths using `os.path.dirname(os.path.abspath(__file__))` as the base directory.

---

### Problem 6: `llama-simple.exe` Doesn't Support Key Flags

**Symptom:** Passing `-c 2048`, `-t 4`, or `--temp 0.3` to `llama-simple.exe` caused them to be treated as part of the prompt text, appearing in the output.

**Root Cause:** `llama-simple.exe` only supports three flags: `-m` (model), `-n` (predict tokens), `-ngl` (GPU layers), and a positional prompt argument. All other flags are concatenated into the prompt string.

**Solution:** For RAG, switched to `llama-server.exe` which supports all flags (`-c`, `-t`, `--temp`, etc.) via its HTTP API. For terminal chat, `llama-simple.exe` still works with its default settings.

---

### Problem 7: Model Reloading on Every Query (20 sec waste)

**Symptom:** Every RAG query took 60-70 seconds. ~20 seconds was spent loading the 1.2 GB model from disk.

**Root Cause:** The original approach used `subprocess.run()` to call `llama-cli.exe` for each query. Each subprocess loaded the model, answered one question, then exited — discarding the loaded model.

**Solution:** Switched to `llama-server.exe` which:
- Loads the model once at startup
- Keeps it in memory permanently
- Serves queries via HTTP `/completion` endpoint
- Eliminates the 20-second model reload per query

**Impact:** Response time dropped from ~70 seconds to ~35-50 seconds per query.

---

### Problem 8: RAG Returned Empty Answers With Long Context

**Symptom:** When the full document chunk was sent as context (~800 words), the model returned empty output.

**Root Cause:** The combined prompt (context + question + framing) exceeded the model's context window. With `llama-simple.exe` (512 tokens max), even moderate contexts caused overflow. The model had no room to generate tokens.

**Solution:**
1. Switched to `llama-server.exe` with `-c 2048` (4x larger context)
2. Truncated context to 600 words max in the prompt builder
3. Set `max_tokens=100` for generation to leave headroom

---

### Problem 9: Duplicate Documents in Vector DB

**Symptom:** The same document was stored multiple times in ChromaDB, causing duplicate chunks in search results and wasted context space.

**Root Cause:** During testing, the same test document was uploaded multiple times. ChromaDB uses unique chunk IDs (UUID-based), so each upload created new entries even for identical content.

**Solution:** Cleared the vector DB (`rm -rf vector_db/`) and re-uploaded documents once. For production, should add deduplication check before upload.

---

### Problem 10: Port 8000 Blocked on Windows

**Symptom:** FastAPI backend failed to start with `[WinError 10013] An attempt was made to access a socket in a way forbidden by its access permissions`.

**Root Cause:** Port 8000 was either occupied by another process or blocked by Windows Hyper-V / IIS reserved port ranges.

**Solution:** Changed the API port from 8000 to 8090 in `config.py`.

---

### Problem 11: Python 3.13 Incompatible With Dependencies

**Symptom:** `pip install -r requirements.txt` failed with `numpy==1.24.3` build errors and `setuptools` import failures.

**Root Cause:** The system Python was 3.13, but `numpy==1.24.3` and `sentence-transformers==2.2.2` don't support Python 3.13. Pinned versions were too old.

**Solution:** Used the Conda `bitnet-cpp` environment (Python 3.9) instead of system Python. Changed requirements.txt from pinned versions (`==`) to minimum versions (`>=`).

---

### Problem 12: PowerShell Command Syntax Issues

**Symptom:** Running `llama-server.exe` commands in PowerShell gave errors like `Set-Location: A positional parameter cannot be found` and `The module 'build' could not be loaded`.

**Root Cause:** PowerShell interprets backslashes, dashes, and bare paths differently than CMD. `build\bin\Release\llama-server.exe` was interpreted as a module import, not a file path.

**Solution:** Use `.\` prefix for paths and `&` operator for execution:
```powershell
& ".\build\bin\Release\llama-server.exe" -m ".\models\..." ...
```

---

## 7. Current Blockers & Limitations

### Critical Blockers

| # | Blocker | Impact | Severity |
|---|---------|--------|----------|
| 1 | **Response latency: 35-50 seconds** | Too slow for real-time classroom use on smartpanel OPS | HIGH |
| 2 | **Embedding model download on first run (~1.4 GB)** | First startup requires internet to download `all-roberta-large-v1` | MEDIUM |
| 3 | **Three separate processes to start** | Complex startup — must start llama-server, then backend, then frontend in order | MEDIUM |
| 4 | **No persistent model server auto-start** | If llama-server crashes, RAG stops working silently | MEDIUM |

### Functional Limitations

| # | Limitation | Detail |
|---|-----------|--------|
| 1 | **2B model has limited reasoning** | Cannot do complex multi-step reasoning, math proofs, or nuanced analysis |
| 2 | **Repetition in output** | Model sometimes repeats the same sentence with `<br>` tags; cleaned by regex but occasionally leaks |
| 3 | **No conversation memory in RAG** | Each question is independent — no multi-turn context in the web interface |
| 4 | **No streaming** | User waits 35-50 seconds with no feedback until the full answer appears |
| 5 | **Chunk size vs. context window trade-off** | Large chunks = better context but risk overflow; small chunks = fit in context but may miss information |
| 6 | **No deduplication** | Uploading the same document twice creates duplicate entries in vector DB |
| 7 | **No authentication** | API is open — anyone on the network can access it |
| 8 | **Single concurrent request** | llama-server processes one request at a time; concurrent queries queue up |

---

## 8. How to Reduce Latency

Current response time: **~35-50 seconds per query**

### Level 1: Quick Wins (No Code Changes)

| Optimization | Expected Saving | How |
|-------------|----------------|-----|
| Reduce `max_tokens` from 100 to 64 | -5 to -8 sec | Change `self.max_tokens = 64` in `bitnet_interface.py` |
| Reduce `TOP_K_RESULTS` from 3 to 1 | -2 to -5 sec | Less context = faster prompt processing |
| Increase threads `-t 4` to `-t 8` | -3 to -5 sec | Use more CPU cores (if available on smartpanel) |

### Level 2: Architecture Changes

| Optimization | Expected Saving | Complexity |
|-------------|----------------|------------|
| **Enable streaming** | Perceived -30 sec | Add SSE/WebSocket to show tokens as they generate. Total time stays same but user sees answer building in real-time |
| **Pre-embed all documents at build time** | -1 to -2 sec per query | Embed documents during software installation, not at runtime |
| **Cache frequent queries** | -35 to -50 sec for repeated questions | Store question→answer pairs; return cached answer if same question asked again |
| **Use llama-server `/v1/chat/completions`** | Minor improvement | OpenAI-compatible endpoint may have better prompt handling |

### Level 3: Model/Hardware Changes

| Optimization | Expected Saving | Trade-off |
|-------------|----------------|-----------|
| **Use a smaller model (BitNet 700M when available)** | -15 to -25 sec | Lower quality answers |
| **Use a faster CPU** | Proportional to clock speed | Hardware cost |
| **Use ARM-optimized build** | Up to 2x faster on ARM | Only if smartpanel has ARM chip |
| **Use llama.cpp with GPU offload** | 5-10x faster | Requires GPU on smartpanel |

### Target Latency by Approach

| Approach | Expected Latency |
|----------|-----------------|
| Current (no changes) | 35-50 sec |
| Quick wins applied | 20-30 sec |
| + Streaming | 2-3 sec to first token, 20-30 sec total |
| + Query caching | <1 sec for cached, 20-30 sec for new |
| + Smaller model | 10-15 sec |
| + GPU offload | 3-5 sec |

---

## 9. How to Increase Accuracy

### Problem: Why Answers Are Sometimes Wrong

1. **Model is small (2B params)** — limited world knowledge baked into weights
2. **Chunk retrieval misses** — wrong chunks retrieved → wrong context → wrong answer
3. **Context truncation** — long documents get cut to 600 words, may lose key info
4. **Repetition** — model repeats itself instead of generating new information

### Solutions

| Improvement | How | Impact |
|------------|-----|--------|
| **Better chunking** | Split by paragraphs/sections instead of fixed word count. Respect sentence boundaries | Chunks are more coherent → better retrieval |
| **Hybrid search** | Combine semantic search (embeddings) with keyword search (BM25) | Catches exact terms that embeddings miss |
| **Re-ranking** | After retrieving top-K chunks, re-rank them using a cross-encoder model | More relevant chunks sent to LLM |
| **Prompt engineering** | Add "Only answer from the context. If unsure, say so." | Reduces hallucination |
| **Lower temperature** | Currently 0.3 — could go to 0.1 for more deterministic answers | Less creative but more accurate |
| **Increase `repeat_penalty`** | Currently 1.2 — increase to 1.4-1.5 | Reduces repetitive output |
| **Overlap tuning** | Increase chunk overlap from 50 to 100 words | Better context continuity between chunks |
| **Metadata filtering** | Tag chunks with chapter/topic, filter by subject before search | Narrows search space, more relevant results |

### Model Alternatives for Better Accuracy

| Model | Size | Accuracy | Offline | Notes |
|-------|------|----------|---------|-------|
| BitNet 2B (current) | 1.2 GB | Moderate | Yes | Fastest, smallest |
| Phi-3 Mini 3.8B (Q4) | 2.2 GB | Good | Yes | Much better reasoning |
| Qwen2.5 3B (Q4) | 2 GB | Very Good | Yes | Strong multilingual |
| Llama 3.2 3B (Q4) | 2 GB | Good | Yes | Well-rounded |
| Gemma 2 2B (Q4) | 1.5 GB | Good | Yes | Google's compact model |

---

## 10. How to Make It More Lightweight

### Current Size Breakdown

```
Component                          Size        Required?
─────────────────────────────────────────────────────────
BitNet model (gguf)                1.2 GB      YES
Embedding model (roberta-large)    1.4 GB      YES (downloaded on first run)
PyTorch                            ~2.0 GB     YES (for embeddings)
Other Python deps                  ~0.5 GB     YES
Frontend (node_modules)            ~0.2 GB     YES (for web UI)
Build artifacts + source code      ~0.2 GB     NO
.git history                       ~0.1 GB     NO
─────────────────────────────────────────────────────────
Total                              ~5.6 GB
```

### Strategies to Reduce Size

| Strategy | Saves | Trade-off |
|----------|-------|-----------|
| **Switch embedding model to `all-MiniLM-L6-v2`** | ~1.3 GB | Slightly lower retrieval accuracy (still good) |
| **Use ONNX Runtime instead of PyTorch for embeddings** | ~1.8 GB | Requires converting model to ONNX format |
| **Pre-embed all documents, remove embedding model at runtime** | ~3.4 GB | Cannot upload new documents at runtime |
| **Ship model as separate download** | Installer is ~0.5 GB | User must download model on first run |
| **Remove unused build artifacts** | ~0.2 GB | Minimal savings |
| **Use a smaller LLM (SmolLM2 360M)** | ~0.9 GB | Significantly lower quality |

### Minimum Viable Size

| Configuration | Total Size |
|--------------|-----------|
| Current (full) | ~5.6 GB |
| With MiniLM + ONNX | ~2.5 GB |
| Pre-embedded (no runtime embedding) | ~1.5 GB |
| Absolute minimum (smaller model + pre-embedded) | ~0.8 GB |

---

## 11. File Structure

```
BitNet/
├── build/bin/Release/
│   ├── llama-server.exe          # HTTP inference server (USE THIS)
│   ├── llama-cli.exe             # CLI inference (single-shot only, -cnv crashes)
│   ├── llama-simple.exe          # Minimal inference (limited flags)
│   ├── llama.dll                 # Core library
│   └── ggml.dll                  # Tensor math library
│
├── models/BitNet-b1.58-2B-4T/
│   └── ggml-model-i2_s.gguf     # 1.2 GB model file
│
├── backend/
│   ├── app/
│   │   ├── main.py               # FastAPI app setup + CORS
│   │   ├── config.py             # All configuration (paths, ports, model settings)
│   │   ├── api/
│   │   │   ├── health.py         # GET /api/health
│   │   │   ├── documents.py      # POST/GET/DELETE /api/documents/*
│   │   │   └── query.py          # POST /api/query/ask
│   │   ├── models/
│   │   │   └── schemas.py        # Pydantic request/response models
│   │   └── services/
│   │       ├── bitnet_interface.py    # HTTP client for llama-server
│   │       ├── rag_engine.py          # RAG logic + general fallback
│   │       ├── embedding_service.py   # ChromaDB + sentence-transformers
│   │       └── document_processor.py  # PDF/DOCX/TXT extraction + chunking
│   ├── run.py                    # Entry point: starts Uvicorn server
│   ├── requirements.txt          # Python dependencies
│   └── .env                      # Environment variables
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx               # Main component with tab navigation
│   │   ├── main.jsx              # React entry point
│   │   ├── App.css               # Global styles
│   │   ├── api/
│   │   │   └── client.js         # API client (fetch with timeouts)
│   │   ├── pages/
│   │   │   ├── Upload.jsx        # Document upload page (drag & drop)
│   │   │   └── Query.jsx         # Question answering page
│   │   ├── components/
│   │   │   ├── QueryForm.jsx     # Question input form
│   │   │   └── ResultDisplay.jsx # Answer + sources display
│   │   └── styles/
│   │       ├── Upload.css
│   │       └── Query.css
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── .env                      # VITE_API_URL=http://localhost:8090
│
├── chat.py                       # Standalone terminal chat (uses llama-simple.exe)
├── documents/                    # Uploaded documents stored here
├── vector_db/                    # ChromaDB persistent storage
└── PROJECT_DOCUMENTATION.md      # This file
```

---

## 12. API Reference

### Base URL: `http://localhost:8090`

### Health Check
```
GET /api/health
Response: { "status": "healthy", "service": "Local RAG API", "version": "1.0.0" }
```

### Upload Document
```
POST /api/documents/upload
Content-Type: multipart/form-data
Body: file=<PDF|DOCX|TXT file>

Response: {
  "success": true,
  "message": "Document 'file.pdf' processed successfully",
  "filename": "file.pdf",
  "chunks_created": 42
}
```

### List Documents
```
GET /api/documents/list
Response: {
  "documents": [
    { "doc_id": "uuid", "filename": "file.pdf", "file_path": "...", "upload_date": "...", "chunk_count": 42 }
  ],
  "total_count": 1
}
```

### Delete Document
```
DELETE /api/documents/delete/{doc_id}
Response: { "success": true, "message": "Document uuid deleted" }
```

### Ask Question
```
POST /api/query/ask
Content-Type: application/json
Body: { "question": "What is photosynthesis?" }

Response: {
  "question": "What is photosynthesis?",
  "answer": "Photosynthesis is the process by which green plants...",
  "sources": [
    { "chunk_id": "...", "content": "...", "filename": "science.pdf", "file_path": "...", "chunk_index": 5 }
  ],
  "mode": "document",          // "document" = from uploaded docs, "general" = model knowledge
  "processing_time_seconds": 45.2
}
```

### Swagger UI
Open `http://localhost:8090/docs` in browser for interactive API documentation.

---

## 13. Configuration Reference

### Backend Config (`backend/app/config.py`)

| Setting | Default | Description |
|---------|---------|-------------|
| `MODEL_PATH` | `models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf` | Path to GGUF model file |
| `BINARY_PATH` | `build/bin/Release/llama-simple.exe` | Path to inference binary |
| `EMBEDDING_MODEL` | `all-roberta-large-v1` | Sentence-transformer model name |
| `MAX_CHUNK_SIZE` | `500` | Words per document chunk |
| `CHUNK_OVERLAP` | `50` | Word overlap between chunks |
| `TOP_K_RESULTS` | `3` | Number of chunks retrieved per query |
| `API_HOST` | `127.0.0.1` | API listen address |
| `API_PORT` | `8090` | API listen port |

### BitNet Interface (`backend/app/services/bitnet_interface.py`)

| Setting | Default | Description |
|---------|---------|-------------|
| `server_url` | `http://127.0.0.1:8081` | llama-server address |
| `max_tokens` | `100` | Max tokens to generate per answer |
| `temperature` | `0.3` | Randomness (lower = more deterministic) |
| `timeout` | `120` | HTTP request timeout in seconds |
| `repeat_penalty` | `1.2` | Penalty for repeated tokens |
| Context truncation | `600 words` | Max context words sent to model |

### llama-server Flags

| Flag | Value | Description |
|------|-------|-------------|
| `-m` | model path | GGUF model file |
| `--host` | `127.0.0.1` | Listen address |
| `--port` | `8081` | Listen port |
| `-c` | `2048` | Context window size (tokens) |
| `-t` | `4` | CPU threads |
| `-ngl` | `0` | GPU layers (0 = CPU only) |
| `-b` | `1` | Batch size |

---

## 14. Future Roadmap

### Short-term (Next Steps)
- [ ] Add streaming (SSE) for real-time token display
- [ ] Add query caching for repeated questions
- [ ] Add document deduplication check on upload
- [ ] Single startup script (one command to start all 3 processes)
- [ ] Auto-restart llama-server if it crashes

### Medium-term (Product Quality)
- [ ] Pre-embed documents at install time for zero-runtime embedding cost
- [ ] Switch to ONNX Runtime for embeddings (remove PyTorch dependency, save ~2 GB)
- [ ] Add conversation memory (multi-turn context in web UI)
- [ ] Add authentication for API access
- [ ] Package as single Windows installer (NSIS/Inno Setup)
- [ ] Test and optimize for smartpanel OPS hardware

### Long-term (Advanced Features)
- [ ] Hybrid search (semantic + keyword/BM25)
- [ ] Cross-encoder re-ranking for better chunk relevance
- [ ] Multi-modal support (images, tables from documents)
- [ ] Speech-to-text input for classroom use
- [ ] Fine-tune embeddings on domain-specific data
- [ ] Evaluate alternative models (Phi-3, Qwen2.5) for better accuracy

---

*Last updated: March 31, 2026*
*Built with BitNet 1.58-bit LLM | Microsoft Research*
