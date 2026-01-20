"""
Configuration management for Personality RAG API.

Loads settings from environment variables with sensible defaults.
"""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent.parent


@dataclass
class Settings:
    """Application settings loaded from environment variables."""

    # Paths
    project_root: Path = field(default_factory=get_project_root)
    data_path: Optional[Path] = None
    indices_path: Optional[Path] = None

    # Model settings
    embedding_model: str = "BAAI/bge-base-en-v1.5"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    device: str = "auto"  # auto, cuda, cpu

    # Chunking settings
    parent_chunk_size: int = 2000
    parent_chunk_overlap: int = 400
    child_chunk_size: int = 500
    child_chunk_overlap: int = 100

    # Retrieval defaults
    default_n_results: int = 5
    use_hybrid: bool = True
    use_reranking: bool = True
    use_query_expansion: bool = True
    bm25_weight: float = 0.3
    vector_weight: float = 0.7

    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_key: Optional[str] = None  # Optional API key for authentication
    cors_origins: list = field(default_factory=lambda: ["*"])

    # Rate limiting
    rate_limit_requests: int = 100
    rate_limit_window: int = 60  # seconds

    def __post_init__(self):
        """Load settings from environment variables."""
        # Paths
        if self.data_path is None:
            self.data_path = Path(os.getenv("DATA_PATH", self.project_root / "data"))
        if self.indices_path is None:
            self.indices_path = Path(os.getenv("INDICES_PATH", self.project_root / "indices"))

        # Convert string paths to Path objects
        if isinstance(self.data_path, str):
            self.data_path = Path(self.data_path)
        if isinstance(self.indices_path, str):
            self.indices_path = Path(self.indices_path)

        # Model settings from env
        self.embedding_model = os.getenv("EMBEDDING_MODEL", self.embedding_model)
        self.reranker_model = os.getenv("RERANKER_MODEL", self.reranker_model)
        self.device = os.getenv("DEVICE", self.device)

        # Resolve auto device
        if self.device == "auto":
            try:
                import torch
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
            except ImportError:
                self.device = "cpu"

        # Chunking from env
        self.parent_chunk_size = int(os.getenv("PARENT_CHUNK_SIZE", self.parent_chunk_size))
        self.parent_chunk_overlap = int(os.getenv("PARENT_CHUNK_OVERLAP", self.parent_chunk_overlap))
        self.child_chunk_size = int(os.getenv("CHILD_CHUNK_SIZE", self.child_chunk_size))
        self.child_chunk_overlap = int(os.getenv("CHILD_CHUNK_OVERLAP", self.child_chunk_overlap))

        # Retrieval from env
        self.default_n_results = int(os.getenv("DEFAULT_N_RESULTS", self.default_n_results))
        self.use_hybrid = os.getenv("USE_HYBRID", str(self.use_hybrid)).lower() == "true"
        self.use_reranking = os.getenv("USE_RERANKING", str(self.use_reranking)).lower() == "true"
        self.use_query_expansion = os.getenv("USE_QUERY_EXPANSION", str(self.use_query_expansion)).lower() == "true"
        self.bm25_weight = float(os.getenv("BM25_WEIGHT", self.bm25_weight))
        self.vector_weight = float(os.getenv("VECTOR_WEIGHT", self.vector_weight))

        # API from env
        self.api_host = os.getenv("API_HOST", self.api_host)
        self.api_port = int(os.getenv("API_PORT", self.api_port))
        self.api_key = os.getenv("API_KEY", self.api_key)

        # CORS origins from env (comma-separated)
        cors_env = os.getenv("CORS_ORIGINS")
        if cors_env:
            self.cors_origins = [origin.strip() for origin in cors_env.split(",")]

        # Rate limiting
        self.rate_limit_requests = int(os.getenv("RATE_LIMIT_REQUESTS", self.rate_limit_requests))
        self.rate_limit_window = int(os.getenv("RATE_LIMIT_WINDOW", self.rate_limit_window))

    @property
    def chroma_path(self) -> Path:
        """Path to ChromaDB storage."""
        return self.indices_path / "chroma_db"

    @property
    def parent_store_path(self) -> Path:
        """Path to parent document store."""
        return self.indices_path / "parent_store.pkl"

    @property
    def bm25_path(self) -> Path:
        """Path to BM25 index."""
        return self.indices_path / "bm25_index.pkl"

    def indices_exist(self) -> bool:
        """Check if all indices exist."""
        return (
            self.chroma_path.exists() and
            self.parent_store_path.exists() and
            self.bm25_path.exists()
        )

    def ensure_directories(self):
        """Create necessary directories if they don't exist."""
        self.data_path.mkdir(parents=True, exist_ok=True)
        self.indices_path.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
