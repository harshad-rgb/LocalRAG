from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
from pathlib import Path
from app.config import DOCUMENTS_DIR, TOP_K_RESULTS, MAX_CHUNK_SIZE, CHUNK_OVERLAP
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
