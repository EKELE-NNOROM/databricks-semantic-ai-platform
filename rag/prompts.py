"""
Prompt templates for grounded RAG responses.
"""

from shared.models import MetricValue, RetrievalHit


class PromptBuilder:
    """
    Assembles LLM prompts with retrieved context and semantic metrics.
    """

    SYSTEM = (
        "You are an enterprise analytics assistant. "
        "Answer using ONLY the provided context and metrics. "
        "Cite sources by title when available. If context is insufficient, say so."
    )

    def build(
        self,
        question: str,
        hits: list[RetrievalHit],
        metrics: list[MetricValue],
    ) -> str:
        """
        Build a single user prompt with context blocks.

        Args:
            question: End-user question.
            hits: Reranked retrieval hits.
            metrics: Governed metric values from the semantic layer.

        Returns:
            Formatted prompt string for the LLM provider.
        """
        context_lines = []
        for hit in hits:
            title = hit.metadata.get("title", hit.chunk_id)
            context_lines.append(f"- [{title}] {hit.text}")
        metric_lines = [f"- {m.name}: {m.value} {m.dimensions}" for m in metrics]
        return (
            f"{self.SYSTEM}\n\n"
            f"Question: {question}\n\n"
            f"Context:\n" + "\n".join(context_lines or ["(none)"]) + "\n\n"
            f"Metrics:\n" + "\n".join(metric_lines or ["(none)"])
        )
