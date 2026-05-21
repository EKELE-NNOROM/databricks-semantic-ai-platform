"""
Bronze schema validation before silver promotion.
"""

from typing import Any


class BronzeValidator:
    """
    Validates required bronze envelope fields.

    In production Spark jobs, replace with explicit StructType checks
    and Delta constraints.
    """

    REQUIRED_FIELDS = ("record_id", "source", "payload", "ingested_at")

    def validate_row(self, row: dict[str, Any]) -> None:
        """
        Raise ``ValueError`` if a bronze row is missing required fields.

        Args:
            row: Bronze JSON row.

        Raises:
            ValueError: When required keys are absent.
        """
        missing = [field for field in self.REQUIRED_FIELDS if field not in row]
        if missing:
            raise ValueError(f"Bronze row missing fields: {missing}")

    def validate_batch(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """
        Validate all rows and return the same list if valid.

        Args:
            rows: Bronze batch.

        Returns:
            Validated rows (unchanged).
        """
        for row in rows:
            self.validate_row(row)
        return rows
