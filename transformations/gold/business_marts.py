"""
Gold business marts derived from silver order facts.
"""

from typing import Any


class GoldMartBuilder:
    """
    Builds aggregated gold tables used by the semantic layer and agents.
    """

    def build_segment_revenue(self, silver_orders: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """
        Aggregate closed-won revenue by customer segment.

        Args:
            silver_orders: Cleansed order fact rows.

        Returns:
            Gold mart rows with ``customer_segment`` and ``total_revenue_usd``.
        """
        totals: dict[str, float] = {}
        for order in silver_orders:
            segment = order["customer_segment"]
            totals[segment] = totals.get(segment, 0.0) + order["amount_usd"]
        return [
            {"customer_segment": segment, "total_revenue_usd": round(amount, 2)}
            for segment, amount in sorted(totals.items())
        ]

    def build_total_arr(self, silver_orders: list[dict[str, Any]]) -> float:
        """
        Compute total ARR proxy as sum of order amounts.

        Args:
            silver_orders: Cleansed order fact rows.

        Returns:
            Total revenue across all orders.
        """
        return round(sum(order["amount_usd"] for order in silver_orders), 2)
