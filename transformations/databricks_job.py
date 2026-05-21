"""
Databricks PySpark job entrypoint (deploy on cluster or Workflows).

This module documents the production execution path. Local development uses
``transformations.pipeline.MedallionPipeline`` with on-disk JSON artifacts.

Example Workflow task:
    spark_python_task:
      python_file: transformations/databricks_job.py
"""

from __future__ import annotations


def run_medallion_job() -> None:
    """
    Execute medallion transforms on Databricks with Spark + Delta.

    Replace the placeholder below with PySpark reads/writes, for example:
    ``spark.read.table("bronze.documents")`` → silver → gold Delta tables.

    Raises:
        NotImplementedError: Until wired to a live Spark session.
    """
    raise NotImplementedError(
        "Deploy on Databricks with PySpark. See transformations/pipeline.py for local logic."
    )


if __name__ == "__main__":
    run_medallion_job()
