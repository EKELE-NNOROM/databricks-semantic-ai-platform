"""
Vector search: embeddings and Chroma-backed retrieval indexes.
"""

from vector_search.embeddings import EmbeddingService
from vector_search.store import VectorStore

__all__ = ["EmbeddingService", "VectorStore"]
