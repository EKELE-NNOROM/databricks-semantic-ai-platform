"""
Chroma vector store wrapper for semantic retrieval.
"""

from typing import Any

import chromadb

from shared.config import Settings, get_settings
from shared.models import DocumentChunk, RetrievalHit
from vector_search.embeddings import EmbeddingService


class VectorStore:
    """
    Persists and queries document chunk embeddings in Chroma.

    Attributes:
        collection_name: Chroma collection identifier.
        embedder: Embedding service for upserts and queries.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        collection_name: str = "enterprise_docs",
    ) -> None:
        self.settings = settings or get_settings()
        self.collection_name = collection_name
        self.embedder = EmbeddingService()
        self._client = chromadb.PersistentClient(path=str(self.settings.vector_persist_dir))
        self._collection = self._client.get_or_create_collection(name=collection_name)

    def reset(self) -> None:
        """Drop and recreate the collection (used in tests and rebuilds)."""
        self._client.delete_collection(self.collection_name)
        self._collection = self._client.get_or_create_collection(name=self.collection_name)

    def upsert_chunks(self, chunks: list[DocumentChunk]) -> int:
        """
        Index chunks with embeddings and metadata filters.

        Args:
            chunks: Document chunks from the silver layer.

        Returns:
            Number of vectors upserted.
        """
        if not chunks:
            return 0
        ids: list[str] = []
        documents: list[str] = []
        embeddings: list[list[float]] = []
        metadatas: list[dict[str, Any]] = []
        for chunk, vector in self.embedder.embed_chunks(chunks):
            ids.append(chunk.chunk_id)
            documents.append(chunk.text)
            embeddings.append(vector)
            metadatas.append(
                {
                    "document_id": chunk.document_id,
                    "title": str(chunk.metadata.get("title", "")),
                    "source": str(chunk.metadata.get("source", "")),
                }
            )
        self._collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(ids)

    def search(self, query: str, top_k: int = 5) -> list[RetrievalHit]:
        """
        Semantic search over indexed chunks.

        Args:
            query: Natural language query.
            top_k: Maximum hits to return.

        Returns:
            Ranked ``RetrievalHit`` list with similarity scores.
        """
        if self._collection.count() == 0:
            return []
        query_embedding = self.embedder.embed(query)
        result = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, max(1, self._collection.count())),
        )
        hits: list[RetrievalHit] = []
        for idx, doc_id in enumerate(result["ids"][0]):
            distance = result["distances"][0][idx] if result.get("distances") else 0.0
            score = 1.0 / (1.0 + float(distance))
            hits.append(
                RetrievalHit(
                    chunk_id=doc_id,
                    score=score,
                    text=result["documents"][0][idx],
                    metadata=result["metadatas"][0][idx] or {},
                )
            )
        return hits
