"""Fail-closed controls for the AGN local synthetic prototype.

This is a deterministic policy simulation, not a production policy engine.
It issues no real grants and authorizes no external effects.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum

from .domain.validation import require_non_empty, require_synthetic_id


class ActionClass(StrEnum):
    C0 = "C0"
    C1 = "C1"
    C2 = "C2"
    C3 = "C3"
    C4 = "C4"
    C5 = "C5"


class DecisionStatus(StrEnum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    INDETERMINATE = "INDETERMINATE"


@dataclass(frozen=True, slots=True)
class PolicyContext:
    actor_id: str
    venture_id: str
    action: str
    resource_id: str
    environment: str
    action_class: ActionClass
    evaluated_at: datetime
    external_effect: bool = False

    def __post_init__(self) -> None:
        require_synthetic_id(self.actor_id, "actor_id")
        require_synthetic_id(self.venture_id, "venture_id")
        require_synthetic_id(self.resource_id, "resource_id")
        require_non_empty(self.action, "action")
        require_non_empty(self.environment, "environment")
        if not isinstance(self.action_class, ActionClass):
            raise ValueError("action_class must be an ActionClass")
        if not isinstance(self.external_effect, bool):
            raise ValueError("external_effect must be boolean")
        _require_aware_datetime(self.evaluated_at, "evaluated_at")


@dataclass(frozen=True, slots=True)
class PolicyFixture:
    """Synthetic, expiring policy fixture; never a real approval or grant."""

    id: str
    venture_id: str
    action: str
    resource_id: str
    environment: str
    valid_from: datetime
    expires_at: datetime
    simulation_only: bool = field(default=True, init=False)

    def __post_init__(self) -> None:
        require_synthetic_id(self.id, "fixture_id")
        require_synthetic_id(self.venture_id, "venture_id")
        require_synthetic_id(self.resource_id, "resource_id")
        require_non_empty(self.action, "action")
        require_non_empty(self.environment, "environment")
        _require_aware_datetime(self.valid_from, "valid_from")
        _require_aware_datetime(self.expires_at, "expires_at")
        if self.expires_at <= self.valid_from:
            raise ValueError("expires_at must be later than valid_from")


@dataclass(frozen=True, slots=True)
class PolicyDecision:
    status: DecisionStatus
    rule_id: str
    reason: str
    fixture_id: str | None
    simulation_only: bool = True


class PolicyDeniedError(PermissionError):
    """Raised when a controlled synthetic operation is not ALLOW."""


def _require_aware_datetime(value: datetime, field_name: str) -> None:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be a timezone-aware datetime")


class FailClosedPolicyEngine:
    """Allow only a narrowly scoped, local, synthetic workflow simulation."""

    ALLOWED_ACTION = "SIMULATE_WORKFLOW"
    ALLOWED_ENVIRONMENT = "LOCAL_SANDBOX"

    def evaluate(
        self,
        context: PolicyContext | None,
        fixture: PolicyFixture | None,
    ) -> PolicyDecision:
        if context is None:
            return PolicyDecision(
                DecisionStatus.INDETERMINATE,
                "FC-001",
                "Missing policy context; default deny.",
                fixture.id if fixture else None,
            )
        if fixture is None:
            return PolicyDecision(
                DecisionStatus.INDETERMINATE,
                "FC-002",
                "Missing policy fixture; default deny.",
                None,
            )
        if not fixture.simulation_only:
            return self._deny("FC-003", "Non-simulated fixture is not accepted.", fixture)
        if context.external_effect:
            return self._deny("FC-004", "External effects are blocked in this prototype.", fixture)
        if context.action_class != ActionClass.C1:
            return self._deny("FC-005", "Only the C1 synthetic preparation class is in scope.", fixture)
        if context.environment != self.ALLOWED_ENVIRONMENT:
            return self._deny("FC-006", "Environment is outside LOCAL_SANDBOX.", fixture)
        if context.action != self.ALLOWED_ACTION:
            return self._deny("FC-007", "Action is outside the explicit allowlist.", fixture)
        if context.evaluated_at < fixture.valid_from or context.evaluated_at >= fixture.expires_at:
            return self._deny("FC-008", "Policy fixture is not currently valid or has expired.", fixture)
        if context.venture_id != fixture.venture_id:
            return self._deny("FC-009", "Venture scope mismatch.", fixture)
        if context.resource_id != fixture.resource_id:
            return self._deny("FC-010", "Resource scope mismatch.", fixture)
        if context.action != fixture.action:
            return self._deny("FC-011", "Action does not match fixture scope.", fixture)
        if context.environment != fixture.environment:
            return self._deny("FC-012", "Environment does not match fixture scope.", fixture)
        return PolicyDecision(
            DecisionStatus.ALLOW,
            "FC-ALLOW-001",
            "Allowed for this local synthetic simulation only; no external effect is authorized.",
            fixture.id,
        )

    @staticmethod
    def _deny(rule_id: str, reason: str, fixture: PolicyFixture) -> PolicyDecision:
        return PolicyDecision(DecisionStatus.DENY, rule_id, reason, fixture.id)


def block_external_effect(effect_name: str) -> PolicyDecision:
    """Return a denial for every requested external effect; performs no action."""
    require_non_empty(effect_name, "effect_name")
    return PolicyDecision(
        DecisionStatus.DENY,
        "FC-EXTERNAL-001",
        f"External effect blocked: {effect_name}.",
        None,
    )
