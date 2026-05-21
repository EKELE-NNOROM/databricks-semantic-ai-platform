"""
Silver cleansing and standardization transforms.
"""

from typing import Any


class SilverCleanser:
    """
    Normalizes bronze payloads into curated silver entities.

    Handles both CRM transaction rows and knowledge-base documents.
    """

    def cleanse_documents(self, bronze_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """
        Extract and standardize document entities from bronze payloads.

        Args:
            bronze_rows: Bronze rows whose payloads contain document fields.

        Returns:
            Silver document records with unified column names.
        """
        silver_docs: list[dict[str, Any]] = []
        for row in bronze_rows:
            payload = row["payload"]
            if "body" not in payload:
                continue
            silver_docs.append(
                {
                    "document_id": payload.get("document_id", row["record_id"]),
                    "source": payload.get("source", row["source"]),
                    "title": str(payload.get("title", "")).strip(),
                    "body": str(payload["body"]).strip(),
                    "ingested_at": row["ingested_at"],
                }
            )
        return silver_docs

    def cleanse_transactions(self, bronze_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """
        Standardize CRM/order transactions for gold aggregation.

        Args:
            bronze_rows: Bronze transaction payloads.

        Returns:
            Silver order fact rows.
        """
        silver_orders: list[dict[str, Any]] = []
        for row in bronze_rows:
            payload = row["payload"]
            if "amount_usd" not in payload:
                continue
            silver_orders.append(
                {
                    "order_id": payload["order_id"],
                    "customer_segment": payload["customer_segment"].lower(),
                    "amount_usd": float(payload["amount_usd"]),
                    "region": payload["region"],
                    "closed_at": payload["closed_at"],
                }
            )
        return silver_orders
