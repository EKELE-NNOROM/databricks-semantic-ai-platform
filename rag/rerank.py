"""
Lightweight reranker for retrieval candidates.
"""

from shared.models import RetrievalHit


class Reranker:
    """
    Re-scores hits using keyword overlap with the query.

    Production systems often swap this for a cross-encoder model.
    """

    def rerank(self, query: str, hits: list[RetrievalHit], top_k: int = 5) -> list[RetrievalHit]:
        """
        Boost hits that share tokens with the query.

        Args:
            query: User question or search string.
            hits: Initial vector retrieval hits.
            top_k: Number of hits to return after reranking.

        Returns:
            Reranked hits sorted by fused score descending.
        """
        query_tokens = set(query.lower().split())
        rescored: list[RetrievalHit] = []
        for hit in hits:
            doc_tokens = set(hit.text.lower().split())
            overlap = len(query_tokens & doc_tokens) / max(len(query_tokens), 1)
            fused = 0.7 * hit.score + 0.3 * overlap
            rescored.append(
                RetrievalHit(
                    chunk_id=hit.chunk_id,
                    score=fused,
                    text=hit.text,
                    metadata=hit.metadata,
                )
            )
        rescored.sort(key=lambda h: h.score, reverse=True)
        return rescored[:top_k]
