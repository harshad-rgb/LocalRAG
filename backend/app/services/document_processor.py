from pathlib import Path
from typing import List
from pypdf import PdfReader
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
            pdf_reader = PdfReader(f)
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
