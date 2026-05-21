"""
Source connectors for enterprise data landing in bronze.
"""

import json
from pathlib import Path
from typing import Any, Iterator

from shared.models import RawRecord


class FileSourceConnector:
    """
    Reads JSON array or JSON-lines files from a directory or file path.

    Attributes:
        path: File or directory containing source payloads.
        source_name: Logical source label stored on each ``RawRecord``.
    """

    def __init__(self, path: Path, source_name: str) -> None:
        self.path = path
        self.source_name = source_name

    def read(self) -> Iterator[dict[str, Any]]:
        """
        Yield raw payload dictionaries from the configured path.

        Yields:
            One dict per ingested row from JSON files.
        """
        if self.path.is_file():
            yield from self._read_file(self.path)
            return
        for file_path in sorted(self.path.glob("**/*.json")):
            yield from self._read_file(file_path)

    def _read_file(self, file_path: Path) -> Iterator[dict[str, Any]]:
        """Parse a single JSON file as an array or one object."""
        data = json.loads(file_path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            for item in data:
                yield item
        else:
            yield data

    def to_raw_records(self) -> list[RawRecord]:
        """
        Materialize all payloads as bronze-ready ``RawRecord`` instances.

        Returns:
            List of records with source metadata and ingest timestamps.
        """
        return [
            RawRecord(source=self.source_name, payload=payload)
            for payload in self.read()
        ]
