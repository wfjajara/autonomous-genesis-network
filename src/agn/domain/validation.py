"""Small, dependency-free domain validation helpers."""

from __future__ import annotations


def require_synthetic_id(value: str, field_name: str = "id") -> None:
    """Reject identifiers that are not explicitly marked as synthetic."""
    if not isinstance(value, str) or not value.startswith("SYN-") or len(value) <= 4:
        raise ValueError(f"{field_name} must use the SYN-* synthetic identifier namespace")


def require_non_empty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
