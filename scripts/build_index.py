#!/usr/bin/env python3
"""
Build RAG indices from personality PDF files.

Usage:
    python scripts/build_index.py
    python scripts/build_index.py --data-path /path/to/pdfs
    python scripts/build_index.py --force  # Rebuild even if indices exist
"""

import argparse
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from personality_rag.config import settings
from personality_rag.core import (
    ProductionPersonalityRAG,
    extract_pdfs_from_directory,
    PERSONALITY_MAPPING,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Build RAG indices from personality PDF files"
    )
    parser.add_argument(
        "--data-path",
        type=str,
        default=None,
        help="Path to directory containing personality folders with PDFs"
    )
    parser.add_argument(
        "--indices-path",
        type=str,
        default=None,
        help="Path to store generated indices"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force rebuild even if indices exist"
    )
    parser.add_argument(
        "--embedding-model",
        type=str,
        default=settings.embedding_model,
        help=f"Embedding model to use (default: {settings.embedding_model})"
    )

    args = parser.parse_args()

    # Determine paths
    data_path = Path(args.data_path) if args.data_path else settings.data_path
    indices_path = Path(args.indices_path) if args.indices_path else settings.indices_path

    logger.info("=" * 60)
    logger.info("PERSONALITY RAG INDEX BUILDER")
    logger.info("=" * 60)
    logger.info(f"Data path: {data_path}")
    logger.info(f"Indices path: {indices_path}")
    logger.info(f"Embedding model: {args.embedding_model}")
    logger.info(f"Force rebuild: {args.force}")

    # Check data path
    if not data_path.exists():
        logger.error(f"Data path does not exist: {data_path}")
        logger.info("\nExpected directory structure:")
        logger.info("  data/")
        logger.info("    Architect/")
        logger.info("      Career.pdf")
        logger.info("      Personal Growth.pdf")
        logger.info("      Relationships.pdf")
        logger.info("    Advocate/")
        logger.info("      ...")
        sys.exit(1)

    # Check for personality folders
    personality_folders = [
        f for f in data_path.iterdir()
        if f.is_dir() and f.name in PERSONALITY_MAPPING
    ]

    if not personality_folders:
        logger.error(f"No personality folders found in {data_path}")
        logger.info(f"Expected folder names: {', '.join(PERSONALITY_MAPPING.keys())}")
        sys.exit(1)

    logger.info(f"Found {len(personality_folders)} personality folders")

    # Check if indices exist
    chroma_path = indices_path / "chroma_db"
    parent_store_path = indices_path / "parent_store.pkl"
    bm25_path = indices_path / "bm25_index.pkl"

    if all([chroma_path.exists(), parent_store_path.exists(), bm25_path.exists()]):
        if not args.force:
            logger.info("Indices already exist. Use --force to rebuild.")
            sys.exit(0)
        else:
            logger.info("Force rebuild requested. Removing existing indices...")
            import shutil
            if chroma_path.exists():
                shutil.rmtree(chroma_path)
            if parent_store_path.exists():
                parent_store_path.unlink()
            if bm25_path.exists():
                bm25_path.unlink()

    # Create indices directory
    indices_path.mkdir(parents=True, exist_ok=True)

    # Extract documents
    logger.info("\nExtracting documents from PDFs...")
    documents = extract_pdfs_from_directory(str(data_path))

    if not documents:
        logger.error("No documents extracted from PDFs")
        sys.exit(1)

    logger.info(f"Extracted {len(documents)} documents")

    # Initialize RAG and build indices
    logger.info("\nInitializing RAG system...")
    rag = ProductionPersonalityRAG(
        chroma_path=str(chroma_path),
        parent_store_path=str(parent_store_path),
        bm25_path=str(bm25_path),
        embedding_model=args.embedding_model
    )

    logger.info("\nBuilding indices (this may take a few minutes)...")
    rag.index_documents(
        documents,
        parent_chunk_size=settings.parent_chunk_size,
        parent_chunk_overlap=settings.parent_chunk_overlap,
        child_chunk_size=settings.child_chunk_size,
        child_chunk_overlap=settings.child_chunk_overlap
    )

    # Verify
    logger.info("\n" + "=" * 60)
    logger.info("INDEX BUILD COMPLETE")
    logger.info("=" * 60)

    stats = rag.get_stats()
    logger.info(f"Child chunks: {stats['child_chunks']}")
    logger.info(f"Parent chunks: {stats['parent_chunks']}")
    logger.info(f"BM25 documents: {stats['bm25_documents']}")
    logger.info(f"Embedding dimension: {stats['embedding_dimension']}")

    logger.info(f"\nIndices saved to: {indices_path}")
    logger.info("\nYou can now start the API server with:")
    logger.info("  python -m personality_rag.api")
    logger.info("  # or")
    logger.info("  uvicorn personality_rag.api:app --host 0.0.0.0 --port 8000")


if __name__ == "__main__":
    main()
