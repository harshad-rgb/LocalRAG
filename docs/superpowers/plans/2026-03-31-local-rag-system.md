# Local RAG System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a modular Local RAG system (FastAPI backend + React frontend) that ingests documents, retrieves relevant content, generates answers using BitNet, and displays results with source references.

**Architecture:** Three-tier system — FastAPI backend handles document processing, embedding generation, and RAG logic; local Chroma vector DB stores embeddings; React frontend provides web UI for upload and querying. All components run locally with no external API calls.

**Tech Stack:**
- Backend: FastAPI, Python 3.9+
- Frontend: React 18, Vite
- Vector DB: Chroma (in-memory with disk persistence)
- Embeddings: Hugging Face `all-roberta-large-v1`
- Document Parsing: PyPDF2 (PDF), python-docx (DOCX), plain text
- LLM Integration: BitNet via existing subprocess interface

---

## File Structure

```
LocalLLM/BitNet/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app entry point
│   │   ├── config.py               # Configuration (model paths, ports, etc.)
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── documents.py        # Document upload/management endpoints
│   │   │   ├── query.py            # Query/RAG endpoints
│   │   │   └── health.py           # Health check endpoint
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── document_processor.py   # Parse PDFs, docx, txt
│   │   │   ├── embedding_service.py    # Generate embeddings, manage vector DB
│   │   │   ├── rag_engine.py           # Retrieve chunks and format for LLM
│   │   │   └── bitnet_interface.py     # Interface with BitNet subprocess
│   │   └── models/
│   │       ├── __init__.py
│   │       └── schemas.py          # Pydantic models for API requests/responses
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_document_processor.py
│   │   ├── test_embedding_service.py
│   │   ├── test_rag_engine.py
│   │   └── test_bitnet_interface.py
│   ├── requirements.txt
│   ├── .env.example
│   └── run.py                      # Script to start backend server
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── main.jsx
│   │   ├── pages/
│   │   │   ├── Upload.jsx          # Document upload page
│   │   │   └── Query.jsx           # Query/search page
│   │   ├── components/
│   │   │   ├── DocumentList.jsx    # List uploaded documents
│   │   │   ├── QueryForm.jsx       # Search bar + submit button
│   │   │   └── ResultDisplay.jsx   # Display answer + references
│   │   └── api/
│   │       └── client.js           # API client (fetch wrapper)
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── docs/superpowers/plans/
│   └── 2026-03-31-local-rag-system.md  # This file
```

---

## Task Breakdown

### Task 1: Initialize Backend Project Structure

**Files:**
- Create: `backend/app/__init__.py`
- Create: `backend/app/config.py`
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/schemas.py`
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/services/__init__.py`
- Create: `backend/requirements.txt`
- Create: `backend/.env.example`
- Create: `backend/run.py`

- [ ] **Step 1: Create backend directory structure**

```bash
mkdir -p backend/app/api
mkdir -p backend/app/services
mkdir -p backend/app/models
mkdir -p backend/tests
```

- [ ] **Step 2: Create `backend/app/config.py` with configuration**

```python
import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
BITNET_DIR = BASE_DIR  # Assuming backend is in BitNet folder
MODEL_PATH = os.getenv(
    "BITNET_MODEL_PATH",
    str(BITNET_DIR / "models" / "BitNet-b1.58-2B-4T" / "ggml-model-i2_s.gguf")
)
BINARY_PATH = os.getenv(
    "BITNET_BINARY_PATH",
    str(BITNET_DIR / "build" / "bin" / "Release" / "llama-simple.exe")
)
DOCUMENTS_DIR = BASE_DIR / "documents"
VECTOR_DB_DIR = BASE_DIR / "vector_db"

# API
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))

# Embedding Model
EMBEDDING_MODEL = "all-roberta-large-v1"

# Document Processing
MAX_CHUNK_SIZE = 500  # tokens
CHUNK_OVERLAP = 50    # tokens

# RAG
TOP_K_RESULTS = 3

# Ensure directories exist
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
```

- [ ] **Step 3: Create `backend/app/models/__init__.py`**

```python
# Empty file to make models a package
```

- [ ] **Step 4: Create `backend/app/models/schemas.py` with Pydantic models**

```python
from pydantic import BaseModel
from typing import List, Optional

class DocumentMetadata(BaseModel):
    filename: str
    file_path: str
    upload_date: str
    chunk_count: int

class DocumentUploadResponse(BaseModel):
    success: bool
    message: str
    filename: str
    chunks_created: int

class SearchResult(BaseModel):
    chunk_id: str
    content: str
    filename: str
    file_path: str

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[SearchResult]
    processing_time_seconds: float

class DocumentListResponse(BaseModel):
    documents: List[DocumentMetadata]
    total_count: int
```

- [ ] **Step 5: Create `backend/app/api/__init__.py`**

```python
# Empty file to make api a package
```

- [ ] **Step 6: Create `backend/app/services/__init__.py`**

```python
# Empty file to make services a package
```

- [ ] **Step 7: Create `backend/requirements.txt`**

```
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
PyPDF2==3.0.1
python-docx==0.8.11
chromadb==0.4.24
sentence-transformers==2.2.2
torch==2.1.1
numpy==1.24.3
python-multipart==0.0.6
python-dotenv==1.0.0
```

- [ ] **Step 8: Create `backend/.env.example`**

```
BITNET_MODEL_PATH=models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf
BITNET_BINARY_PATH=build/bin/Release/llama-simple.exe
API_HOST=0.0.0.0
API_PORT=8000
```

- [ ] **Step 9: Create `backend/app/__init__.py`**

```python
# Empty file to make app a package
```

- [ ] **Step 10: Create `backend/run.py` to start the server**

```python
import uvicorn
from app.config import API_HOST, API_PORT
from app.main import app

if __name__ == "__main__":
    uvicorn.run(app, host=API_HOST, port=API_PORT, reload=True)
```

- [ ] **Step 11: Commit**

```bash
git add backend/
git commit -m "feat: initialize backend project structure with FastAPI setup"
```

---

### Task 2: Create FastAPI Main App with CORS

**Files:**
- Create: `backend/app/main.py`

- [ ] **Step 1: Create `backend/app/main.py` with FastAPI app**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import health, documents, query

app = FastAPI(
    title="Local RAG API",
    description="Local RAG system for classroom AI",
    version="1.0.0"
)

# Enable CORS for React frontend (localhost:5173 during dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(documents.router)
app.include_router(query.router)
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/main.py
git commit -m "feat: create FastAPI main app with CORS configuration"
```

---

### Task 3: Implement Document Processor (PDF, DOCX, TXT)

**Files:**
- Create: `backend/app/services/document_processor.py`
- Create: `backend/tests/test_document_processor.py`

- [ ] **Step 1: Write test for document processor**

```python
import pytest
import tempfile
from pathlib import Path
from app.services.document_processor import DocumentProcessor

@pytest.fixture
def processor():
    return DocumentProcessor()

def test_process_txt_file(processor):
    """Test plain text file processing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("This is a test document.\nWith multiple lines.\nFor testing.")
        f.flush()

        text = processor.extract_text(f.name)

        assert "This is a test document" in text
        assert "With multiple lines" in text
        assert len(text) > 0

        Path(f.name).unlink()

def test_chunk_text(processor):
    """Test text chunking with overlap."""
    text = "word " * 1000  # 1000 words for testing
    chunks = processor.chunk_text(text, chunk_size=100, overlap=10)

    assert len(chunks) > 0
    assert len(chunks[0]) <= 150  # Rough check: should be around chunk_size

    if len(chunks) > 1:
        # Verify overlap exists
        assert chunks[0].split()[-10:] == chunks[1].split()[:10]

def test_unsupported_format(processor):
    """Test that unsupported formats raise ValueError."""
    with pytest.raises(ValueError):
        processor.extract_text("document.xyz")
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd backend
pytest tests/test_document_processor.py -v
```

Expected output: `test_process_txt_file FAILED`, `test_chunk_text FAILED`, `test_unsupported_format FAILED` (functions not yet implemented)

- [ ] **Step 3: Create `backend/app/services/document_processor.py`**

```python
from pathlib import Path
from typing import List
import PyPDF2
from docx import Document as DocxDocument

class DocumentProcessor:
    """Handles document parsing and chunking."""

    SUPPORTED_FORMATS = {'.txt', '.pdf', '.docx'}

    def extract_text(self, file_path: str) -> str:
        """Extract text from document. Supports .txt, .pdf, .docx."""
        file_path = Path(file_path)
        suffix = file_path.suffix.lower()

        if suffix == '.txt':
            return self._extract_txt(file_path)
        elif suffix == '.pdf':
            return self._extract_pdf(file_path)
        elif suffix == '.docx':
            return self._extract_docx(file_path)
        else:
            raise ValueError(f"Unsupported format: {suffix}. Supported: {self.SUPPORTED_FORMATS}")

    def _extract_txt(self, file_path: Path) -> str:
        """Extract text from .txt file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    def _extract_pdf(self, file_path: Path) -> str:
        """Extract text from .pdf file."""
        text = []
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text.append(page.extract_text())
        return '\n'.join(text)

    def _extract_docx(self, file_path: Path) -> str:
        """Extract text from .docx file."""
        doc = DocxDocument(file_path)
        text = []
        for paragraph in doc.paragraphs:
            text.append(paragraph.text)
        return '\n'.join(text)

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks (by word count, not character count).

        Args:
            text: Input text to chunk
            chunk_size: Target size per chunk (in words)
            overlap: Number of words to overlap between chunks

        Returns:
            List of text chunks
        """
        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            if chunk_words:
                chunks.append(' '.join(chunk_words))

        return chunks
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd backend
pytest tests/test_document_processor.py -v
```

Expected output: All tests PASSED

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/document_processor.py backend/tests/test_document_processor.py
git commit -m "feat: implement document processor for PDF, DOCX, and TXT files"
```

---

### Task 4: Implement Embedding Service with Chroma Vector DB

**Files:**
- Create: `backend/app/services/embedding_service.py`
- Create: `backend/tests/test_embedding_service.py`

- [ ] **Step 1: Write test for embedding service**

```python
import pytest
import tempfile
from pathlib import Path
from app.services.embedding_service import EmbeddingService

@pytest.fixture
def embedding_service():
    """Create embedding service with temporary DB."""
    with tempfile.TemporaryDirectory() as temp_dir:
        service = EmbeddingService(db_path=temp_dir)
        yield service
        service.close()

def test_add_document(embedding_service):
    """Test adding document chunks to vector DB."""
    chunks = [
        "This is the first chunk of text.",
        "This is the second chunk of text.",
        "This is the third chunk of text."
    ]

    doc_id = embedding_service.add_document(
        filename="test.txt",
        file_path="/path/to/test.txt",
        chunks=chunks
    )

    assert doc_id is not None
    assert len(doc_id) > 0

def test_query_similar(embedding_service):
    """Test semantic search query."""
    chunks = [
        "The sky is blue and vast.",
        "The ocean is deep and blue.",
        "Programming is fun and challenging."
    ]

    embedding_service.add_document(
        filename="test.txt",
        file_path="/path/to/test.txt",
        chunks=chunks
    )

    results = embedding_service.query("How blue is the sky?", top_k=2)

    assert len(results) > 0
    assert len(results) <= 2
    # First result should be about sky/blue (not programming)
    assert any("blue" in r.get("content", "").lower() for r in results)

def test_get_all_documents(embedding_service):
    """Test retrieving all documents."""
    chunks1 = ["Document one chunk one.", "Document one chunk two."]
    chunks2 = ["Document two chunk one."]

    embedding_service.add_document("doc1.txt", "/path/doc1.txt", chunks1)
    embedding_service.add_document("doc2.txt", "/path/doc2.txt", chunks2)

    docs = embedding_service.get_all_documents()

    assert len(docs) == 2
    assert any(d["filename"] == "doc1.txt" for d in docs)
    assert any(d["filename"] == "doc2.txt" for d in docs)

def test_delete_document(embedding_service):
    """Test deleting a document."""
    chunks = ["Test chunk one.", "Test chunk two."]
    doc_id = embedding_service.add_document("test.txt", "/path/test.txt", chunks)

    embedding_service.delete_document(doc_id)

    docs = embedding_service.get_all_documents()
    assert len(docs) == 0
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd backend
pytest tests/test_embedding_service.py -v
```

Expected output: Tests FAILED (EmbeddingService not yet implemented)

- [ ] **Step 3: Create `backend/app/services/embedding_service.py`**

```python
from pathlib import Path
from typing import List, Dict, Optional
import chromadb
from sentence_transformers import SentenceTransformer
from uuid import uuid4

class EmbeddingService:
    """Manages embeddings and vector database using Chroma."""

    def __init__(self, db_path: str, model_name: str = "all-roberta-large-v1"):
        """
        Initialize embedding service.

        Args:
            db_path: Path to store Chroma database
            model_name: Hugging Face model for embeddings
        """
        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)

        # Initialize Chroma client (persistent storage)
        self.client = chromadb.PersistentClient(path=str(self.db_path))

        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

        # Load embedding model
        self.model = SentenceTransformer(model_name)

    def add_document(
        self,
        filename: str,
        file_path: str,
        chunks: List[str]
    ) -> str:
        """
        Add document chunks to vector DB.

        Args:
            filename: Name of the document
            file_path: Full path to document
            chunks: List of text chunks

        Returns:
            Document ID (UUID)
        """
        doc_id = str(uuid4())

        # Generate embeddings for all chunks
        embeddings = self.model.encode(chunks).tolist()

        # Prepare metadata for each chunk
        metadatas = [
            {
                "filename": filename,
                "file_path": file_path,
                "chunk_index": i,
                "doc_id": doc_id
            }
            for i in range(len(chunks))
        ]

        # Generate unique IDs for each chunk
        chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]

        # Add to Chroma collection
        self.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )

        return doc_id

    def query(self, query_text: str, top_k: int = 3) -> List[Dict]:
        """
        Search for similar chunks using semantic similarity.

        Args:
            query_text: Question or search query
            top_k: Number of results to return

        Returns:
            List of dicts with keys: content, filename, file_path, chunk_id
        """
        # Generate embedding for query
        query_embedding = self.model.encode([query_text])[0].tolist()

        # Search in Chroma
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        # Format results
        formatted_results = []
        if results and results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i]
                formatted_results.append({
                    'chunk_id': results['ids'][0][i],
                    'content': doc,
                    'filename': metadata['filename'],
                    'file_path': metadata['file_path'],
                    'chunk_index': metadata['chunk_index']
                })

        return formatted_results

    def get_all_documents(self) -> List[Dict]:
        """
        Get metadata for all documents in the collection.

        Returns:
            List of document metadata dicts
        """
        # Get all documents (this retrieves metadata)
        all_data = self.collection.get()

        # Group by document
        docs_dict = {}
        if all_data and all_data['metadatas']:
            for metadata in all_data['metadatas']:
                doc_id = metadata['doc_id']
                if doc_id not in docs_dict:
                    docs_dict[doc_id] = {
                        'doc_id': doc_id,
                        'filename': metadata['filename'],
                        'file_path': metadata['file_path'],
                        'chunk_count': 0
                    }
                docs_dict[doc_id]['chunk_count'] += 1

        return list(docs_dict.values())

    def delete_document(self, doc_id: str) -> bool:
        """
        Delete all chunks of a document.

        Args:
            doc_id: Document ID to delete

        Returns:
            True if successful
        """
        # Get all chunk IDs for this document
        all_data = self.collection.get()

        chunk_ids_to_delete = []
        if all_data and all_data['metadatas']:
            for i, metadata in enumerate(all_data['metadatas']):
                if metadata.get('doc_id') == doc_id:
                    chunk_ids_to_delete.append(all_data['ids'][i])

        # Delete chunks
        if chunk_ids_to_delete:
            self.collection.delete(ids=chunk_ids_to_delete)

        return True

    def close(self):
        """Close the database connection."""
        # Chroma auto-persists, but we can explicitly close if needed
        pass
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd backend
pytest tests/test_embedding_service.py -v
```

Expected output: All tests PASSED

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/embedding_service.py backend/tests/test_embedding_service.py
git commit -m "feat: implement embedding service with Chroma vector database"
```

---

### Task 5: Implement BitNet Interface

**Files:**
- Create: `backend/app/services/bitnet_interface.py`
- Create: `backend/tests/test_bitnet_interface.py`

- [ ] **Step 1: Write test for BitNet interface**

```python
import pytest
from unittest.mock import patch, MagicMock
from app.services.bitnet_interface import BitNetInterface

@pytest.fixture
def bitnet_interface():
    return BitNetInterface(
        model_path="models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf",
        binary_path="build/bin/Release/llama-simple.exe"
    )

def test_generate_answer(bitnet_interface):
    """Test answer generation with mocked subprocess."""
    with patch('subprocess.run') as mock_run:
        # Mock subprocess output
        mock_process = MagicMock()
        mock_process.stdout = b"This is a test answer."
        mock_run.return_value = mock_process

        answer = bitnet_interface.generate_answer(
            question="What is Python?",
            context="Python is a programming language."
        )

        assert answer is not None
        assert isinstance(answer, str)
        assert len(answer) > 0

def test_format_prompt(bitnet_interface):
    """Test prompt formatting."""
    question = "What is AI?"
    context = "AI stands for Artificial Intelligence."

    prompt = bitnet_interface._format_prompt(question, context)

    assert question in prompt
    assert context in prompt
    assert isinstance(prompt, str)

def test_valid_initialization(bitnet_interface):
    """Test that interface initializes with valid paths."""
    assert bitnet_interface.model_path is not None
    assert bitnet_interface.binary_path is not None
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd backend
pytest tests/test_bitnet_interface.py -v
```

Expected output: Tests FAILED (BitNetInterface not yet implemented)

- [ ] **Step 3: Create `backend/app/services/bitnet_interface.py`**

```python
import subprocess
import os
import re
from pathlib import Path
from typing import Optional

class BitNetInterface:
    """Interface for BitNet inference."""

    def __init__(self, model_path: str, binary_path: str):
        """
        Initialize BitNet interface.

        Args:
            model_path: Path to GGUF model file
            binary_path: Path to llama-simple or llama-cli binary
        """
        self.model_path = model_path
        self.binary_path = binary_path
        self.max_tokens = 256
        self.temperature = 0.7

    def generate_answer(
        self,
        question: str,
        context: str,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate answer using BitNet.

        Args:
            question: User's question
            context: Retrieved document chunks for context
            max_tokens: Max tokens to generate (defaults to 256)

        Returns:
            Generated answer
        """
        if max_tokens is None:
            max_tokens = self.max_tokens

        # Format prompt with context
        prompt = self._format_prompt(question, context)

        # Build command
        command = [
            self.binary_path,
            '-m', self.model_path,
            '-n', str(max_tokens),
            '-p', prompt,
            '-t', '4',  # Use 4 threads (adjust based on system)
            '--temp', str(self.temperature),
            '-ngl', '0'  # No GPU offload
        ]

        try:
            # Run inference
            result = subprocess.run(
                command,
                capture_output=True,
                timeout=60,
                text=True
            )

            output = result.stdout

            # Clean output
            answer = self._extract_answer(output)

            return answer

        except subprocess.TimeoutExpired:
            return "Error: Inference timeout (60 seconds exceeded)"
        except FileNotFoundError:
            return f"Error: Binary not found at {self.binary_path}"
        except Exception as e:
            return f"Error during inference: {str(e)}"

    def _format_prompt(self, question: str, context: str) -> str:
        """
        Format prompt for BitNet with context.

        Args:
            question: User question
            context: Retrieved document context

        Returns:
            Formatted prompt
        """
        prompt = f"""Use the following context to answer the question.

Context:
{context}

Question: {question}

Answer:"""
        return prompt

    def _extract_answer(self, output: str) -> str:
        """
        Extract clean answer from BitNet output.

        Args:
            output: Raw output from BitNet

        Returns:
            Cleaned answer
        """
        # Remove special tokens
        output = re.sub(r'<\|[^|]*\|>', '', output)

        # Remove quotes if wrapped
        output = output.strip()
        if output.startswith('"') and output.endswith('"'):
            output = output[1:-1]

        # Find the "Answer:" label and take everything after it
        if "Answer:" in output:
            answer = output.split("Answer:", 1)[-1].strip()
        else:
            answer = output

        # Detect and cut off repetitive patterns
        match = re.search(r'(.{3,40}?)\s*(\1\s*){2,}', answer)
        if match:
            answer = answer[:match.start()].strip()

        return answer
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd backend
pytest tests/test_bitnet_interface.py -v
```

Expected output: All tests PASSED

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/bitnet_interface.py backend/tests/test_bitnet_interface.py
git commit -m "feat: implement BitNet interface for answer generation"
```

---

### Task 6: Implement RAG Engine

**Files:**
- Create: `backend/app/services/rag_engine.py`
- Create: `backend/tests/test_rag_engine.py`

- [ ] **Step 1: Write test for RAG engine**

```python
import pytest
import tempfile
from app.services.rag_engine import RAGEngine
from app.services.embedding_service import EmbeddingService
from app.services.bitnet_interface import BitNetInterface
from unittest.mock import MagicMock, patch

@pytest.fixture
def rag_engine():
    """Create RAG engine with mocked components."""
    with tempfile.TemporaryDirectory() as temp_dir:
        embedding_service = EmbeddingService(db_path=temp_dir)
        bitnet_interface = BitNetInterface(
            model_path="test_model.gguf",
            binary_path="test_binary"
        )
        engine = RAGEngine(embedding_service, bitnet_interface)
        yield engine
        embedding_service.close()

def test_retrieve_context(rag_engine):
    """Test context retrieval."""
    # Add test documents to embedding service
    chunks = [
        "Python is a programming language.",
        "JavaScript is used for web development.",
        "Data science uses Python extensively."
    ]
    rag_engine.embedding_service.add_document("test.txt", "/path/test.txt", chunks)

    context = rag_engine._retrieve_context("What is Python?", top_k=2)

    assert len(context) > 0
    assert "Python" in context

def test_answer_question(rag_engine):
    """Test end-to-end question answering."""
    # Add test documents
    chunks = [
        "The Earth orbits the Sun.",
        "The Moon orbits the Earth.",
        "Mars is the red planet."
    ]
    rag_engine.embedding_service.add_document("space.txt", "/path/space.txt", chunks)

    with patch.object(rag_engine.bitnet_interface, 'generate_answer') as mock_gen:
        mock_gen.return_value = "The Earth orbits the Sun."

        response = rag_engine.answer_question("What does Earth orbit?")

        assert response['answer'] is not None
        assert response['sources'] is not None
        assert len(response['sources']) > 0
        assert response['question'] == "What does Earth orbit?"
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd backend
pytest tests/test_rag_engine.py -v
```

Expected output: Tests FAILED (RAGEngine not yet implemented)

- [ ] **Step 3: Create `backend/app/services/rag_engine.py`**

```python
from typing import List, Dict, Optional
import time
from app.services.embedding_service import EmbeddingService
from app.services.bitnet_interface import BitNetInterface

class RAGEngine:
    """Retrieval-Augmented Generation engine."""

    def __init__(
        self,
        embedding_service: EmbeddingService,
        bitnet_interface: BitNetInterface,
        top_k: int = 3
    ):
        """
        Initialize RAG engine.

        Args:
            embedding_service: Vector DB and embeddings
            bitnet_interface: BitNet inference interface
            top_k: Number of chunks to retrieve per query
        """
        self.embedding_service = embedding_service
        self.bitnet_interface = bitnet_interface
        self.top_k = top_k

    def answer_question(self, question: str) -> Dict:
        """
        Answer a question using RAG.

        Args:
            question: User's question

        Returns:
            Dict with 'answer', 'sources', 'question', 'processing_time_seconds'
        """
        start_time = time.time()

        # Retrieve relevant context
        sources = self.embedding_service.query(question, top_k=self.top_k)
        context = self._retrieve_context(question, top_k=self.top_k)

        # Generate answer
        if context.strip():
            answer = self.bitnet_interface.generate_answer(
                question=question,
                context=context
            )
        else:
            answer = "No relevant documents found. Please upload relevant materials first."

        processing_time = time.time() - start_time

        return {
            'question': question,
            'answer': answer,
            'sources': sources,
            'processing_time_seconds': round(processing_time, 2)
        }

    def _retrieve_context(self, question: str, top_k: int = 3) -> str:
        """
        Retrieve context from vector DB as formatted string.

        Args:
            question: Query
            top_k: Number of chunks to retrieve

        Returns:
            Formatted context string
        """
        results = self.embedding_service.query(question, top_k=top_k)

        if not results:
            return ""

        context_parts = []
        for i, result in enumerate(results, 1):
            context_parts.append(f"[Document {i}: {result['filename']}]\n{result['content']}")

        return "\n\n".join(context_parts)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
cd backend
pytest tests/test_rag_engine.py -v
```

Expected output: All tests PASSED

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/rag_engine.py backend/tests/test_rag_engine.py
git commit -m "feat: implement RAG engine for question answering"
```

---

### Task 7: Implement API Endpoints (Documents)

**Files:**
- Create: `backend/app/api/documents.py`

- [ ] **Step 1: Create `backend/app/api/documents.py`**

```python
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import os
from pathlib import Path
from app.config import DOCUMENTS_DIR, TOP_K_RESULTS
from app.models.schemas import DocumentUploadResponse, DocumentListResponse, DocumentMetadata
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import EmbeddingService
from datetime import datetime

router = APIRouter(prefix="/api/documents", tags=["documents"])

# Initialize services (in production, use dependency injection or global state)
document_processor = DocumentProcessor()
embedding_service = EmbeddingService(db_path=str(DOCUMENTS_DIR.parent / "vector_db"))

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a document.

    Supported formats: PDF, DOCX, TXT
    """
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in {'.pdf', '.docx', '.txt'}:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format: {file_ext}. Supported: .pdf, .docx, .txt"
        )

    try:
        # Save uploaded file
        file_path = DOCUMENTS_DIR / file.filename
        with open(file_path, 'wb') as f:
            contents = await file.read()
            f.write(contents)

        # Extract text
        text = document_processor.extract_text(str(file_path))

        # Chunk text
        from app.config import MAX_CHUNK_SIZE, CHUNK_OVERLAP
        chunks = document_processor.chunk_text(
            text,
            chunk_size=MAX_CHUNK_SIZE,
            overlap=CHUNK_OVERLAP
        )

        # Add to vector DB
        doc_id = embedding_service.add_document(
            filename=file.filename,
            file_path=str(file_path),
            chunks=chunks
        )

        return DocumentUploadResponse(
            success=True,
            message=f"Document '{file.filename}' processed successfully",
            filename=file.filename,
            chunks_created=len(chunks)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

@router.get("/list", response_model=DocumentListResponse)
async def list_documents():
    """
    Get list of all uploaded documents.
    """
    try:
        docs = embedding_service.get_all_documents()

        # Convert to DocumentMetadata objects
        metadata_list = []
        for doc in docs:
            metadata_list.append(DocumentMetadata(
                filename=doc['filename'],
                file_path=doc['file_path'],
                upload_date=datetime.now().isoformat(),  # In production, store actual upload date
                chunk_count=doc['chunk_count']
            ))

        return DocumentListResponse(
            documents=metadata_list,
            total_count=len(metadata_list)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

@router.delete("/delete/{doc_id}")
async def delete_document(doc_id: str):
    """
    Delete a document by ID.
    """
    try:
        success = embedding_service.delete_document(doc_id)

        if success:
            return {"success": True, "message": f"Document {doc_id} deleted"}
        else:
            raise HTTPException(status_code=404, detail=f"Document {doc_id} not found")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/api/documents.py
git commit -m "feat: implement document upload and management API endpoints"
```

---

### Task 8: Implement API Endpoints (Query & RAG)

**Files:**
- Create: `backend/app/api/query.py`

- [ ] **Step 1: Create `backend/app/api/query.py`**

```python
from fastapi import APIRouter, HTTPException
from app.models.schemas import QueryRequest, QueryResponse
from app.services.embedding_service import EmbeddingService
from app.services.bitnet_interface import BitNetInterface
from app.services.rag_engine import RAGEngine
from app.config import VECTOR_DB_DIR, MODEL_PATH, BINARY_PATH

router = APIRouter(prefix="/api/query", tags=["query"])

# Initialize services
embedding_service = EmbeddingService(db_path=str(VECTOR_DB_DIR))
bitnet_interface = BitNetInterface(model_path=MODEL_PATH, binary_path=BINARY_PATH)
rag_engine = RAGEngine(embedding_service, bitnet_interface)

@router.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    """
    Ask a question and get an answer based on uploaded documents.

    The system retrieves relevant document chunks and uses BitNet to generate an answer.
    """
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        # Get answer from RAG engine
        result = rag_engine.answer_question(request.question)

        return QueryResponse(
            question=result['question'],
            answer=result['answer'],
            sources=result['sources'],
            processing_time_seconds=result['processing_time_seconds']
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/api/query.py
git commit -m "feat: implement query/RAG API endpoint"
```

---

### Task 9: Implement Health Check Endpoint

**Files:**
- Create: `backend/app/api/health.py`

- [ ] **Step 1: Create `backend/app/api/health.py`**

```python
from fastapi import APIRouter

router = APIRouter(prefix="/api", tags=["health"])

@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {
        "status": "healthy",
        "service": "Local RAG API",
        "version": "1.0.0"
    }
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/api/health.py
git commit -m "feat: implement health check endpoint"
```

---

### Task 10: Initialize React Frontend Project

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.js`
- Create: `frontend/index.html`
- Create: `frontend/.env.example`
- Create: `frontend/src/main.jsx`
- Create: `frontend/src/App.jsx`
- Create: `frontend/src/App.css`

- [ ] **Step 1: Create frontend directory structure**

```bash
mkdir -p frontend/src/pages
mkdir -p frontend/src/components
mkdir -p frontend/src/api
```

- [ ] **Step 2: Create `frontend/package.json`**

```json
{
  "name": "local-rag-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.0"
  }
}
```

- [ ] **Step 3: Create `frontend/vite.config.js`**

```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    host: 'localhost'
  }
})
```

- [ ] **Step 4: Create `frontend/index.html`**

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Local RAG - Classroom AI</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
```

- [ ] **Step 5: Create `frontend/.env.example`**

```
VITE_API_URL=http://localhost:8000
```

- [ ] **Step 6: Create `frontend/src/main.jsx`**

```jsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'
import './App.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

- [ ] **Step 7: Create `frontend/src/App.jsx`**

```jsx
import { useState } from 'react'
import Upload from './pages/Upload'
import Query from './pages/Query'
import './App.css'

function App() {
  const [activeTab, setActiveTab] = useState('query')
  const [documents, setDocuments] = useState([])

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>Local RAG - Classroom AI</h1>
        <p>Upload documents and ask questions powered by BitNet</p>
      </header>

      <nav className="app-nav">
        <button
          className={`nav-btn ${activeTab === 'query' ? 'active' : ''}`}
          onClick={() => setActiveTab('query')}
        >
          Ask Questions
        </button>
        <button
          className={`nav-btn ${activeTab === 'upload' ? 'active' : ''}`}
          onClick={() => setActiveTab('upload')}
        >
          Upload Documents
        </button>
      </nav>

      <main className="app-main">
        {activeTab === 'query' && <Query />}
        {activeTab === 'upload' && <Upload onDocumentsUpdate={setDocuments} />}
      </main>

      <footer className="app-footer">
        <p>Powered by BitNet 1.58-bit LLM | Local RAG System</p>
      </footer>
    </div>
  )
}

export default App
```

- [ ] **Step 8: Create `frontend/src/App.css`**

```css
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background-color: #f5f5f5;
}

.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 2rem;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.app-header h1 {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
}

.app-header p {
  font-size: 1rem;
  opacity: 0.9;
}

.app-nav {
  display: flex;
  gap: 0;
  background-color: white;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  padding: 0 2rem;
}

.nav-btn {
  padding: 1rem 2rem;
  border: none;
  background-color: transparent;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 500;
  color: #666;
  border-bottom: 3px solid transparent;
  transition: all 0.3s ease;
}

.nav-btn:hover {
  color: #667eea;
  background-color: #f9f9f9;
}

.nav-btn.active {
  color: #667eea;
  border-bottom-color: #667eea;
}

.app-main {
  flex: 1;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

.app-footer {
  background-color: #333;
  color: white;
  padding: 2rem;
  text-align: center;
  margin-top: auto;
}

/* Utility classes */
.card {
  background-color: white;
  border-radius: 8px;
  padding: 2rem;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 1.5rem;
}

.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 500;
  transition: all 0.3s ease;
}

.btn-primary {
  background-color: #667eea;
  color: white;
}

.btn-primary:hover {
  background-color: #5568d3;
}

.btn-secondary {
  background-color: #e0e0e0;
  color: #333;
}

.btn-secondary:hover {
  background-color: #d0d0d0;
}

input[type="text"],
textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
  font-family: inherit;
}

textarea {
  min-height: 100px;
  resize: vertical;
}

input[type="text"]:focus,
textarea:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.loading {
  text-align: center;
  padding: 2rem;
  color: #666;
}

.error {
  background-color: #fee;
  color: #c33;
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.success {
  background-color: #efe;
  color: #3c3;
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}
```

- [ ] **Step 9: Commit**

```bash
git add frontend/
git commit -m "feat: initialize React frontend project with Vite"
```

---

### Task 11: Implement API Client

**Files:**
- Create: `frontend/src/api/client.js`

- [ ] **Step 1: Create `frontend/src/api/client.js`**

```javascript
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const apiClient = {
  // Document endpoints
  uploadDocument: async (file) => {
    const formData = new FormData()
    formData.append('file', file)

    const response = await fetch(`${API_URL}/api/documents/upload`, {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      throw new Error('Failed to upload document')
    }

    return response.json()
  },

  listDocuments: async () => {
    const response = await fetch(`${API_URL}/api/documents/list`)

    if (!response.ok) {
      throw new Error('Failed to list documents')
    }

    return response.json()
  },

  deleteDocument: async (docId) => {
    const response = await fetch(`${API_URL}/api/documents/delete/${docId}`, {
      method: 'DELETE',
    })

    if (!response.ok) {
      throw new Error('Failed to delete document')
    }

    return response.json()
  },

  // Query endpoints
  askQuestion: async (question) => {
    const response = await fetch(`${API_URL}/api/query/ask`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ question }),
    })

    if (!response.ok) {
      throw new Error('Failed to process query')
    }

    return response.json()
  },

  // Health check
  healthCheck: async () => {
    const response = await fetch(`${API_URL}/api/health`)

    if (!response.ok) {
      throw new Error('API is not available')
    }

    return response.json()
  },
}
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/api/client.js
git commit -m "feat: implement API client for frontend"
```

---

### Task 12: Implement Upload Page Component

**Files:**
- Create: `frontend/src/pages/Upload.jsx`

- [ ] **Step 1: Create `frontend/src/pages/Upload.jsx`**

```jsx
import { useState, useEffect } from 'react'
import { apiClient } from '../api/client'
import '../styles/Upload.css'

function Upload({ onDocumentsUpdate }) {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [dragActive, setDragActive] = useState(false)

  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      const response = await apiClient.listDocuments()
      setDocuments(response.documents)
      onDocumentsUpdate(response.documents)
    } catch (error) {
      console.error('Error loading documents:', error)
      setMessage('Error loading documents: ' + error.message)
    }
  }

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFiles(e.dataTransfer.files[0])
    }
  }

  const handleFileInput = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleFiles(e.target.files[0])
    }
  }

  const handleFiles = async (file) => {
    // Validate file type
    const validTypes = ['.pdf', '.docx', '.txt']
    const fileName = file.name
    const fileExt = fileName.substring(fileName.lastIndexOf('.')).toLowerCase()

    if (!validTypes.includes(fileExt)) {
      setMessage(`Invalid file type. Supported: PDF, DOCX, TXT`)
      return
    }

    setLoading(true)
    setMessage('')

    try {
      const response = await apiClient.uploadDocument(file)
      setMessage(`✓ ${response.filename} uploaded successfully! (${response.chunks_created} chunks)`)
      loadDocuments()
    } catch (error) {
      setMessage(`✗ Error uploading file: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (docId) => {
    if (!confirm('Are you sure you want to delete this document?')) {
      return
    }

    try {
      await apiClient.deleteDocument(docId)
      setMessage('Document deleted successfully')
      loadDocuments()
    } catch (error) {
      setMessage('Error deleting document: ' + error.message)
    }
  }

  return (
    <div className="upload-container">
      <div className="card">
        <h2>Upload Documents</h2>
        <p>Supported formats: PDF, DOCX, TXT</p>

        <div
          className={`drop-zone ${dragActive ? 'active' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <input
            type="file"
            id="file-input"
            onChange={handleFileInput}
            accept=".pdf,.docx,.txt"
            disabled={loading}
            style={{ display: 'none' }}
          />
          <label htmlFor="file-input" className="drop-label">
            <div className="drop-icon">📄</div>
            <div className="drop-text">
              Drag and drop files here or click to select
            </div>
            <div className="drop-hint">PDF, DOCX, or TXT files</div>
          </label>
        </div>

        {message && (
          <div className={`message ${message.includes('✓') ? 'success' : 'error'}`}>
            {message}
          </div>
        )}
      </div>

      <div className="card">
        <h3>Uploaded Documents ({documents.length})</h3>
        {documents.length === 0 ? (
          <p className="empty-state">No documents uploaded yet. Upload your first document above!</p>
        ) : (
          <div className="documents-list">
            {documents.map((doc) => (
              <div key={doc.filename} className="document-item">
                <div className="doc-info">
                  <div className="doc-name">📘 {doc.filename}</div>
                  <div className="doc-meta">{doc.chunk_count} chunks</div>
                </div>
                <button
                  className="btn btn-secondary"
                  onClick={() => handleDelete(doc.filename)}
                  disabled={loading}
                >
                  Delete
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Upload
```

- [ ] **Step 2: Create `frontend/src/styles/Upload.css`**

```css
.upload-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.drop-zone {
  border: 2px dashed #667eea;
  border-radius: 8px;
  padding: 3rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background-color: #f9f7ff;
}

.drop-zone:hover {
  border-color: #764ba2;
  background-color: #ede7ff;
}

.drop-zone.active {
  border-color: #764ba2;
  background-color: #e0d9ff;
}

.drop-label {
  cursor: pointer;
  display: block;
}

.drop-icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.drop-text {
  font-size: 1.1rem;
  font-weight: 500;
  color: #333;
  margin-bottom: 0.5rem;
}

.drop-hint {
  font-size: 0.9rem;
  color: #666;
}

.message {
  padding: 1rem;
  border-radius: 4px;
  margin-top: 1rem;
  font-weight: 500;
}

.message.success {
  background-color: #efe;
  color: #3c3;
}

.message.error {
  background-color: #fee;
  color: #c33;
}

.documents-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.document-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  background-color: #f9f9f9;
  border-radius: 4px;
  border-left: 4px solid #667eea;
}

.doc-info {
  flex: 1;
}

.doc-name {
  font-weight: 500;
  color: #333;
  margin-bottom: 0.25rem;
}

.doc-meta {
  font-size: 0.85rem;
  color: #999;
}

.empty-state {
  text-align: center;
  padding: 2rem;
  color: #999;
  font-style: italic;
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/Upload.jsx frontend/src/styles/Upload.css
git commit -m "feat: implement upload document page with drag-drop support"
```

---

### Task 13: Implement Query Page Component

**Files:**
- Create: `frontend/src/pages/Query.jsx`
- Create: `frontend/src/components/QueryForm.jsx`
- Create: `frontend/src/components/ResultDisplay.jsx`
- Create: `frontend/src/styles/Query.css`

- [ ] **Step 1: Create `frontend/src/components/QueryForm.jsx`**

```jsx
import { useState } from 'react'

function QueryForm({ onSubmit, loading }) {
  const [question, setQuestion] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (question.trim()) {
      onSubmit(question)
      setQuestion('')
    }
  }

  return (
    <form className="query-form" onSubmit={handleSubmit}>
      <div className="form-group">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your documents..."
          disabled={loading}
          rows="3"
        />
      </div>
      <button
        type="submit"
        className="btn btn-primary"
        disabled={loading || !question.trim()}
      >
        {loading ? 'Searching...' : 'Ask Question'}
      </button>
    </form>
  )
}

export default QueryForm
```

- [ ] **Step 2: Create `frontend/src/components/ResultDisplay.jsx`**

```jsx
function ResultDisplay({ result, loading }) {
  if (!result) {
    return null
  }

  return (
    <div className="result-container">
      <div className="result-answer">
        <h3>Answer</h3>
        <p>{result.answer}</p>
        <div className="processing-time">
          Processing time: {result.processing_time_seconds}s
        </div>
      </div>

      {result.sources && result.sources.length > 0 && (
        <div className="result-sources">
          <h4>References</h4>
          <ul className="sources-list">
            {result.sources.map((source, idx) => (
              <li key={idx} className="source-item">
                <div className="source-file">
                  📄 {source.filename}
                </div>
                <div className="source-path">
                  {source.file_path}
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {(!result.sources || result.sources.length === 0) && (
        <div className="no-sources">
          No relevant sources found. Try uploading more documents.
        </div>
      )}
    </div>
  )
}

export default ResultDisplay
```

- [ ] **Step 3: Create `frontend/src/pages/Query.jsx`**

```jsx
import { useState } from 'react'
import { apiClient } from '../api/client'
import QueryForm from '../components/QueryForm'
import ResultDisplay from '../components/ResultDisplay'
import '../styles/Query.css'

function Query() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleQuery = async (question) => {
    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await apiClient.askQuestion(question)
      setResult(response)
    } catch (err) {
      setError('Error: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="query-container">
      <div className="card">
        <h2>Ask Your Documents</h2>
        <p>Ask questions about the documents you've uploaded</p>
        <QueryForm onSubmit={handleQuery} loading={loading} />

        {error && <div className="error">{error}</div>}
        {loading && <div className="loading">🔍 Searching documents and generating answer...</div>}
      </div>

      {result && <div className="card"><ResultDisplay result={result} /></div>}
    </div>
  )
}

export default Query
```

- [ ] **Step 4: Create `frontend/src/styles/Query.css`**

```css
.query-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.query-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-top: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.result-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.result-answer {
  padding: 1.5rem;
  background-color: #f0f8ff;
  border-left: 4px solid #667eea;
  border-radius: 4px;
}

.result-answer h3 {
  color: #333;
  margin-bottom: 1rem;
  font-size: 1.2rem;
}

.result-answer p {
  color: #555;
  line-height: 1.6;
  font-size: 1rem;
}

.processing-time {
  margin-top: 1rem;
  font-size: 0.85rem;
  color: #999;
  font-style: italic;
}

.result-sources {
  padding: 1.5rem;
  background-color: #f9f9f9;
  border-radius: 4px;
}

.result-sources h4 {
  color: #333;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.sources-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.source-item {
  padding: 1rem;
  background-color: white;
  border-radius: 4px;
  border-left: 3px solid #764ba2;
}

.source-file {
  font-weight: 500;
  color: #333;
  margin-bottom: 0.25rem;
}

.source-path {
  font-size: 0.85rem;
  color: #999;
  word-break: break-all;
}

.no-sources {
  padding: 1rem;
  background-color: #fff3cd;
  border-left: 4px solid #ffc107;
  border-radius: 4px;
  color: #856404;
}

.loading {
  text-align: center;
  padding: 2rem;
  color: #667eea;
  font-weight: 500;
}

.error {
  background-color: #fee;
  color: #c33;
  padding: 1rem;
  border-radius: 4px;
  margin-top: 1rem;
}
```

- [ ] **Step 5: Commit**

```bash
git add frontend/src/pages/Query.jsx frontend/src/components/QueryForm.jsx frontend/src/components/ResultDisplay.jsx frontend/src/styles/Query.css
git commit -m "feat: implement query page with question form and result display"
```

---

### Task 14: Create Setup and Run Instructions

**Files:**
- Create: `SETUP_INSTRUCTIONS.md`

- [ ] **Step 1: Create `SETUP_INSTRUCTIONS.md`**

```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add SETUP_INSTRUCTIONS.md
git commit -m "docs: add setup and usage instructions"
```

---

### Task 15: End-to-End Integration Test

**Files:**
- Create: `backend/tests/test_e2e.py`

- [ ] **Step 1: Write integration test**

```python
import pytest
import tempfile
from pathlib import Path
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import EmbeddingService
from app.services.bitnet_interface import BitNetInterface
from app.services.rag_engine import RAGEngine
from unittest.mock import patch, MagicMock

@pytest.fixture
def setup_rag_system():
    """Set up complete RAG system for testing."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create a test document
        test_doc = Path(temp_dir) / "test.txt"
        test_doc.write_text("Python is a programming language. "
                           "It is used for web development, data science, and AI. "
                           "Python is easy to learn and has a large community.")

        # Initialize components
        processor = DocumentProcessor()
        embedding_service = EmbeddingService(db_path=temp_dir)
        bitnet_interface = BitNetInterface(
            model_path="test_model.gguf",
            binary_path="test_binary"
        )
        rag_engine = RAGEngine(embedding_service, bitnet_interface)

        yield {
            'processor': processor,
            'embedding_service': embedding_service,
            'bitnet_interface': bitnet_interface,
            'rag_engine': rag_engine,
            'test_doc': test_doc
        }

        embedding_service.close()

def test_e2e_document_upload_and_query(setup_rag_system):
    """Test complete flow: upload document -> query -> get answer."""
    system = setup_rag_system

    # Step 1: Process document
    text = system['processor'].extract_text(str(system['test_doc']))
    assert len(text) > 0

    # Step 2: Chunk document
    chunks = system['processor'].chunk_text(text, chunk_size=50, overlap=10)
    assert len(chunks) > 0

    # Step 3: Add to vector DB
    doc_id = system['embedding_service'].add_document(
        filename="test.txt",
        file_path=str(system['test_doc']),
        chunks=chunks
    )
    assert doc_id is not None

    # Step 4: Verify document is in DB
    docs = system['embedding_service'].get_all_documents()
    assert len(docs) == 1
    assert docs[0]['filename'] == "test.txt"

    # Step 5: Query the system (mock BitNet)
    with patch.object(system['bitnet_interface'], 'generate_answer') as mock_gen:
        mock_gen.return_value = "Python is a versatile programming language used for many purposes."

        result = system['rag_engine'].answer_question("What is Python used for?")

        assert 'answer' in result
        assert 'sources' in result
        assert 'question' in result
        assert 'processing_time_seconds' in result
        assert len(result['sources']) > 0

def test_e2e_multiple_documents(setup_rag_system):
    """Test system with multiple documents."""
    system = setup_rag_system

    docs_data = [
        ("doc1.txt", "JavaScript is a web programming language. "
                     "It runs in browsers and is used for frontend development."),
        ("doc2.txt", "Java is an object-oriented programming language. "
                     "It is used for backend development and enterprise applications.")
    ]

    # Add multiple documents
    for filename, content in docs_data:
        chunks = system['processor'].chunk_text(content, chunk_size=50, overlap=10)
        system['embedding_service'].add_document(
            filename=filename,
            file_path=f"/path/{filename}",
            chunks=chunks
        )

    # Verify all documents are in DB
    all_docs = system['embedding_service'].get_all_documents()
    assert len(all_docs) == 2
    assert any(d['filename'] == "doc1.txt" for d in all_docs)
    assert any(d['filename'] == "doc2.txt" for d in all_docs)
```

- [ ] **Step 2: Run integration test**

```bash
cd backend
pytest tests/test_e2e.py -v
```

Expected output: All tests PASSED

- [ ] **Step 3: Commit**

```bash
git add backend/tests/test_e2e.py
git commit -m "test: add end-to-end integration tests"
```

---

### Task 16: Create README and Final Documentation

**Files:**
- Create: `README_LOCAL_RAG.md`

- [ ] **Step 1: Create `README_LOCAL_RAG.md`**

```markdown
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
└── SETUP_INSTRUCTIONS.md      # Detailed setup guide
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
```

- [ ] **Step 2: Commit**

```bash
git add README_LOCAL_RAG.md
git commit -m "docs: add comprehensive README for Local RAG system"
```

---

## Plan Summary

This plan breaks the Local RAG system into 16 manageable tasks:

✅ **Tasks 1-3**: Backend foundation (FastAPI, config, document processing)
✅ **Tasks 4-6**: Core RAG components (embeddings, BitNet interface, RAG engine)
✅ **Tasks 7-9**: API endpoints (documents, query, health)
✅ **Tasks 10-13**: React frontend (setup, components, styling)
✅ **Task 14**: Setup documentation
✅ **Task 15**: Integration tests
✅ **Task 16**: Project README

**Key Design Decisions:**
- Modular backend with clear separation of concerns
- Pydantic schemas for type safety
- Chroma for local vector DB (no external services)
- Sentence-Transformers for embeddings (runs locally)
- React + Vite for modern, fast frontend
- TDD approach with unit and integration tests
- Frequent commits for easy tracking

---

Plan complete and saved to `docs/superpowers/plans/2026-03-31-local-rag-system.md`.

## Execution Options

**Two execution approaches:**

**1. Subagent-Driven (Recommended)** — I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** — Execute tasks in this session using executing-plans, batch execution with checkpoints

Which approach would you prefer?