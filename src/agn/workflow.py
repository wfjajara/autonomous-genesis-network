"""Deterministic, in-memory workflow for the AGN local prototype.

This module coordinates synthetic runs only. It performs no persistence, network
access, agent dispatch, policy enforcement, or real-world action.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from .domain.models import (
    Assessment,
    DecisionFixture,
    ExecutionPlan,
    Task,
    Venture,
    WorkRequest,
)
from .domain.types import DecisionFixtureOutcome, TaskStatus
from .domain.validation import require_non_empty, require_synthetic_id
from .controls import (
    DecisionStatus,
    FailClosedPolicyEngine,
    PolicyContext,
    PolicyDeniedError,
    PolicyFixture,
)


class WorkflowStage(StrEnum):
    INTAKE_RECORDED = "INTAKE_RECORDED"
    ASSESSMENT_DRAFTED = "ASSESSMENT_DRAFTED"
    DECISION_SIMULATED = "DECISION_SIMULATED"
    WAITING_FOR_SIMULATED_DECISION = "WAITING_FOR_SIMULATED_DECISION"
    STOPPED_BY_SIMULATED_REJECTION = "STOPPED_BY_SIMULATED_REJECTION"
    WORK_REQUEST_CREATED = "WORK_REQUEST_CREATED"
    PLAN_CREATED = "PLAN_CREATED"
    TASK_READY = "TASK_READY"


@dataclass(frozen=True, slots=True)
class WorkflowEvent:
    id: str
    run_id: str
    trace_id: str
    request_id: str
    sequence: int
    event_type: str
    stage: WorkflowStage
    description: str


@dataclass(frozen=True, slots=True)
class WorkflowRun:
    run_id: str
    trace_id: str
    request_id: str
    coordinator_id: str
    venture_id: str
    stage: WorkflowStage
    simulation_only: bool
    work_request: WorkRequest | None = None
    plan: ExecutionPlan | None = None
    task: Task | None = None
    events: tuple[WorkflowEvent, ...] = ()


class LocalCoordinator:
    """One deterministic coordinator object for one synthetic run."""

    def __init__(self, run_id: str, trace_id: str, request_id: str,
                 coordinator_id: str) -> None:
        for value, name in (
            (run_id, "run_id"),
            (trace_id, "trace_id"),
            (request_id, "request_id"),
            (coordinator_id, "coordinator_id"),
        ):
            require_synthetic_id(value, name)
        self.run_id = run_id
        self.trace_id = trace_id
        self.request_id = request_id
        self.coordinator_id = coordinator_id
        self._events: list[WorkflowEvent] = []
        self._executed = False

    def _record(self, event_type: str, stage: WorkflowStage,
                description: str) -> WorkflowEvent:
        sequence = len(self._events) + 1
        event = WorkflowEvent(
            id=f"SYN-EVT-{self.run_id.removeprefix('SYN-RUN-')}-{sequence:03d}",
            run_id=self.run_id,
            trace_id=self.trace_id,
            request_id=self.request_id,
            sequence=sequence,
            event_type=event_type,
            stage=stage,
            description=description,
        )
        self._events.append(event)
        return event

    def execute(
        self,
        venture: Venture,
        assessment: Assessment,
        fixture: DecisionFixture,
        objective: str,
        plan_steps: tuple[str, ...],
    ) -> WorkflowRun:
        if self._executed:
            raise ValueError(f"run already executed: {self.run_id}")
        require_non_empty(objective, "objective")
        if not plan_steps:
            raise ValueError("plan_steps must contain at least one step")
        if assessment.venture_id != venture.id:
            raise ValueError("assessment venture_id does not match venture")
        if fixture.venture_id != venture.id:
            raise ValueError("decision fixture venture_id does not match venture")

        stage = WorkflowStage.INTAKE_RECORDED
        self._record("INTAKE_RECORDED", stage, "Synthetic venture intake accepted.")
        stage = WorkflowStage.ASSESSMENT_DRAFTED
        self._record("ASSESSMENT_DRAFTED", stage, "Assessment retained as a draft.")

        work_request = None
        plan = None
        task = None

        if fixture.outcome == DecisionFixtureOutcome.PENDING:
            stage = WorkflowStage.WAITING_FOR_SIMULATED_DECISION
            self._record(
                "DECISION_PENDING",
                stage,
                "No simulated decision supplied; workflow remains on hold.",
            )
        elif fixture.outcome == DecisionFixtureOutcome.REJECTED_SIMULATED:
            stage = WorkflowStage.STOPPED_BY_SIMULATED_REJECTION
            self._record(
                "DECISION_REJECTED_SIMULATED",
                stage,
                "Simulated rejection stops this synthetic run.",
            )
        elif fixture.outcome == DecisionFixtureOutcome.APPROVED_SIMULATED:
            stage = WorkflowStage.DECISION_SIMULATED
            self._record(
                "DECISION_APPROVED_SIMULATED",
                stage,
                "Fixture is simulated only; it is not CEO approval or a real grant.",
            )
            work_request = WorkRequest(
                id=f"SYN-WRQ-{self.run_id.removeprefix('SYN-RUN-')}",
                venture_id=venture.id,
                objective=objective,
                source_assessment_id=assessment.id,
            )
            stage = WorkflowStage.WORK_REQUEST_CREATED
            self._record("WORK_REQUEST_CREATED", stage, "Synthetic work request created.")
            plan = ExecutionPlan(
                id=f"SYN-PLN-{self.run_id.removeprefix('SYN-RUN-')}",
                work_request_id=work_request.id,
                steps=tuple(plan_steps),
            )
            stage = WorkflowStage.PLAN_CREATED
            self._record("PLAN_CREATED", stage, "Deterministic plan created in memory.")
            task = Task(
                id=f"SYN-TSK-{self.run_id.removeprefix('SYN-RUN-')}-001",
                plan_id=plan.id,
                title=plan.steps[0],
                status=TaskStatus.READY,
            )
            stage = WorkflowStage.TASK_READY
            self._record("TASK_READY", stage, "First synthetic task is READY; not dispatched.")

        self._executed = True
        return WorkflowRun(
            run_id=self.run_id,
            trace_id=self.trace_id,
            request_id=self.request_id,
            coordinator_id=self.coordinator_id,
            venture_id=venture.id,
            stage=stage,
            simulation_only=True,
            work_request=work_request,
            plan=plan,
            task=task,
            events=tuple(self._events),
        )


class LocalWorkflowRuntime:
    """In-memory registry enforcing one coordinator per run_id per runtime."""

    def __init__(self) -> None:
        self._coordinators: dict[str, LocalCoordinator] = {}

    def start_controlled_run(
        self,
        *,
        policy_context: PolicyContext | None,
        policy_fixture: PolicyFixture | None,
        run_id: str,
        trace_id: str,
        request_id: str,
        coordinator_id: str,
        venture: Venture,
        assessment: Assessment,
        fixture: DecisionFixture,
        objective: str,
        plan_steps: tuple[str, ...],
    ) -> WorkflowRun:
        """Run only after a matching synthetic policy fixture returns ALLOW."""
        decision = FailClosedPolicyEngine().evaluate(policy_context, policy_fixture)
        if decision.status != DecisionStatus.ALLOW:
            raise PolicyDeniedError(
                f"{decision.status.value} {decision.rule_id}: {decision.reason}"
            )
        if policy_context is None or policy_context.venture_id != venture.id:
            raise PolicyDeniedError("DENY FC-013: policy context does not match run venture.")
        if policy_context.resource_id != venture.id:
            raise PolicyDeniedError("DENY FC-014: policy resource does not match run venture.")
        return self.start_run(
            run_id=run_id,
            trace_id=trace_id,
            request_id=request_id,
            coordinator_id=coordinator_id,
            venture=venture,
            assessment=assessment,
            fixture=fixture,
            objective=objective,
            plan_steps=plan_steps,
        )

    def start_run(
        self,
        *,
        run_id: str,
        trace_id: str,
        request_id: str,
        coordinator_id: str,
        venture: Venture,
        assessment: Assessment,
        fixture: DecisionFixture,
        objective: str,
        plan_steps: tuple[str, ...],
    ) -> WorkflowRun:
        require_synthetic_id(run_id, "run_id")
        if run_id in self._coordinators:
            raise ValueError(f"coordinator already assigned for run: {run_id}")
        coordinator = LocalCoordinator(
            run_id=run_id,
            trace_id=trace_id,
            request_id=request_id,
            coordinator_id=coordinator_id,
        )
        result = coordinator.execute(
            venture=venture,
            assessment=assessment,
            fixture=fixture,
            objective=objective,
            plan_steps=plan_steps,
        )
        self._coordinators[run_id] = coordinator
        return result
