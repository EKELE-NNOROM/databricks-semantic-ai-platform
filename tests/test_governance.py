"""Unit tests for governance utilities."""

from shared.governance.pii import mask_pii
from shared.governance.rbac import RBACPolicy


def test_mask_pii_email() -> None:
    """Emails are redacted in free text."""
    assert "[EMAIL_REDACTED]" in mask_pii("Contact user@corp.com today")


def test_rbac_guest_cannot_ask() -> None:
    """Guest role is denied ask permission."""
    policy = RBACPolicy()
    assert policy.is_allowed("guest", "search")
    assert not policy.is_allowed("guest", "ask")
