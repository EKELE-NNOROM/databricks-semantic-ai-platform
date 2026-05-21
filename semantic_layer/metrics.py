"""
Semantic metric registry and computation from gold marts.
"""

import json
from pathlib import Path

import yaml

from shared.models import MetricDefinition, MetricValue


class MetricRegistry:
    """
    Loads governed metric definitions from YAML (dbt Semantic Layer style).

    Attributes:
        definitions: Certified metric metadata keyed by name.
    """

    def __init__(self, yaml_path: Path | None = None) -> None:
        path = yaml_path or Path(__file__).parent / "metrics.yaml"
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        self.definitions: dict[str, MetricDefinition] = {}
        for item in raw.get("metrics", []):
            metric = MetricDefinition(**item)
            self.definitions[metric.name] = metric

    def list_metrics(self) -> list[MetricDefinition]:
        """
        Return all registered metric definitions.

        Returns:
            List of ``MetricDefinition`` objects.
        """
        return list(self.definitions.values())


class SemanticMetricService:
    """
    Computes metric values from gold layer JSON artifacts.

    In production, queries execute against Databricks SQL / metric views.
    """

    def __init__(self, gold_dir: Path, registry: MetricRegistry | None = None) -> None:
        self.gold_dir = gold_dir
        self.registry = registry or MetricRegistry()

    def compute_all(self) -> list[MetricValue]:
        """
        Evaluate all registered metrics against local gold exports.

        Returns:
            List of computed ``MetricValue`` results.
        """
        values: list[MetricValue] = []
        total_path = self.gold_dir / "total_arr.json"
        if total_path.exists() and "total_arr_usd" in self.registry.definitions:
            data = json.loads(total_path.read_text(encoding="utf-8"))
            values.append(MetricValue(name="total_arr_usd", value=float(data["total_arr_usd"])))

        segment_path = self.gold_dir / "segment_revenue.json"
        if segment_path.exists():
            rows = json.loads(segment_path.read_text(encoding="utf-8"))
            for row in rows:
                values.append(
                    MetricValue(
                        name="revenue_by_segment",
                        value=float(row["total_revenue_usd"]),
                        dimensions={"customer_segment": row["customer_segment"]},
                    )
                )
        return values

    def get_metric(self, name: str) -> MetricValue | list[MetricValue] | None:
        """
        Fetch a single metric by name.

        Args:
            name: Metric identifier from the registry.

        Returns:
            One value, list of dimensional values, or None if unknown.
        """
        computed = {v.name: v for v in self.compute_all()}
        if name == "revenue_by_segment":
            return [v for v in self.compute_all() if v.name == name]
        return computed.get(name)
