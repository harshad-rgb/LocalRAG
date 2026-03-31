import pytest
import tempfile
import shutil
from pathlib import Path
from app.services.rag_engine import RAGEngine
from app.services.embedding_service import EmbeddingService
from app.services.bitnet_interface import BitNetInterface
from unittest.mock import MagicMock, patch


@pytest.fixture
def rag_engine():
    """Create RAG engine with mocked components."""
    temp_dir = tempfile.mkdtemp()
    try:
        embedding_service = EmbeddingService(db_path=temp_dir)
        bitnet_interface = BitNetInterface(
            model_path="test_model.gguf",
            binary_path="test_binary"
        )
        engine = RAGEngine(embedding_service, bitnet_interface)
        yield engine
        embedding_service.close()
    finally:
        # Clean up temp directory with retry logic for Windows file locks
        shutil.rmtree(temp_dir, ignore_errors=True)


def test_retrieve_context(rag_engine):
    """Test context retrieval through answer_question."""
    # Add test documents to embedding service
    chunks = [
        "Python is a programming language.",
        "JavaScript is used for web development.",
        "Data science uses Python extensively."
    ]
    rag_engine.embedding_service.add_document("test.txt", "/path/test.txt", chunks)

    # Test through the public API
    with patch.object(rag_engine.bitnet_interface, 'generate_answer') as mock_gen:
        mock_gen.return_value = "Python is a programming language."

        response = rag_engine.answer_question("What is Python?")

        # Verify sources were retrieved
        assert len(response['sources']) > 0
        assert any("Python" in s['content'] for s in response['sources'])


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
