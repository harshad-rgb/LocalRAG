# Local RAG System - Setup Instructions

## Prerequisites

- Python 3.9+
- Node.js 16+
- BitNet built and working (with llama-simple binary)
- BitNet model downloaded (BitNet-b1.58-2B-4T-gguf)

## Backend Setup

### 1. Create virtual environment

```bash
cd backend
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Linux/Mac:
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment

Copy `.env.example` to `.env` and update paths if needed:

```bash
cp .env.example .env
```

Edit `.env` and ensure paths point to your BitNet installation.

### 4. Run backend server

```bash
python run.py
```

The backend will start at `http://localhost:8000`

Check health: `curl http://localhost:8000/api/health`

## Frontend Setup

### 1. Install dependencies

```bash
cd frontend
npm install
```

### 2. Configure environment

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Make sure `VITE_API_URL=http://localhost:8000`

### 3. Run development server

```bash
npm run dev
```

The frontend will start at `http://localhost:5173`

## Using the System

1. Open `http://localhost:5173` in your browser
2. Go to "Upload Documents" tab
3. Upload PDF, DOCX, or TXT files
4. Switch to "Ask Questions" tab
5. Type a question and submit
6. The system will retrieve relevant chunks and generate an answer

## Testing

### Backend tests

```bash
cd backend
pytest tests/ -v
```

### API endpoints

- `GET /api/health` - Health check
- `POST /api/documents/upload` - Upload document
- `GET /api/documents/list` - List documents
- `DELETE /api/documents/delete/{doc_id}` - Delete document
- `POST /api/query/ask` - Ask a question

## Troubleshooting

### BitNet binary not found

Make sure the path in `.env` matches your BitNet build output:
- Windows: `build/bin/Release/llama-simple.exe`
- Linux/Mac: `build/bin/llama-simple`

### Model file not found

Download the model first:

```bash
huggingface-cli download microsoft/BitNet-b1.58-2B-4T-gguf --local-dir models/BitNet-b1.58-2B-4T
```

### Port already in use

Change the port in `backend/.env`:

```
API_PORT=8001
```

And update `frontend/.env`:

```
VITE_API_URL=http://localhost:8001
```

### Slow inference on low-end computer

- Reduce `max_tokens` in `backend/app/services/bitnet_interface.py`
- Reduce `top_k` chunks retrieved in `backend/app/services/rag_engine.py`
- Use smaller chunks in `backend/app/config.py`
