"""
Intelligent chunking for RAG indexing from silver documents.
"""

from shared.models import DocumentChunk


class DocumentChunker:
    """
    Splits document bodies into overlapping chunks for embedding.

    Attributes:
        chunk_size: Maximum characters per chunk.
        overlap: Character overlap between consecutive chunks.
    """

    def __init__(self, chunk_size: int = 280, overlap: int = 40) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_document(self, document: dict) -> list[DocumentChunk]:
        """
        Chunk a single silver document record.

        Args:
            document: Silver document dict with ``document_id``, ``title``, ``body``.

        Returns:
            List of ``DocumentChunk`` ready for the vector index.
        """
        text = document["body"]
        document_id = document["document_id"]
        chunks: list[DocumentChunk] = []
        start = 0
        index = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{document_id}::chunk-{index}",
                        document_id=document_id,
                        text=chunk_text,
                        metadata={
                            "title": document.get("title", ""),
                            "source": document.get("source", ""),
                            "document_id": document_id,
                        },
                    )
                )
                index += 1
            if end >= len(text):
                break
            start = max(0, end - self.overlap)
        return chunks

    def chunk_batch(self, documents: list[dict]) -> list[DocumentChunk]:
        """
        Chunk multiple silver documents.

        Args:
            documents: Silver document list.

        Returns:
            Combined chunk list for all documents.
        """
        all_chunks: list[DocumentChunk] = []
        for doc in documents:
            all_chunks.extend(self.chunk_document(doc))
        return all_chunks
