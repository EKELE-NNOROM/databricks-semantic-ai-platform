"""
End-to-end medallion pipeline: bronze validation → silver → gold persistence.
"""

import json
from pathlib import Path

from shared.config import Settings, get_settings
from shared.governance.lineage import LineageTracker
from shared.models import DocumentChunk
from transformations.bronze.validator import BronzeValidator
from transformations.gold.business_marts import GoldMartBuilder
from transformations.silver.chunking import DocumentChunker
from transformations.silver.cleansing import SilverCleanser


class MedallionPipeline:
    """
    Promotes bronze sources to silver and gold datasets on local disk.

    Attributes:
        settings: Platform paths and catalog names.
        lineage: Lineage tracker shared with ingestion.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        lineage: LineageTracker | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.lineage = lineage or LineageTracker()
        self.validator = BronzeValidator()
        self.cleanser = SilverCleanser()
        self.chunker = DocumentChunker()
        self.gold_builder = GoldMartBuilder()

    def run(self, bronze_rows: list[dict], source_name: str) -> dict[str, Path]:
        """
        Execute silver and gold transforms for one bronze source.

        Args:
            bronze_rows: Rows loaded from bronze.
            source_name: Source partition name.

        Returns:
            Dictionary of artifact paths keyed by layer output name.
        """
        self.validator.validate_batch(bronze_rows)
        outputs: dict[str, Path] = {}

        documents = self.cleanser.cleanse_documents(bronze_rows)
        if documents:
            doc_path = self._write_json(self.settings.silver_path() / f"{source_name}_documents.json", documents)
            outputs["silver_documents"] = doc_path
            chunks = self.chunker.chunk_batch(documents)
            chunk_path = self._write_chunks(chunks)
            outputs["silver_chunks"] = chunk_path
            self.lineage.record(
                upstream=f"{self.settings.catalog}.{self.settings.bronze_schema}.{source_name}",
                downstream=str(doc_path),
                job="transformations.silver.documents",
            )

        orders = self.cleanser.cleanse_transactions(bronze_rows)
        if orders:
            order_path = self._write_json(self.settings.silver_path() / f"{source_name}_orders.json", orders)
            outputs["silver_orders"] = order_path
            segment_mart = self.gold_builder.build_segment_revenue(orders)
            mart_path = self._write_json(self.settings.gold_path() / "segment_revenue.json", segment_mart)
            outputs["gold_segment_revenue"] = mart_path
            total_arr = self.gold_builder.build_total_arr(orders)
            arr_path = self._write_json(
                self.settings.gold_path() / "total_arr.json",
                {"total_arr_usd": total_arr},
            )
            outputs["gold_total_arr"] = arr_path
            self.lineage.record(
                upstream=str(order_path),
                downstream=str(mart_path),
                job="transformations.gold.segment_revenue",
            )

        return outputs

    def _write_json(self, path: Path, data: object) -> Path:
        """Write JSON artifact and return its path."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return path

    def _write_chunks(self, chunks: list[DocumentChunk]) -> Path:
        """Persist document chunks for the vector indexing job."""
        path = self.settings.silver_path() / "document_chunks.json"
        payload = [chunk.model_dump() for chunk in chunks]
        return self._write_json(path, payload)

    def load_chunks(self) -> list[DocumentChunk]:
        """
        Load silver chunks produced by the pipeline.

        Returns:
            Parsed ``DocumentChunk`` list (empty if not yet generated).
        """
        path = self.settings.silver_path() / "document_chunks.json"
        if not path.exists():
            return []
        raw = json.loads(path.read_text(encoding="utf-8"))
        return [DocumentChunk(**item) for item in raw]
