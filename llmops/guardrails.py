"""
AI governance guardrails applied before returning responses.
"""

from shared.governance.pii import mask_pii


class GuardrailService:
    """
    Validates model outputs for policy compliance.

    Checks include empty responses, PII leakage, and minimum grounding signals.
    """

    def validate_answer(self, answer: str, has_citations: bool) -> str:
        """
        Apply output guardrails and return a safe answer string.

        Args:
            answer: Raw model output.
            has_citations: Whether retrieval supplied supporting context.

        Returns:
            Sanitized answer text, or a safe fallback message.
        """
        if not answer or not answer.strip():
            return "I could not generate a response. Please rephrase your question."
        safe = mask_pii(answer.strip())
        if not has_citations and "insufficient" not in safe.lower():
            safe += "\n\n_Note: response had limited retrieved context._"
        return safe

    def check_hallucination_risk(self, answer: str, context_text: str) -> float:
        """
        Estimate hallucination risk via token overlap heuristic.

        Args:
            answer: Model answer text.
            context_text: Concatenated retrieval context.

        Returns:
            Risk score in ``[0, 1]`` where lower is better grounded.
        """
        if not answer.strip():
            return 1.0
        answer_tokens = set(answer.lower().split())
        context_tokens = set(context_text.lower().split())
        if not answer_tokens:
            return 1.0
        overlap = len(answer_tokens & context_tokens) / len(answer_tokens)
        return round(1.0 - overlap, 3)
