"""
Embedding generation for document chunks.

Uses a deterministic hash embedding locally so the pipeline runs without
external APIs; swap ``embed`` for OpenAI/Cohere in production.
"""

import hashlib

import numpy as np

from shared.models import DocumentChunk


class EmbeddingService:
    """
    Produces fixed-size embedding vectors for text chunks.

    Attributes:
        dimension: Embedding vector length.
    """

    def __init__(self, dimension: int = 384) -> None:
        self.dimension = dimension

    def embed(self, text: str) -> list[float]:
        """
        Create a normalized embedding vector from text.

        Args:
            text: Input string to embed.

        Returns:
            List of floats of length ``dimension``.
        """
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        rng = np.random.default_rng(int.from_bytes(digest[:8], "big"))
        vector = rng.standard_normal(self.dimension)
        norm = np.linalg.norm(vector) or 1.0
        return (vector / norm).astype(float).tolist()

    def embed_chunks(self, chunks: list[DocumentChunk]) -> list[tuple[DocumentChunk, list[float]]]:
        """
        Embed a batch of document chunks.

        Args:
            chunks: Chunks to vectorize.

        Returns:
            Tuples of chunk and embedding vector.
        """
        return [(chunk, self.embed(chunk.text)) for chunk in chunks]
