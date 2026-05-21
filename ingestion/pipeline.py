"""
Bronze landing pipeline orchestration.
"""

import json
from pathlib import Path

from ingestion.sources import FileSourceConnector
from shared.config import Settings, get_settings
from shared.governance.lineage import LineageTracker
from shared.governance.pii import mask_payload
from shared.models import RawRecord


class IngestionPipeline:
    """
    Lands validated raw records into the bronze layer.

    Locally persists JSON-lines under ``{data_dir}/bronze/{source}.jsonl``.
    On Databricks, replace ``write_bronze`` with Delta ``merge``/``append``.

    Attributes:
        settings: Platform configuration.
        lineage: Lineage tracker for bronze assets.
    """

    def __init__(
        self,
        settings: Settings | None = None,
        lineage: LineageTracker | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.lineage = lineage or LineageTracker()

    def ingest_file(self, source_name: str, file_path: Path) -> Path:
        """
        Ingest a JSON file into bronze.

        Args:
            source_name: Logical source identifier.
            file_path: Path to the source file.

        Returns:
            Path to the written bronze artifact.
        """
        connector = FileSourceConnector(file_path, source_name)
        records = connector.to_raw_records()
        return self.write_bronze(source_name, records, upstream=str(file_path))

    def write_bronze(
        self,
        source_name: str,
        records: list[RawRecord],
        upstream: str,
    ) -> Path:
        """
        Persist bronze records with schema enforcement and PII masking.

        Args:
            source_name: Bronze partition key.
            records: Raw records to land.
            upstream: Lineage parent asset path or table.

        Returns:
            Path to the bronze JSONL file.
        """
        bronze_file = self.settings.bronze_path() / f"{source_name}.jsonl"
        with bronze_file.open("w", encoding="utf-8") as handle:
            for record in records:
                safe_payload = mask_payload(record.payload)
                row = {
                    "record_id": record.record_id,
                    "source": record.source,
                    "payload": safe_payload,
                    "ingested_at": record.ingested_at.isoformat(),
                }
                handle.write(json.dumps(row) + "\n")

        downstream = f"{self.settings.catalog}.{self.settings.bronze_schema}.{source_name}"
        self.lineage.record(upstream=upstream, downstream=downstream, job="ingestion.bronze_landing")
        return bronze_file

    def load_bronze(self, source_name: str) -> list[dict]:
        """
        Load bronze rows for downstream silver processing.

        Args:
            source_name: Bronze source partition to read.

        Returns:
            List of bronze row dictionaries.
        """
        bronze_file = self.settings.bronze_path() / f"{source_name}.jsonl"
        if not bronze_file.exists():
            return []
        rows: list[dict] = []
        for line in bronze_file.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
        return rows
