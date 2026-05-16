from pydantic import BaseModel
from typing import List, Optional

class DocumentMetadata(BaseModel):
    doc_id: str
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
    chunk_index: Optional[int] = None

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: List[SearchResult]
    mode: Optional[str] = "document"  # "document" = RAG, "general" = model knowledge
    processing_time_seconds: float

class DocumentListResponse(BaseModel):
    documents: List[DocumentMetadata]
    total_count: int
