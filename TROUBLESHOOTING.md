# Troubleshooting Guide - Local RAG System

## Common Issues & Solutions

### Issue 1: Upload Hangs / Gets Stuck

**Symptoms:**
- Click upload, select file → nothing happens for 1-2 minutes
- Frontend shows no feedback

**Root Cause:**
The first time you upload a document, the `all-roberta-large-v1` embedding model (~300MB) is automatically downloaded from Hugging Face. This is a one-time operation.

**Solution:**

#### Option A: Pre-download the embedding model (Recommended - Do this once!)

```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows

# This downloads and caches the embedding model
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-roberta-large-v1')"
```

This takes 1-2 minutes, then all subsequent uploads will be fast.

#### Option B: Check backend logs

Monitor the backend terminal to see what's happening:

```bash
# Terminal 1
cd backend
source venv/bin/activate
python run.py
```

Look for log messages like:
```
[2026-03-31 12:00:00] INFO - sentence_transformers - Load pretrained SentenceTransformer...
[2026-03-31 12:00:00] INFO - sentence_transformers - Use pytorch device: cpu
[2026-03-31 12:01:00] INFO - __main__ - Embeddings generated successfully
```

These messages mean the system is working, just slow due to embedding model download.

---

### Issue 2: Query Returns No Answer

**Symptoms:**
- Ask a question → loading spinner forever or blank answer

**Root Cause:**
Same embedding model download issue on first query, OR the BitNet binary/model path is incorrect.

**Solution:**

#### Check 1: Verify BitNet files exist

```bash
# Check binary exists
ls -lh build/bin/Release/llama-simple.exe

# Check model exists
ls -lh models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf
```

Both should show file sizes. If not found:
- Rebuild BitNet: `python setup_env.py -md models/BitNet-b1.58-2B-4T -q i2_s`
- Or download model: `huggingface-cli download microsoft/BitNet-b1.58-2B-4T-gguf --local-dir models/BitNet-b1.58-2B-4T`

#### Check 2: Monitor backend logs during query

```bash
# In backend terminal, look for:
[2026-03-31 12:05:00] INFO - __main__ - Processing question: What is...
[2026-03-31 12:05:01] INFO - __main__ - Running BitNet inference (max_tokens=128)
[2026-03-31 12:05:05] INFO - __main__ - BitNet inference completed successfully
```

If you see errors:
- `FileNotFoundError: llama-simple.exe not found` → Binary path wrong
- `FileNotFoundError: model.gguf not found` → Model path wrong
- `Inference timeout` → Query took too long, try reducing `max_tokens` in `backend/app/services/bitnet_interface.py`

#### Check 3: Verify vector database has documents

```bash
# Check if documents were actually uploaded
curl http://localhost:8000/api/documents/list
```

Should return:
```json
{"documents": [{"doc_id": "...", "filename": "yourfile.pdf", "chunk_count": 10}], "total_count": 1}
```

If empty, no documents were successfully uploaded.

---

### Issue 3: Backend Won't Start

**Symptoms:**
```
ModuleNotFoundError: No module named 'sentence_transformers'
```

**Solution:**

```bash
cd backend

# Verify venv is activated
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# Start again
python run.py
```

---

### Issue 4: Frontend Shows "API Not Available"

**Symptoms:**
Frontend loads but can't upload or ask questions

**Solution:**

#### Check 1: Verify backend is running

```bash
curl http://localhost:8000/api/health
```

Should return: `{"status": "ok"}`

If fails, start backend:
```bash
cd backend
source venv/bin/activate
python run.py
```

#### Check 2: Verify frontend API URL

Check `frontend/.env`:
```
VITE_API_URL=http://localhost:8000
```

Should match where backend is running. If backend is on different port, update this.

#### Check 3: Check CORS isn't blocking

Look at browser console (F12 → Console tab) for CORS errors. If you see CORS errors:
- Verify backend is listening on correct host/port
- Update `allow_origins` in `backend/app/main.py` if needed

---

### Issue 5: Slow on Low-End Computer

**Symptoms:**
Everything works but is very slow (takes 5+ minutes per query)

**Solution:**

Edit `backend/app/services/bitnet_interface.py`:
```python
self.max_tokens = 128  # ← Reduce to 64 or 32 for faster (shorter) answers
```

Or edit `backend/app/config.py`:
```python
MAX_CHUNK_SIZE = 500  # ← Reduce to 300-400 for faster processing
TOP_K_RESULTS = 3     # ← Reduce to 1-2 to search fewer documents
```

---

## Performance Tips

| Action | Impact | Time Saved |
|--------|--------|-----------|
| Pre-download embedding model | First upload/query won't hang | 1-2 min |
| Reduce `max_tokens` from 128→64 | Shorter answers, less inference time | 30-60 sec per query |
| Reduce `TOP_K_RESULTS` from 3→1 | Fewer chunks to search | 10-20 sec per query |
| Reduce `MAX_CHUNK_SIZE` from 500→300 | Faster chunking | 5-10 sec per upload |
| Upload smaller files | Less text to embed | 30-60 sec per upload |

---

## Debug Commands

```bash
# Check backend health
curl http://localhost:8000/api/health

# List all documents
curl http://localhost:8000/api/documents/list

# Check file paths
echo $HOME  # Find home directory
pwd        # Current directory
ls backend/.env  # Check if env file exists

# Run tests
cd backend
pytest tests/ -v

# Check BitNet binary works
./build/bin/Release/llama-simple.exe -h

# Check embedding model is cached
python -c "import torch; print(torch.hub.list_dir('.cache/torch/'))"
```

---

## Still Having Issues?

1. **Check backend logs** - They show exactly what's happening
2. **Check browser console** (F12) - Frontend errors are logged there
3. **Check file paths** - Ensure BitNet binary and model files exist
4. **Check ports** - Ensure 8000 (backend) and 5173 (frontend) are free

If you're still stuck:
- Note the exact error message from the logs
- Verify file paths match your system
- Try the "pre-download embedding model" step
