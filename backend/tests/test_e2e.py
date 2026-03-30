import pytest
import tempfile
import shutil
from pathlib import Path
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import EmbeddingService
from app.services.bitnet_interface import BitNetInterface
from app.services.rag_engine import RAGEngine
from unittest.mock import patch, MagicMock


@pytest.fixture
def setup_rag_system():
    """Set up complete RAG system for testing."""
    temp_dir = tempfile.mkdtemp()
    try:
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
    finally:
        # Clean up temp directory with retry logic for Windows file locks
        shutil.rmtree(temp_dir, ignore_errors=True)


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
