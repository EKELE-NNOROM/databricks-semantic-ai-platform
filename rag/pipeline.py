"""
RAG orchestration: retrieve → rerank → prompt → (optional) LLM.
"""

from semantic_layer.metrics import SemanticMetricService
from shared.models import MetricValue, RetrievalHit
from rag.prompts import PromptBuilder
from rag.rerank import Reranker
from vector_search.store import VectorStore


class RAGPipeline:
    """
    Hybrid retrieval-augmented generation pipeline.

    Attributes:
        vector_store: Vector index for document chunks.
        metric_service: Semantic metric computation.
        reranker: Post-retrieval reranker.
        prompt_builder: Grounded prompt assembler.
    """

    def __init__(
        self,
        vector_store: VectorStore,
        metric_service: SemanticMetricService,
    ) -> None:
        self.vector_store = vector_store
        self.metric_service = metric_service
        self.reranker = Reranker()
        self.prompt_builder = PromptBuilder()

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievalHit]:
        """
        Run vector search with reranking.

        Args:
            query: Natural language query.
            top_k: Final number of chunks to keep.

        Returns:
            Reranked retrieval hits.
        """
        hits = self.vector_store.search(query, top_k=top_k * 2)
        return self.reranker.rerank(query, hits, top_k=top_k)

    def build_prompt(self, question: str, top_k: int = 5) -> tuple[str, list[RetrievalHit], list[MetricValue]]:
        """
        Retrieve context and assemble a grounded prompt.

        Args:
            question: User question.
            top_k: Retrieval depth.

        Returns:
            Tuple of prompt text, citations, and metrics used.
        """
        hits = self.retrieve(question, top_k=top_k)
        metrics = self.metric_service.compute_all()
        prompt = self.prompt_builder.build(question, hits, metrics)
        return prompt, hits, metrics
