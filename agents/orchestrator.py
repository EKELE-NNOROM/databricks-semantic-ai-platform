"""
Enterprise agent orchestrator (LangGraph-style workflow without extra deps).

Workflow steps:
1. Plan — detect if question needs metrics, documents, or both
2. Retrieve — RAG pipeline
3. Generate — LLM with guardrails
4. Respond — structured ``AskResponse``
"""

import time

from llmops.guardrails import GuardrailService
from llmops.inference import LLMInferenceService
from llmops.telemetry import TelemetryCollector
from rag.pipeline import RAGPipeline
from shared.models import AskResponse


class EnterpriseAgent:
    """
    Governed enterprise assistant agent.

    Attributes:
        rag: Retrieval-augmented generation pipeline.
        llm: Inference service.
        guardrails: Output policy enforcement.
        telemetry: Observability collector.
    """

    def __init__(
        self,
        rag: RAGPipeline,
        llm: LLMInferenceService | None = None,
        guardrails: GuardrailService | None = None,
        telemetry: TelemetryCollector | None = None,
    ) -> None:
        self.rag = rag
        self.llm = llm or LLMInferenceService()
        self.guardrails = guardrails or GuardrailService()
        self.telemetry = telemetry or TelemetryCollector()

    def plan(self, question: str) -> dict[str, bool]:
        """
        Lightweight intent plan for tool routing.

        Args:
            question: User question.

        Returns:
            Flags indicating whether to pull metrics and/or documents.
        """
        q = question.lower()
        needs_metrics = any(
            token in q for token in ("revenue", "arr", "metric", "kpi", "segment", "sales")
        )
        needs_docs = any(
            token in q for token in ("policy", "health", "recognition", "document", "what is", "how")
        )
        return {
            "needs_metrics": needs_metrics or not needs_docs,
            "needs_docs": needs_docs or not needs_metrics,
        }

    def ask(self, question: str) -> AskResponse:
        """
        Run the full agent workflow for a user question.

        Args:
            question: Natural language question.

        Returns:
            Grounded ``AskResponse`` with citations and timing.
        """
        started = time.perf_counter()
        _plan = self.plan(question)
        prompt, citations, metrics = self.rag.build_prompt(question, top_k=5)
        context_text = " ".join(hit.text for hit in citations)
        answer, tokens = self.llm.generate(prompt, citations)
        safe_answer = self.guardrails.validate_answer(answer, has_citations=bool(citations))
        risk = self.guardrails.check_hallucination_risk(safe_answer, context_text)
        latency_ms = (time.perf_counter() - started) * 1000
        self.telemetry.record(
            endpoint="ask",
            latency_ms=latency_ms,
            tokens=tokens,
            hallucination_risk=risk,
            extra={"plan": _plan},
        )
        return AskResponse(
            answer=safe_answer,
            citations=citations,
            metrics_used=[m.name for m in metrics],
            latency_ms=round(latency_ms, 2),
        )
