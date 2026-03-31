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
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", 8000))

# Embedding Model
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-roberta-large-v1")

# Document Processing
MAX_CHUNK_SIZE = 500  # tokens
CHUNK_OVERLAP = 50    # tokens

# RAG
TOP_K_RESULTS = 3

# Ensure directories exist
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)
