"""
Pydantic domain models shared across ingestion, RAG, agents, and the API.

These models define stable contracts between pipeline stages and HTTP endpoints.
"""

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc)


class RawRecord(BaseModel):
    """
    A single raw event landed in the bronze layer.

    Attributes:
        record_id: Stable identifier for the ingested row.
        source: Upstream system name (e.g. ``crm``, ``docs``).
        payload: Raw JSON-compatible body.
        ingested_at: Landing timestamp in UTC.
    """

    record_id: str = Field(default_factory=lambda: str(uuid4()))
    source: str
    payload: dict[str, Any]
    ingested_at: datetime = Field(default_factory=utc_now)


class DocumentChunk(BaseModel):
    """
    A text chunk prepared for embedding and retrieval.

    Attributes:
        chunk_id: Unique chunk identifier.
        document_id: Parent document identifier.
        text: Chunk body used for embedding.
        metadata: Filters and lineage (source, title, etc.).
    """

    chunk_id: str
    document_id: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class RetrievalHit(BaseModel):
    """
    A document chunk returned by vector or hybrid search.

    Attributes:
        chunk_id: Matched chunk identifier.
        score: Similarity or fused rank score.
        text: Chunk text snippet.
        metadata: Associated metadata for citations.
    """

    chunk_id: str
    score: float
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class MetricDefinition(BaseModel):
    """
    Governed semantic metric definition (metrics-as-code).

    Attributes:
        name: Metric identifier exposed on ``/metrics``.
        label: Human-readable name.
        description: Business definition.
        sql_expression: Logical SQL or formula description.
        dimensions: Allowed slice dimensions.
    """

    name: str
    label: str
    description: str
    sql_expression: str
    dimensions: list[str] = Field(default_factory=list)


class MetricValue(BaseModel):
    """
    Computed metric value for a point in time.

    Attributes:
        name: Metric identifier.
        value: Numeric result.
        dimensions: Dimension key-values for the slice.
        as_of: Timestamp of the calculation.
    """

    name: str
    value: float
    dimensions: dict[str, str] = Field(default_factory=dict)
    as_of: datetime = Field(default_factory=utc_now)


class AskRequest(BaseModel):
    """Request body for the ``/ask`` assistant endpoint."""

    question: str
    session_id: str | None = None


class AskResponse(BaseModel):
    """
    Grounded assistant response with citations.

    Attributes:
        answer: Final natural-language answer.
        citations: Retrieval hits supporting the answer.
        metrics_used: Semantic metrics referenced by the agent.
        latency_ms: End-to-end server processing time.
    """

    answer: str
    citations: list[RetrievalHit] = Field(default_factory=list)
    metrics_used: list[str] = Field(default_factory=list)
    latency_ms: float = 0.0


class SearchRequest(BaseModel):
    """Request body for semantic ``/search``."""

    query: str
    top_k: int = 5


class SearchResponse(BaseModel):
    """Semantic search results."""

    hits: list[RetrievalHit]


class FeedbackRequest(BaseModel):
    """User feedback captured for LLMOps improvement loops."""

    session_id: str | None = None
    rating: int = Field(ge=1, le=5)
    comment: str | None = None


class HealthResponse(BaseModel):
    """Platform health summary."""

    status: str
    env: str
    components: dict[str, str]
