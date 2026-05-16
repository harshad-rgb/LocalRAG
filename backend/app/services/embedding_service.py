from pathlib import Path
from typing import List, Dict, Optional
import chromadb
from sentence_transformers import SentenceTransformer
from uuid import uuid4
import logging

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Manages embeddings and vector database using Chroma."""

    def __init__(self, db_path: str, model_name: str = "all-roberta-large-v1"):
        """
        Initialize embedding service.

        Args:
            db_path: Path to store Chroma database
            model_name: Hugging Face model for embeddings
        """
        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)

        # Initialize Chroma client (persistent storage)
        self.client = chromadb.PersistentClient(path=str(self.db_path))

        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

        # Load embedding model
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        logger.info(f"Embedding model loaded successfully")

    def add_document(
        self,
        filename: str,
        file_path: str,
        chunks: List[str]
    ) -> str:
        """
        Add document chunks to vector DB.

        Args:
            filename: Name of the document
            file_path: Full path to document
            chunks: List of text chunks

        Returns:
            Document ID (UUID)
        """
        doc_id = str(uuid4())

        # Generate embeddings for all chunks
        logger.info(f"Generating embeddings for {len(chunks)} chunks from {filename}")
        embeddings = self.model.encode(chunks).tolist()
        logger.info(f"Embeddings generated successfully")

        # Prepare metadata for each chunk
        metadatas = [
            {
                "filename": filename,
                "file_path": file_path,
                "chunk_index": i,
                "doc_id": doc_id
            }
            for i in range(len(chunks))
        ]

        # Generate unique IDs for each chunk
        chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]

        # Add to Chroma collection
        self.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas
        )

        return doc_id

    def query(self, query_text: str, top_k: int = 3) -> List[Dict]:
        """
        Search for similar chunks using semantic similarity.

        Args:
            query_text: Question or search query
            top_k: Number of results to return

        Returns:
            List of dicts with keys: content, filename, file_path, chunk_id
        """
        # Generate embedding for query
        query_embedding = self.model.encode([query_text])[0].tolist()

        # Search in Chroma
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        # Format results
        formatted_results = []
        if results and results['documents']:
            for i, doc in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i]
                formatted_results.append({
                    'chunk_id': results['ids'][0][i],
                    'content': doc,
                    'filename': metadata['filename'],
                    'file_path': metadata['file_path'],
                    'chunk_index': metadata['chunk_index']
                })

        return formatted_results

    def get_all_documents(self) -> List[Dict]:
        """
        Get metadata for all documents in the collection.

        Returns:
            List of document metadata dicts
        """
        # Get all documents (this retrieves metadata)
        all_data = self.collection.get()

        # Group by document
        docs_dict = {}
        if all_data and all_data['metadatas']:
            for metadata in all_data['metadatas']:
                doc_id = metadata['doc_id']
                if doc_id not in docs_dict:
                    docs_dict[doc_id] = {
                        'doc_id': doc_id,
                        'filename': metadata['filename'],
                        'file_path': metadata['file_path'],
                        'chunk_count': 0
                    }
                docs_dict[doc_id]['chunk_count'] += 1

        return list(docs_dict.values())

    def delete_document(self, doc_id: str) -> bool:
        """
        Delete all chunks of a document.

        Args:
            doc_id: Document ID to delete

        Returns:
            True if successful
        """
        # Get all chunk IDs for this document
        all_data = self.collection.get()

        chunk_ids_to_delete = []
        if all_data and all_data['metadatas']:
            for i, metadata in enumerate(all_data['metadatas']):
                if metadata.get('doc_id') == doc_id:
                    chunk_ids_to_delete.append(all_data['ids'][i])

        # Delete chunks
        if chunk_ids_to_delete:
            self.collection.delete(ids=chunk_ids_to_delete)

        return True

    def close(self):
        """Close the database connection."""
        # Chroma auto-persists, but we can explicitly close if needed
        pass
