import pytest
import tempfile
from pathlib import Path
from app.services.embedding_service import EmbeddingService


@pytest.fixture
def embedding_service():
    """Create embedding service with temporary DB."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp_dir:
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
