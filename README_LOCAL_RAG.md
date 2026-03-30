# Local RAG System for Classroom AI

A modular, local Retrieval-Augmented Generation (RAG) system built with FastAPI, React, and BitNet 1.58-bit LLM for classroom applications.

## Features

- **Document Management**: Upload and manage PDF, DOCX, and TXT files
- **Semantic Search**: Retrieve relevant content using high-accuracy embeddings (all-roberta-large-v1)
- **Local Inference**: Generate answers using BitNet 1.58-bit LLM (completely offline)
- **Source References**: Every answer includes references to source documents
- **Web Interface**: Clean, user-friendly React web application
- **No External APIs**: Everything runs locally on your computer

## Architecture

The system consists of three main components:

### 1. FastAPI Backend (`backend/`)
- Handles document ingestion and processing
- Manages vector embeddings and Chroma vector database
- Implements RAG engine for retrieval and answer generation
- Interfaces with BitNet for LLM inference

### 2. React Frontend (`frontend/`)
- User interface for uploading documents
- Query interface for asking questions
- Displays answers with source references
- Real-time feedback on upload and query status

### 3. Local Infrastructure
- **Vector Database**: Chroma (persisted to disk)
- **Embeddings**: Sentence-Transformers (all-roberta-large-v1)
- **LLM**: BitNet 1.58-bit (existing BitNet.cpp installation)

## Quick Start

See [SETUP_INSTRUCTIONS.md](./SETUP_INSTRUCTIONS.md) for detailed setup guide.

**TL;DR:**

```bash
# Backend (Terminal 1)
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python run.py

# Frontend (Terminal 2)
cd frontend
npm install
npm run dev
```

Then open `http://localhost:5173` in your browser.

## API Endpoints

### Documents
- `POST /api/documents/upload` - Upload a document (multipart form data)
- `GET /api/documents/list` - List all uploaded documents
- `DELETE /api/documents/delete/{doc_id}` - Delete a document

### Query
- `POST /api/query/ask` - Ask a question
  ```json
  {
    "question": "What is photosynthesis?"
  }
  ```

### Health
- `GET /api/health` - API health check

## Supported Document Formats

- **PDF** (.pdf) - Extracted using PyPDF2
- **DOCX** (.docx) - Extracted using python-docx
- **Text** (.txt) - Plain text files

## How It Works

1. **Upload**: User uploads a document via web interface
2. **Processing**:
   - Document is parsed to extract text
   - Text is split into ~500-token chunks with overlap
   - Embeddings generated using all-roberta-large-v1 model
   - Chunks and embeddings stored in Chroma vector DB
3. **Query**:
   - User submits a question
   - System searches vector DB for top-3 most relevant chunks
   - Chunks are formatted with the question as prompt
   - BitNet generates an answer based on the context
   - Answer is displayed with source references

## Configuration

Key settings in `backend/app/config.py`:

```python
MAX_CHUNK_SIZE = 500      # Tokens per chunk
CHUNK_OVERLAP = 50        # Token overlap between chunks
TOP_K_RESULTS = 3         # Number of chunks to retrieve
EMBEDDING_MODEL = "all-roberta-large-v1"  # High-accuracy model
```

Adjust these based on your computer's capabilities and response time preferences.

## Performance Tips

For low-end computers:
- Reduce `MAX_CHUNK_SIZE` to 300-400 tokens
- Reduce `TOP_K_RESULTS` to 1-2
- Reduce `max_tokens` in BitNet generation (change in `bitnet_interface.py`)
- Use fewer, smaller documents initially

## File Structure

```
LocalLLM/BitNet/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── main.py            # FastAPI app
│   │   ├── config.py          # Configuration
│   │   ├── api/               # API endpoints
│   │   ├── services/          # Business logic
│   │   └── models/            # Data models
│   ├── tests/                 # Unit and integration tests
│   ├── requirements.txt       # Python dependencies
│   └── run.py                 # Server startup script
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── pages/             # Page components
│   │   ├── components/        # Reusable components
│   │   └── api/               # API client
│   ├── package.json           # Node dependencies
│   └── vite.config.js         # Vite configuration
├── SETUP_INSTRUCTIONS.md      # Detailed setup guide
└── README_LOCAL_RAG.md        # This file
```

## Testing

Run backend tests:
```bash
cd backend
pytest tests/ -v
```

## Troubleshooting

**Q: Backend won't start, "module not found" error**
A: Make sure virtual environment is activated and dependencies installed
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

**Q: Frontend shows "API not available"**
A: Make sure backend is running on http://localhost:8000
   Check `frontend/.env` has correct API_URL

**Q: BitNet inference is very slow**
A: This is normal on low-end computers. You can:
   - Reduce chunk size and top_k results
   - Reduce max_tokens in generation
   - Increase number of threads (adjust `-t` flag in bitnet_interface.py)

**Q: Embeddings taking forever**
A: The first time downloading the embedding model takes time
   Subsequent queries will be fast. Consider downloading the model separately:
   ```bash
   from sentence_transformers import SentenceTransformer
   model = SentenceTransformer('all-roberta-large-v1')
   ```

## Future Enhancements

Planned features for future versions:
- Real-time speech-to-text captioning
- Classroom meeting notes auto-summarization
- Conversation context memory
- Custom fine-tuning of embeddings
- Multi-modal document support (images, tables)

## License

Same as BitNet project (MIT)

## Contributing

This is a demonstration system. Feel free to extend and modify for your needs!
