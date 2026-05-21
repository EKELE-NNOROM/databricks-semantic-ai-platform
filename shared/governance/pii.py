"""
PII detection and masking for pipeline and API boundaries.
"""

import re
from typing import Any

_EMAIL = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")


def mask_pii(text: str) -> str:
    """
    Mask common PII patterns in free text.

    Args:
        text: Input string that may contain emails or SSN-like tokens.

    Returns:
        Text with sensitive tokens replaced by placeholders.
    """
    masked = _EMAIL.sub("[EMAIL_REDACTED]", text)
    return _SSN.sub("[SSN_REDACTED]", masked)


def mask_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """
    Recursively mask string fields in a JSON-like payload.

    Args:
        payload: Nested dictionary structure.

    Returns:
        Copy of the payload with string values passed through ``mask_pii``.
    """
    result: dict[str, Any] = {}
    for key, value in payload.items():
        if isinstance(value, str):
            result[key] = mask_pii(value)
        elif isinstance(value, dict):
            result[key] = mask_payload(value)
        else:
            result[key] = value
    return result
