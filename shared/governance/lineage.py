"""
Data lineage tracking between medallion stages and AI artifacts.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class LineageEdge:
    """
    Directed lineage edge between two assets.

    Attributes:
        upstream: Source table or job output.
        downstream: Dependent table or index.
        job: Optional job name that produced the edge.
    """

    upstream: str
    downstream: str
    job: str | None = None


@dataclass
class LineageTracker:
    """
    In-memory lineage graph for demonstrations and tests.

    Attributes:
        edges: List of recorded lineage relationships.
    """

    edges: list[LineageEdge] = field(default_factory=list)

    def record(self, upstream: str, downstream: str, job: str | None = None) -> None:
        """
        Record a lineage relationship.

        Args:
            upstream: Parent asset identifier.
            downstream: Child asset identifier.
            job: Optional transformation job name.
        """
        self.edges.append(LineageEdge(upstream=upstream, downstream=downstream, job=job))

    def to_dict(self) -> dict[str, Any]:
        """
        Serialize lineage edges for API responses.

        Returns:
            Dictionary with an ``edges`` list suitable for JSON encoding.
        """
        return {
            "edges": [
                {"upstream": e.upstream, "downstream": e.downstream, "job": e.job}
                for e in self.edges
            ]
        }
