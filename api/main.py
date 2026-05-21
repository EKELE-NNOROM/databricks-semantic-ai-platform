"""
FastAPI application entrypoint.

Exposes ``/health``, ``/ask``, ``/search``, ``/metrics``, and ``/feedback``.
"""

import time
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from agents.orchestrator import EnterpriseAgent
from api.dependencies import get_agent, get_metrics, get_platform, get_rag
from llmops.telemetry import TelemetryCollector
from rag.pipeline import RAGPipeline
from semantic_layer.metrics import SemanticMetricService
from shared.models import (
    AskRequest,
    AskResponse,
    FeedbackRequest,
    HealthResponse,
    MetricDefinition,
    SearchRequest,
    SearchResponse,
)

app = FastAPI(
    title="Databricks Semantic AI Platform",
    description="Enterprise AI API with Medallion data, semantic metrics, and RAG.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
if _FRONTEND.exists():
    app.mount("/ui", StaticFiles(directory=str(_FRONTEND), html=True), name="ui")


def _check_role(role: str | None, action: str) -> None:
    """Raise HTTP 403 if RBAC denies the action."""
    platform = get_platform()
    if not platform["rbac"].is_allowed(role or "guest", action):
        raise HTTPException(status_code=403, detail=f"Role '{role}' cannot perform '{action}'")


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """
    Platform health check.

    Returns:
        Component status map for load balancers and CI smoke tests.
    """
    settings = get_platform()["settings"]
    vector = get_platform()["vector_store"]
    return HealthResponse(
        status="ok",
        env=settings.env,
        components={
            "api": "ok",
            "vector_index": "ok" if vector._collection.count() >= 0 else "degraded",
            "data_dir": "ok" if settings.data_dir.exists() else "missing",
        },
    )


@app.post("/ask", response_model=AskResponse)
def ask(
    body: AskRequest,
    agent: Annotated[EnterpriseAgent, Depends(get_agent)],
    x_role: Annotated[str | None, Header()] = None,
) -> AskResponse:
    """
    AI assistant endpoint with grounded retrieval and metrics.

    Args:
        body: Question payload.
        agent: Injected enterprise agent.
        x_role: Optional role header for RBAC (``analyst``, ``admin``).

    Returns:
        Grounded answer with citations.
    """
    _check_role(x_role, "ask")
    platform = get_platform()
    platform["audit"].log_event("api.ask", actor=x_role or "guest", details={"question": body.question})
    return agent.ask(body.question)


@app.post("/search", response_model=SearchResponse)
def search(
    body: SearchRequest,
    rag: Annotated[RAGPipeline, Depends(get_rag)],
    x_role: Annotated[str | None, Header()] = None,
) -> SearchResponse:
    """
    Semantic search over the enterprise vector index.

    Args:
        body: Query and ``top_k``.
        rag: Injected RAG pipeline.
        x_role: Optional RBAC role header.

    Returns:
        Ranked retrieval hits.
    """
    _check_role(x_role, "search")
    started = time.perf_counter()
    hits = rag.retrieve(body.query, top_k=body.top_k)
    TelemetryCollector().record(
        endpoint="search",
        latency_ms=(time.perf_counter() - started) * 1000,
        tokens=0,
        hallucination_risk=0.0,
    )
    return SearchResponse(hits=hits)


@app.get("/metrics", response_model=list[MetricDefinition])
def list_metric_definitions(
    metrics: Annotated[SemanticMetricService, Depends(get_metrics)],
    x_role: Annotated[str | None, Header()] = None,
) -> list[MetricDefinition]:
    """
    List governed metric definitions (metrics-as-code).

    Args:
        metrics: Semantic metric service.
        x_role: Optional RBAC role header.

    Returns:
        Certified metric metadata.
    """
    _check_role(x_role, "read_metrics")
    return metrics.registry.list_metrics()


@app.get("/metrics/values")
def metric_values(
    metrics: Annotated[SemanticMetricService, Depends(get_metrics)],
    x_role: Annotated[str | None, Header()] = None,
) -> list[dict]:
    """
    Compute current metric values from gold layer exports.

    Args:
        metrics: Semantic metric service.
        x_role: Optional RBAC role header.

    Returns:
        JSON-serializable metric value list.
    """
    _check_role(x_role, "read_metrics")
    return [v.model_dump() for v in metrics.compute_all()]


@app.post("/feedback")
def feedback(
    body: FeedbackRequest,
    x_role: Annotated[str | None, Header()] = None,
) -> dict[str, str]:
    """
    Capture user feedback for LLMOps improvement loops.

    Args:
        body: Rating and optional comment.
        x_role: Optional RBAC role header.

    Returns:
        Acknowledgement payload.
    """
    _check_role(x_role, "feedback")
    platform = get_platform()
    platform["audit"].log_event(
        "api.feedback",
        actor=x_role or "guest",
        details=body.model_dump(),
    )
    return {"status": "received"}


@app.get("/")
def root_ui():
    """Serve the static UI index or API discovery payload."""
    index = _FRONTEND / "index.html"
    if index.exists():
        return FileResponse(index)
    return {"message": "API is running. Open /docs for Swagger UI."}


def run() -> None:
    """CLI entrypoint: ``dsap-api`` or ``python -m api.main``."""
    import uvicorn

    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    run()
