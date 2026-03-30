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
        temp_path = f.name

    try:
        text = processor.extract_text(temp_path)

        assert "This is a test document" in text
        assert "With multiple lines" in text
        assert len(text) > 0
    finally:
        Path(temp_path).unlink()


def test_chunk_text(processor):
    """Test text chunking with overlap."""
    text = "word " * 1000  # 1000 words for testing
    chunks = processor.chunk_text(text, chunk_size=100, overlap=10)

    assert len(chunks) > 0
    # Check that chunks have reasonable word count
    assert len(chunks[0].split()) <= 100  # Should be at most chunk_size words

    if len(chunks) > 1:
        # Verify overlap exists
        assert chunks[0].split()[-10:] == chunks[1].split()[:10]


def test_unsupported_format(processor):
    """Test that unsupported formats raise ValueError."""
    with pytest.raises(ValueError):
        processor.extract_text("document.xyz")


def test_process_docx_file(processor):
    """Test DOCX file processing."""
    from docx import Document as DocxDocument

    with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as f:
        temp_path = f.name

    try:
        # Create a DOCX file with test content
        doc = DocxDocument()
        doc.add_paragraph("First paragraph of test document.")
        doc.add_paragraph("Second paragraph with more content.")
        doc.save(temp_path)

        text = processor.extract_text(temp_path)

        assert "First paragraph of test document" in text
        assert "Second paragraph with more content" in text
        assert len(text) > 0
    finally:
        Path(temp_path).unlink()


def test_process_pdf_file(processor):
    """Test PDF file processing."""
    from PyPDF2 import PdfWriter
    from io import BytesIO

    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f:
        temp_path = f.name

    try:
        # Create a simple PDF file with test content
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)

        with open(temp_path, 'wb') as pdf_file:
            writer.write(pdf_file)

        # Just verify the extraction doesn't crash for PDF
        text = processor.extract_text(temp_path)
        assert isinstance(text, str)
    finally:
        Path(temp_path).unlink()
