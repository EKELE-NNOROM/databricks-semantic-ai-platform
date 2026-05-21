"""
AI observability: latency, tokens, and quality signals.
"""

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class TelemetryCollector:
    """
    Collects inference telemetry for LLMOps dashboards.

    Attributes:
        log_path: JSON-lines file for telemetry events.
        events: In-memory buffer (also flushed to disk).
    """

    log_path: Path = Path("./data/telemetry.jsonl")
    events: list[dict[str, Any]] = field(default_factory=list)

    def record(
        self,
        endpoint: str,
        latency_ms: float,
        tokens: int,
        hallucination_risk: float,
        extra: dict[str, Any] | None = None,
    ) -> None:
        """
        Record one inference or search event.

        Args:
            endpoint: API route name.
            latency_ms: Wall-clock milliseconds.
            tokens: Estimated or actual token usage.
            hallucination_risk: Grounding risk score from guardrails.
            extra: Additional structured metadata.
        """
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "endpoint": endpoint,
            "latency_ms": latency_ms,
            "tokens": tokens,
            "hallucination_risk": hallucination_risk,
            "extra": extra or {},
        }
        self.events.append(event)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event) + "\n")
