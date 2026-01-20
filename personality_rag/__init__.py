"""
Personality RAG API - Production-Grade RAG System for Personality Profiles
"""

__version__ = "1.0.0"

from .core import (
    ProductionPersonalityRAG,
    Document,
    RetrievalResult,
    BM25Retriever,
    HierarchicalDocumentStore,
    PERSONALITY_MAPPING,
    CATEGORY_MAPPING,
)
from .config import settings

__all__ = [
    "ProductionPersonalityRAG",
    "Document",
    "RetrievalResult",
    "BM25Retriever",
    "HierarchicalDocumentStore",
    "PERSONALITY_MAPPING",
    "CATEGORY_MAPPING",
    "settings",
]
