from fastapi import APIRouter, HTTPException
from app.models.schemas import QueryRequest, QueryResponse
from app.services.embedding_service import EmbeddingService
from app.services.bitnet_interface import BitNetInterface
from app.services.rag_engine import RAGEngine
from app.config import VECTOR_DB_DIR, MODEL_PATH, BINARY_PATH, EMBEDDING_MODEL, TOP_K_RESULTS
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/query", tags=["query"])

# Initialize services
embedding_service = EmbeddingService(db_path=str(VECTOR_DB_DIR), model_name=EMBEDDING_MODEL)
bitnet_interface = BitNetInterface(model_path=MODEL_PATH, binary_path=BINARY_PATH)
rag_engine = RAGEngine(embedding_service, bitnet_interface, top_k=TOP_K_RESULTS)

@router.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    """
    Ask a question and get an answer based on uploaded documents.

    The system retrieves relevant document chunks and uses BitNet to generate an answer.
    """
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    try:
        logger.info(f"Processing question: {request.question[:100]}")
        # Get answer from RAG engine
        result = rag_engine.answer_question(request.question)
        logger.info(f"Question processed successfully in {result['processing_time_seconds']}s")

        return QueryResponse(
            question=result['question'],
            answer=result['answer'],
            sources=result['sources'],
            mode=result.get('mode', 'document'),
            processing_time_seconds=result['processing_time_seconds']
        )

    except Exception as e:
        logger.error(f"Error processing query: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")
