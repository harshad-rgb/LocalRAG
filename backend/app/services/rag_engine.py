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
        Answer a question using RAG with general fallback.

        If relevant documents are found, uses RAG (answer from documents).
        If no relevant documents found, falls back to BitNet's general knowledge.
        """
        start_time = time.time()

        # Try to find relevant context from uploaded documents
        sources = self.embedding_service.query(question, top_k=self.top_k)
        context = self._format_context(sources)

        if context.strip():
            # RAG mode — answer from documents
            answer = self.bitnet_interface.generate_answer(
                question=question,
                context=context
            )
            mode = "document"
        else:
            # General mode — answer from model's own knowledge
            answer = self.bitnet_interface.generate_general(question=question)
            sources = []
            mode = "general"

        processing_time = time.time() - start_time

        return {
            'question': question,
            'answer': answer,
            'sources': sources,
            'mode': mode,
            'processing_time_seconds': round(processing_time, 2)
        }

    def _format_context(self, sources: List[Dict]) -> str:
        """
        Format retrieved sources into a context string for the LLM.

        Args:
            sources: List of retrieved chunk dicts from embedding service

        Returns:
            Formatted context string
        """
        if not sources:
            return ""

        context_parts = []
        for i, result in enumerate(sources, 1):
            context_parts.append(f"[Document {i}: {result['filename']}]\n{result['content']}")

        return "\n\n".join(context_parts)
