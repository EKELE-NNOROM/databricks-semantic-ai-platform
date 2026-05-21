"""
Role-based access control policy simulation.
"""

from dataclasses import dataclass, field


@dataclass
class RBACPolicy:
    """
    In-memory RBAC policy for API and metric access.

    Attributes:
        role_permissions: Mapping of role name to allowed actions.
    """

    role_permissions: dict[str, set[str]] = field(
        default_factory=lambda: {
            "analyst": {"read_metrics", "search", "ask"},
            "admin": {"read_metrics", "search", "ask", "feedback", "admin"},
            "guest": {"search"},
        }
    )

    def is_allowed(self, role: str, action: str) -> bool:
        """
        Check whether a role may perform an action.

        Args:
            role: Caller role (e.g. ``analyst``).
            action: Action identifier (e.g. ``ask``).

        Returns:
            True if permitted, False otherwise.
        """
        return action in self.role_permissions.get(role, set())
