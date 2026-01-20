"""
Pydantic models for API requests and responses.
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum


# ============================================================================
# ENUMS
# ============================================================================

class PersonalityName(str, Enum):
    """Valid personality type names."""
    ARCHITECT = "Architect"
    LOGICIAN = "Logician"
    COMMANDER = "Commander"
    DEBATER = "Debater"
    ADVOCATE = "Advocate"
    MEDIATOR = "Mediator"
    PROTAGONIST = "Protagonist"
    CAMPAIGNER = "Campaigner"
    LOGISTICIAN = "Logistician"
    DEFENDER = "Defender"
    EXECUTIVE = "Executive"
    CONSUL = "Consul"
    VIRTUOSO = "Virtuoso"
    ADVENTURER = "Adventurer"
    ENTREPRENEUR = "Entrepreneur"
    ENTERTAINER = "Entertainer"


class MBTICode(str, Enum):
    """Valid MBTI codes."""
    INTJ = "INTJ"
    INTP = "INTP"
    ENTJ = "ENTJ"
    ENTP = "ENTP"
    INFJ = "INFJ"
    INFP = "INFP"
    ENFJ = "ENFJ"
    ENFP = "ENFP"
    ISTJ = "ISTJ"
    ISFJ = "ISFJ"
    ESTJ = "ESTJ"
    ESFJ = "ESFJ"
    ISTP = "ISTP"
    ISFP = "ISFP"
    ESTP = "ESTP"
    ESFP = "ESFP"


class PersonalityGroup(str, Enum):
    """Personality group categories."""
    ANALYST = "Analyst"
    DIPLOMAT = "Diplomat"
    SENTINEL = "Sentinel"
    EXPLORER = "Explorer"


class Category(str, Enum):
    """Content categories."""
    CAREER = "career"
    RELATIONSHIPS = "relationships"
    PERSONAL_GROWTH = "personal_growth"


# ============================================================================
# REQUEST MODELS
# ============================================================================

class QueryRequest(BaseModel):
    """Request model for querying the RAG system."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="The search query or question"
    )
    n_results: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of results to return"
    )
    personality_filter: Optional[str] = Field(
        default=None,
        description="Filter by personality name (e.g., 'Architect') or MBTI code (e.g., 'INTJ')"
    )
    category_filter: Optional[Category] = Field(
        default=None,
        description="Filter by content category"
    )
    group_filter: Optional[PersonalityGroup] = Field(
        default=None,
        description="Filter by personality group"
    )
    use_hybrid: bool = Field(
        default=True,
        description="Use hybrid BM25 + vector search"
    )
    use_reranking: bool = Field(
        default=True,
        description="Apply cross-encoder re-ranking"
    )
    use_query_expansion: bool = Field(
        default=True,
        description="Expand query with synonyms and variations"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "query": "How do introverts handle leadership roles?",
                "n_results": 5,
                "personality_filter": "Architect",
                "category_filter": "career",
                "use_hybrid": True,
                "use_reranking": True
            }
        }


class ContextRequest(BaseModel):
    """Request model for getting LLM-ready context."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="The question to get context for"
    )
    n_results: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Number of context chunks to include"
    )
    personality_filter: Optional[str] = Field(
        default=None,
        description="Filter by personality name or MBTI code"
    )
    category_filter: Optional[Category] = Field(
        default=None,
        description="Filter by content category"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What motivates this personality type?",
                "n_results": 3,
                "personality_filter": "ENFP"
            }
        }


class CouncilRequest(BaseModel):
    """Request model for multi-personality council query."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="The question to ask the council"
    )
    personalities: Optional[List[str]] = Field(
        default=None,
        description="List of personality names to query (default: all 16 types)"
    )
    n_per_type: int = Field(
        default=2,
        ge=1,
        le=5,
        description="Number of results per personality type"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "query": "How do you approach making important life decisions?",
                "personalities": ["Architect", "Advocate", "Logistician", "Virtuoso"],
                "n_per_type": 2
            }
        }


# ============================================================================
# RESPONSE MODELS
# ============================================================================

class DocumentMetadata(BaseModel):
    """Metadata for a retrieved document."""

    personality_name: str
    mbti_code: str
    group: str
    category: str
    traits: Optional[str] = None
    source_file: Optional[str] = None
    chunk_type: Optional[str] = None


class RetrievedDocument(BaseModel):
    """A single retrieved document."""

    content: str
    metadata: DocumentMetadata
    score: float = Field(ge=0, le=1)


class QueryResponse(BaseModel):
    """Response model for query endpoint."""

    query: str
    retrieval_method: str
    n_results: int
    results: List[RetrievedDocument]

    class Config:
        json_schema_extra = {
            "example": {
                "query": "How do introverts handle leadership?",
                "retrieval_method": "hybrid",
                "n_results": 2,
                "results": [
                    {
                        "content": "INTJs approach leadership with strategic vision...",
                        "metadata": {
                            "personality_name": "Architect",
                            "mbti_code": "INTJ",
                            "group": "Analyst",
                            "category": "career"
                        },
                        "score": 0.85
                    }
                ]
            }
        }


class ContextResponse(BaseModel):
    """Response model for context endpoint."""

    query: str
    context: str
    n_sources: int

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What motivates ENFPs?",
                "context": "[Campaigner (ENFP) - career]\nENFPs are motivated by...",
                "n_sources": 3
            }
        }


class CouncilResponse(BaseModel):
    """Response model for council endpoint."""

    query: str
    perspectives: Dict[str, str]
    personalities_queried: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "query": "How do you handle stress?",
                "perspectives": {
                    "Architect": "[Architect (INTJ) - personal_growth]\nArchitects handle stress by...",
                    "Advocate": "[Advocate (INFJ) - personal_growth]\nAdvocates seek solitude..."
                },
                "personalities_queried": ["Architect", "Advocate"]
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check."""

    status: str
    ready: bool
    device: str
    stats: Dict[str, Any]


class PersonalityInfo(BaseModel):
    """Information about a personality type."""

    name: str
    mbti_code: str
    group: str
    traits: List[str]


class PersonalitiesResponse(BaseModel):
    """Response model for listing personalities."""

    personalities: List[PersonalityInfo]
    total: int


class ErrorResponse(BaseModel):
    """Error response model."""

    error: str
    detail: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "error": "Invalid personality filter",
                "detail": "Unknown personality: 'Wizard'. Valid options: Architect, Logician, ..."
            }
        }
