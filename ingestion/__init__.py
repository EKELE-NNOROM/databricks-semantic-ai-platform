"""
Data ingestion package: lands raw records into the bronze medallion layer.

Supports batch file ingestion locally; PySpark/Databricks jobs use the same
contracts with Delta Lake as the physical store.
"""

from ingestion.pipeline import IngestionPipeline

__all__ = ["IngestionPipeline"]
