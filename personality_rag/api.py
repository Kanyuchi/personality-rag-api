"""
FastAPI application for Personality RAG System.

Production-ready API with:
- Query endpoint for retrieval
- Context endpoint for LLM integration
- Council endpoint for multi-personality queries
- Health checks and statistics
- Optional API key authentication
- CORS support
"""

import logging
import time
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .core import (
    ImprovedPersonalityRAGWrapper as ProductionPersonalityRAG,  # Use improved system
    PERSONALITY_MAPPING,
    MBTI_TO_NAME,
    NAME_TO_MBTI,
    extract_pdfs_from_directory,
)
from .models import (
    QueryRequest,
    QueryResponse,
    ContextRequest,
    ContextResponse,
    CouncilRequest,
    CouncilResponse,
    HealthResponse,
    PersonalitiesResponse,
    PersonalityInfo,
    ErrorResponse,
    RetrievedDocument,
    DocumentMetadata,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Global RAG instance
rag: Optional[ProductionPersonalityRAG] = None


# ============================================================================
# LIFESPAN MANAGEMENT
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan - load RAG on startup."""
    global rag

    logger.info("Starting Personality RAG API...")
    logger.info(f"Device: {settings.device}")
    logger.info(f"Data path: {settings.data_path}")
    logger.info(f"Indices path: {settings.indices_path}")

    # Ensure directories exist
    settings.ensure_directories()

    # Initialize RAG system
    rag = ProductionPersonalityRAG(
        chroma_path=str(settings.chroma_path),
        parent_store_path=str(settings.parent_store_path),
        bm25_path=str(settings.bm25_path),
        embedding_model=settings.embedding_model,
        reranker_model=settings.reranker_model,
        device=settings.device
    )

    # Check if RAG system is ready (improved system checks ChromaDB directly)
    if not rag.is_ready():
        logger.warning("RAG system not ready. Checking for existing indices...")
        # Only attempt rebuild if production indices don't exist either
        if not settings.indices_exist():
            logger.warning("Indices not found. Checking for PDF data...")
            if settings.data_path.exists():
                personality_folders = [
                    f for f in settings.data_path.iterdir()
                    if f.is_dir() and f.name in PERSONALITY_MAPPING
                ]
                if personality_folders:
                    logger.info(f"Found {len(personality_folders)} personality folders. Building indices...")
                    documents = extract_pdfs_from_directory(str(settings.data_path))
                    if documents:
                        rag.index_documents(
                            documents,
                            parent_chunk_size=settings.parent_chunk_size,
                            parent_chunk_overlap=settings.parent_chunk_overlap,
                            child_chunk_size=settings.child_chunk_size,
                            child_chunk_overlap=settings.child_chunk_overlap
                        )
                        logger.info("Indexing complete!")
                    else:
                        logger.error("No documents extracted from PDFs")
                else:
                    logger.warning("No personality folders found in data path")
            else:
                logger.warning(f"Data path does not exist: {settings.data_path}")

    if rag.is_ready():
        logger.info("RAG system ready!")
        stats = rag.get_stats()
        logger.info(f"Stats: {stats}")
    else:
        logger.warning("RAG system not fully initialized. Some endpoints may not work.")

    yield

    # Cleanup
    logger.info("Shutting down Personality RAG API...")


# ============================================================================
# FASTAPI APP
# ============================================================================

app = FastAPI(
    title="Personality RAG API",
    description="""
Production-grade RAG system for querying personality profiles.

## Features
- **Hybrid Search**: Combines BM25 keyword matching with dense vector search
- **Cross-Encoder Re-ranking**: Uses ms-marco-MiniLM for precise relevance scoring
- **Hierarchical Chunking**: Parent/child architecture for optimal context
- **Query Expansion**: Automatic synonym and MBTI code expansion
- **Rich Filtering**: Filter by personality, MBTI code, group, or category

## Personality Types
Supports all 16 MBTI personality types across 4 groups:
- **Analysts**: Architect (INTJ), Logician (INTP), Commander (ENTJ), Debater (ENTP)
- **Diplomats**: Advocate (INFJ), Mediator (INFP), Protagonist (ENFJ), Campaigner (ENFP)
- **Sentinels**: Logistician (ISTJ), Defender (ISFJ), Executive (ESTJ), Consul (ESFJ)
- **Explorers**: Virtuoso (ISTP), Adventurer (ISFP), Entrepreneur (ESTP), Entertainer (ESFP)
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# AUTHENTICATION
# ============================================================================

async def verify_api_key(x_api_key: Optional[str] = Header(None)):
    """Verify API key if configured."""
    if settings.api_key is None:
        return True  # No auth required

    if x_api_key is None:
        raise HTTPException(
            status_code=401,
            detail="Missing API key. Provide X-API-Key header."
        )

    if x_api_key != settings.api_key:
        raise HTTPException(
            status_code=403,
            detail="Invalid API key"
        )

    return True


def get_rag() -> ProductionPersonalityRAG:
    """Dependency to get RAG instance."""
    if rag is None or not rag.is_ready():
        raise HTTPException(
            status_code=503,
            detail="RAG system not initialized. Please check server logs."
        )
    return rag


# ============================================================================
# MIDDLEWARE
# ============================================================================

@app.middleware("http")
async def add_timing_header(request: Request, call_next):
    """Add response timing header."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.3f}s"
    return response


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint - redirect to docs."""
    return {"message": "Personality RAG API", "docs": "/docs"}


@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Check system health and readiness.

    Returns system status, device info, and index statistics.
    """
    ready = rag is not None and rag.is_ready()
    stats = rag.get_stats() if rag else {}

    return HealthResponse(
        status="healthy" if ready else "degraded",
        ready=ready,
        device=settings.device,
        stats=stats
    )


@app.get("/personalities", response_model=PersonalitiesResponse, tags=["Reference"])
async def list_personalities():
    """
    List all available personality types.

    Returns information about all 16 MBTI personality types including
    their names, codes, groups, and traits.
    """
    personalities = [
        PersonalityInfo(
            name=name,
            mbti_code=info["mbti"],
            group=info["group"],
            traits=info["traits"]
        )
        for name, info in PERSONALITY_MAPPING.items()
    ]

    return PersonalitiesResponse(
        personalities=personalities,
        total=len(personalities)
    )


@app.post(
    "/query",
    response_model=QueryResponse,
    responses={400: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    tags=["Retrieval"]
)
async def query(
    request: QueryRequest,
    rag_system: ProductionPersonalityRAG = Depends(get_rag),
    _: bool = Depends(verify_api_key)
):
    """
    Query the personality knowledge base.

    Performs hybrid retrieval with optional filtering and re-ranking.

    **Filters:**
    - `personality_filter`: Personality name (e.g., "Architect") or MBTI code (e.g., "INTJ")
    - `category_filter`: Content category (career, relationships, personal_growth)
    - `group_filter`: Personality group (Analyst, Diplomat, Sentinel, Explorer)

    **Options:**
    - `use_hybrid`: Enable BM25 + vector hybrid search (recommended)
    - `use_reranking`: Apply cross-encoder re-ranking (more accurate but slower)
    - `use_query_expansion`: Expand query with synonyms
    """
    # Parse personality filter (could be name or MBTI code)
    personality_filter = None
    mbti_filter = None

    if request.personality_filter:
        pf = request.personality_filter.strip()
        if pf.upper() in MBTI_TO_NAME:
            mbti_filter = pf.upper()
        elif pf in PERSONALITY_MAPPING:
            personality_filter = pf
        else:
            # Try case-insensitive match
            for name in PERSONALITY_MAPPING:
                if name.lower() == pf.lower():
                    personality_filter = name
                    break
            if personality_filter is None:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unknown personality: '{pf}'. Valid options: {', '.join(PERSONALITY_MAPPING.keys())} or MBTI codes like INTJ, ENFP, etc."
                )

    try:
        result = rag_system.retrieve(
            query=request.query,
            n_results=request.n_results,
            personality_filter=personality_filter,
            mbti_filter=mbti_filter,
            category_filter=request.category_filter.value if request.category_filter else None,
            group_filter=request.group_filter.value if request.group_filter else None,
            use_hybrid=request.use_hybrid,
            use_reranking=request.use_reranking,
            use_query_expansion=request.use_query_expansion
        )

        return QueryResponse(
            query=result.query,
            retrieval_method=result.retrieval_method,
            n_results=len(result.documents),
            results=[
                RetrievedDocument(
                    content=doc.content,
                    metadata=DocumentMetadata(
                        personality_name=doc.metadata.get("personality_name", "Unknown"),
                        mbti_code=doc.metadata.get("mbti_code", "?"),
                        group=doc.metadata.get("group", "Unknown"),
                        category=doc.metadata.get("category", "general"),
                        traits=doc.metadata.get("traits"),
                        source_file=doc.metadata.get("source_file"),
                        chunk_type=doc.metadata.get("chunk_type")
                    ),
                    score=score
                )
                for doc, score in zip(result.documents, result.scores)
            ]
        )

    except Exception as e:
        logger.error(f"Query error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post(
    "/context",
    response_model=ContextResponse,
    responses={400: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    tags=["Retrieval"]
)
async def get_context(
    request: ContextRequest,
    rag_system: ProductionPersonalityRAG = Depends(get_rag),
    _: bool = Depends(verify_api_key)
):
    """
    Get formatted context for LLM prompting.

    Returns a concatenated string of relevant content with source headers,
    ready to inject into an LLM prompt.

    **Example use:**
    ```python
    response = requests.post("/context", json={"query": "career advice", "personality_filter": "INTJ"})
    context = response.json()["context"]

    llm_prompt = f"Using this context:\\n{context}\\n\\nAnswer: {question}"
    ```
    """
    # Parse personality filter
    personality_filter = None
    mbti_filter = None

    if request.personality_filter:
        pf = request.personality_filter.strip()
        if pf.upper() in MBTI_TO_NAME:
            mbti_filter = pf.upper()
        elif pf in PERSONALITY_MAPPING:
            personality_filter = pf
        else:
            for name in PERSONALITY_MAPPING:
                if name.lower() == pf.lower():
                    personality_filter = name
                    break

    try:
        result = rag_system.retrieve(
            query=request.query,
            n_results=request.n_results,
            personality_filter=personality_filter,
            mbti_filter=mbti_filter,
            category_filter=request.category_filter.value if request.category_filter else None
        )

        # Format context
        context_parts = []
        for doc in result.documents:
            meta = doc.metadata
            header = f"[{meta.get('personality_name', 'Unknown')} ({meta.get('mbti_code', '?')}) - {meta.get('category', 'general')}]"
            context_parts.append(f"{header}\n{doc.content}")

        context = "\n\n---\n\n".join(context_parts)

        return ContextResponse(
            query=request.query,
            context=context,
            n_sources=len(result.documents)
        )

    except Exception as e:
        logger.error(f"Context error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post(
    "/council",
    response_model=CouncilResponse,
    responses={503: {"model": ErrorResponse}},
    tags=["Retrieval"]
)
async def council_query(
    request: CouncilRequest,
    rag_system: ProductionPersonalityRAG = Depends(get_rag),
    _: bool = Depends(verify_api_key)
):
    """
    Query multiple personality types for diverse perspectives.

    Returns context from each requested personality type, useful for
    building "council of minds" style applications that synthesize
    multiple viewpoints.

    If `personalities` is not specified, queries all 16 types.
    """
    # Validate personality names if provided
    personalities = request.personalities
    if personalities:
        valid_names = []
        for p in personalities:
            if p in PERSONALITY_MAPPING:
                valid_names.append(p)
            elif p.upper() in MBTI_TO_NAME:
                valid_names.append(MBTI_TO_NAME[p.upper()])
            else:
                for name in PERSONALITY_MAPPING:
                    if name.lower() == p.lower():
                        valid_names.append(name)
                        break
        personalities = valid_names if valid_names else None

    try:
        perspectives = rag_system.council_query(
            question=request.query,
            personalities=personalities,
            n_per_type=request.n_per_type
        )

        return CouncilResponse(
            query=request.query,
            perspectives=perspectives,
            personalities_queried=list(perspectives.keys())
        )

    except Exception as e:
        logger.error(f"Council error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )


# ============================================================================
# CLI ENTRY POINT
# ============================================================================

def run_server():
    """Run the API server."""
    import uvicorn
    uvicorn.run(
        "personality_rag.api:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=False,
        log_level="info"
    )


if __name__ == "__main__":
    run_server()
