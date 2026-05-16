#!/usr/bin/env python3
"""
Batch Document Preprocessor for Local RAG System

This script processes documents offline and stores embeddings in the vector database.
Perfect for offline applications - prepare all documents once, then the app loads instantly.

Usage:
    python batch_process_documents.py --input-dir ./documents_to_upload

This will:
1. Find all PDF/DOCX/TXT files in input directory
2. Extract text
3. Split into chunks
4. Generate embeddings
5. Store in vector database

Then when you run the app, documents are already ready!
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from tqdm import tqdm

# Add parent dir to path so we can import app modules
sys.path.insert(0, str(Path(__file__).parent))

from app.config import DOCUMENTS_DIR, VECTOR_DB_DIR, MAX_CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import EmbeddingService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def process_documents_batch(input_dir, skip_existing=True):
    """
    Process all documents in a directory offline.

    Args:
        input_dir: Directory containing PDF, DOCX, TXT files
        skip_existing: Skip documents already in vector DB
    """
    input_path = Path(input_dir)

    if not input_path.exists():
        logger.error(f"Input directory not found: {input_dir}")
        return False

    # Find all supported files
    supported_extensions = {'.pdf', '.docx', '.txt'}
    files = [f for f in input_path.iterdir()
             if f.suffix.lower() in supported_extensions]

    if not files:
        logger.warning(f"No PDF/DOCX/TXT files found in {input_dir}")
        return False

    logger.info(f"Found {len(files)} documents to process")

    # Initialize services
    logger.info("Initializing embedding service (downloading model if needed)...")
    document_processor = DocumentProcessor()
    embedding_service = EmbeddingService(
        db_path=str(VECTOR_DB_DIR),
        model_name=EMBEDDING_MODEL
    )

    # Get existing documents if skipping
    existing_docs = {}
    if skip_existing:
        existing = embedding_service.get_all_documents()
        existing_docs = {doc['filename']: doc['doc_id'] for doc in existing}
        logger.info(f"Found {len(existing_docs)} existing documents in database")

    # Process each file
    processed_count = 0
    skipped_count = 0
    failed_count = 0

    for file_path in tqdm(files, desc="Processing documents"):
        filename = file_path.name

        # Skip if already processed
        if skip_existing and filename in existing_docs:
            logger.info(f"Skipping {filename} (already in database)")
            skipped_count += 1
            continue

        try:
            logger.info(f"Processing: {filename}")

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
                filename=filename,
                file_path=str(file_path),
                chunks=chunks
            )

            logger.info(f"✓ {filename}: {len(chunks)} chunks, ID: {doc_id}")
            processed_count += 1

        except Exception as e:
            logger.error(f"✗ Failed to process {filename}: {str(e)}")
            failed_count += 1

    # Summary
    logger.info("\n" + "="*60)
    logger.info("BATCH PROCESSING COMPLETE")
    logger.info("="*60)
    logger.info(f"Processed:    {processed_count} documents")
    logger.info(f"Skipped:      {skipped_count} documents")
    logger.info(f"Failed:       {failed_count} documents")
    logger.info(f"Total:        {len(existing_docs) + processed_count} documents in DB")
    logger.info("="*60)

    if processed_count > 0:
        logger.info("\n✓ Documents ready! Start the application and use them instantly.")

    return processed_count > 0 or len(existing_docs) > 0


def list_documents():
    """List all documents in the vector database."""
    try:
        embedding_service = EmbeddingService(
            db_path=str(VECTOR_DB_DIR),
            model_name=EMBEDDING_MODEL
        )

        docs = embedding_service.get_all_documents()

        if not docs:
            logger.info("No documents in database yet.")
            return

        logger.info("\n" + "="*60)
        logger.info(f"DOCUMENTS IN DATABASE ({len(docs)} total)")
        logger.info("="*60)

        for doc in docs:
            logger.info(f"  • {doc['filename']}: {doc['chunk_count']} chunks")

        logger.info("="*60 + "\n")

    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")


def clear_database():
    """Clear all documents from the vector database."""
    db_path = VECTOR_DB_DIR

    if not db_path.exists():
        logger.info("Database directory doesn't exist yet.")
        return

    # Remove Chroma database directory
    import shutil
    try:
        shutil.rmtree(db_path)
        logger.info(f"✓ Database cleared: {db_path}")
    except Exception as e:
        logger.error(f"Failed to clear database: {str(e)}")


def main():
    parser = argparse.ArgumentParser(
        description="Batch process documents for offline RAG system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all documents from a folder
  python batch_process_documents.py --input-dir ./my_documents

  # List all documents in database
  python batch_process_documents.py --list

  # Clear database and start fresh
  python batch_process_documents.py --clear

  # Process without skipping existing documents
  python batch_process_documents.py --input-dir ./my_documents --no-skip
        """
    )

    parser.add_argument(
        '--input-dir',
        type=str,
        help='Directory containing PDF/DOCX/TXT files to process'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all documents in the database'
    )
    parser.add_argument(
        '--clear',
        action='store_true',
        help='Clear all documents from database (WARNING: destructive)'
    )
    parser.add_argument(
        '--no-skip',
        action='store_true',
        help='Re-process all documents even if already in database'
    )

    args = parser.parse_args()

    if args.list:
        list_documents()
    elif args.clear:
        confirm = input("⚠️  This will DELETE all documents from the database. Continue? (yes/no): ")
        if confirm.lower() == 'yes':
            clear_database()
        else:
            logger.info("Cancelled.")
    elif args.input_dir:
        skip_existing = not args.no_skip
        process_documents_batch(args.input_dir, skip_existing=skip_existing)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
