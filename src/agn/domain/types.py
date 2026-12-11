"""Enumerations for the first AGN domain-model slice.

Autonomy levels are descriptive labels only. They do not grant permissions.
"""

from enum import StrEnum


class AutonomyLevel(StrEnum):
    A0 = "A0"
    A1 = "A1"
    A2 = "A2"
    A3 = "A3"
    A4 = "A4"
    A5 = "A5"


class LifecycleStage(StrEnum):
    INTAKE = "INTAKE"
    ASSESSMENT = "ASSESSMENT"
    DECISION = "DECISION"
    DESIGN = "DESIGN"
    DEVELOPMENT = "DEVELOPMENT"
    OPERATIONS = "OPERATIONS"
    GROWTH = "GROWTH"


class AssessmentStatus(StrEnum):
    DRAFT = "DRAFT"
    COMPLETED = "COMPLETED"


class DecisionFixtureOutcome(StrEnum):
    PENDING = "PENDING"
    APPROVED_SIMULATED = "APPROVED_SIMULATED"
    REJECTED_SIMULATED = "REJECTED_SIMULATED"


class TaskStatus(StrEnum):
    DRAFT = "DRAFT"
    READY = "READY"
    IN_PROGRESS = "IN_PROGRESS"
    BLOCKED = "BLOCKED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class EvidenceKind(StrEnum):
    DOMAIN_EVENT = "DOMAIN_EVENT"
    DECISION_FIXTURE = "DECISION_FIXTURE"
    READBACK = "READBACK"
    TEST_RESULT = "TEST_RESULT"
