"""
Shared cross-cutting utilities for the Databricks Semantic AI Platform.

This package hosts configuration, domain models, and governance primitives
used by the data plane, AI plane, and API layers.
"""

from shared.config import Settings, get_settings

__all__ = ["Settings", "get_settings"]
