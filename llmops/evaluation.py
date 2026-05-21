"""
Evaluation harness for RAG quality regression tests.
"""

from dataclasses import dataclass

from rag.pipeline import RAGPipeline


@dataclass
class EvalCase:
    """
    Single RAG evaluation example.

    Attributes:
        question: Natural language query.
        expected_keywords: Tokens expected in top retrieval hit.
    """

    question: str
    expected_keywords: list[str]


class RAGEvaluator:
    """
    Runs lightweight retrieval precision checks for CI.
    """

    def __init__(self, rag: RAGPipeline) -> None:
        self.rag = rag

    def run(self, cases: list[EvalCase]) -> dict[str, float]:
        """
        Execute eval cases and return aggregate scores.

        Args:
            cases: List of questions with expected grounding keywords.

        Returns:
            Dictionary with ``pass_rate`` and ``case_count``.
        """
        passed = 0
        for case in cases:
            hits = self.rag.retrieve(case.question, top_k=3)
            if not hits:
                continue
            top_text = hits[0].text.lower()
            if any(keyword.lower() in top_text for keyword in case.expected_keywords):
                passed += 1
        count = len(cases) or 1
        return {"pass_rate": passed / count, "case_count": len(cases)}
