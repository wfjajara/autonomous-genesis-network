"""Immutable domain records for the AGN local prototype.

These records describe simulated work only. They do not authorize real-world
actions, perform dispatch, persist data, or communicate with external systems.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .types import (
    AssessmentStatus,
    AutonomyLevel,
    DecisionFixtureOutcome,
    EvidenceKind,
    LifecycleStage,
    TaskStatus,
)
from .validation import require_non_empty, require_synthetic_id


@dataclass(frozen=True, slots=True)
class Venture:
    id: str
    name: str
    stage: LifecycleStage = LifecycleStage.INTAKE
    autonomy_level: AutonomyLevel = AutonomyLevel.A0

    def __post_init__(self) -> None:
        require_synthetic_id(self.id)
        require_non_empty(self.name, "name")


@dataclass(frozen=True, slots=True)
class Assessment:
    id: str
    venture_id: str
    status: AssessmentStatus = AssessmentStatus.DRAFT
    summary: str = ""

    def __post_init__(self) -> None:
        require_synthetic_id(self.id)
        require_synthetic_id(self.venture_id, "venture_id")


@dataclass(frozen=True, slots=True)
class DecisionFixture:
    """A test fixture, never a real CEO approval or authorization."""

    id: str
    venture_id: str
    outcome: DecisionFixtureOutcome = DecisionFixtureOutcome.PENDING
    rationale: str = ""
    simulation_only: bool = field(default=True, init=False)

    def __post_init__(self) -> None:
        require_synthetic_id(self.id)
        require_synthetic_id(self.venture_id, "venture_id")


@dataclass(frozen=True, slots=True)
class WorkRequest:
    id: str
    venture_id: str
    objective: str
    source_assessment_id: str | None = None

    def __post_init__(self) -> None:
        require_synthetic_id(self.id)
        require_synthetic_id(self.venture_id, "venture_id")
        require_non_empty(self.objective, "objective")
        if self.source_assessment_id is not None:
            require_synthetic_id(self.source_assessment_id, "source_assessment_id")


@dataclass(frozen=True, slots=True)
class ExecutionPlan:
    id: str
    work_request_id: str
    steps: tuple[str, ...]

    def __post_init__(self) -> None:
        require_synthetic_id(self.id)
        require_synthetic_id(self.work_request_id, "work_request_id")
        if not self.steps:
            raise ValueError("steps must contain at least one planned step")
        for step in self.steps:
            require_non_empty(step, "step")


@dataclass(frozen=True, slots=True)
class Task:
    id: str
    plan_id: str
    title: str
    status: TaskStatus = TaskStatus.DRAFT

    def __post_init__(self) -> None:
        require_synthetic_id(self.id)
        require_synthetic_id(self.plan_id, "plan_id")
        require_non_empty(self.title, "title")


@dataclass(frozen=True, slots=True)
class EvidenceRecord:
    id: str
    subject_id: str
    kind: EvidenceKind
    description: str

    def __post_init__(self) -> None:
        require_synthetic_id(self.id)
        require_synthetic_id(self.subject_id, "subject_id")
        require_non_empty(self.description, "description")
