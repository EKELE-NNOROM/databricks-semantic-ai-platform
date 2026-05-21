"""
Structured audit logging for governed AI and data operations.
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger("dsap.audit")


class AuditLogger:
    """
    Append-only JSON-lines audit logger.

    Attributes:
        log_path: File path for audit events.
    """

    def __init__(self, log_path: Path) -> None:
        self.log_path = log_path
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log_event(self, event_type: str, actor: str, details: dict[str, Any]) -> None:
        """
        Record a governance audit event.

        Args:
            event_type: Event category (e.g. ``api.ask``).
            actor: User or service principal identifier.
            details: Arbitrary structured context.
        """
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "actor": actor,
            "details": details,
        }
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
        logger.info("audit %s by %s", event_type, actor)
