"""
FastAPI dependency injection for platform services.
"""

from functools import lru_cache

from agents.orchestrator import EnterpriseAgent
from llmops.inference import LLMInferenceService
from rag.pipeline import RAGPipeline
from semantic_layer.metrics import SemanticMetricService
from shared.config import get_settings
from shared.governance.audit import AuditLogger
from shared.governance.lineage import LineageTracker
from shared.governance.rbac import RBACPolicy
from vector_search.store import VectorStore


@lru_cache
def get_platform() -> dict:
    """
    Build and cache the platform service graph for the API process.

    Returns:
        Dictionary of shared singletons (agent, rag, metrics, etc.).
    """
    settings = get_settings()
    vector_store = VectorStore(settings=settings)
    metric_service = SemanticMetricService(settings.gold_path())
    rag = RAGPipeline(vector_store=vector_store, metric_service=metric_service)
    agent = EnterpriseAgent(rag=rag, llm=LLMInferenceService(settings=settings))
    return {
        "settings": settings,
        "vector_store": vector_store,
        "metric_service": metric_service,
        "rag": rag,
        "agent": agent,
        "rbac": RBACPolicy(),
        "audit": AuditLogger(settings.data_dir / "audit.jsonl"),
        "lineage": LineageTracker(),
    }


def get_agent() -> EnterpriseAgent:
    """Return the cached enterprise agent instance."""
    return get_platform()["agent"]


def get_rag() -> RAGPipeline:
    """Return the cached RAG pipeline instance."""
    return get_platform()["rag"]


def get_metrics() -> SemanticMetricService:
    """Return the cached semantic metric service."""
    return get_platform()["metric_service"]
