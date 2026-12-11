# AGN Domain Model — v0.1

**Implementation slice:** I1 — skeleton and domain model  
**Repository:** `wfjajara/autonomous-genesis-network`  
**Branch:** `mvp/local-prototype`  
**Runtime target:** local, single-process, deterministic prototype

## Purpose

Establish a small, dependency-free Python package and explicit domain records for the first vertical prototype. This slice defines vocabulary and validation boundaries; it does not implement workflow orchestration, persistence, policy enforcement, agent execution, or external integrations.

## Domain records

| Record | Purpose |
| --- | --- |
| `Venture` | Synthetic venture identity, current lifecycle stage, descriptive autonomy level |
| `Assessment` | Draft/completed assessment associated with a synthetic venture |
| `DecisionFixture` | Explicitly simulated decision outcome; never a real approval |
| `WorkRequest` | Synthetic request describing an intended internal work item |
| `ExecutionPlan` | Ordered, non-empty list of planned steps |
| `Task` | Synthetic task associated with a plan |
| `EvidenceRecord` | Synthetic evidence/event description associated with a subject |

## Guardrails represented in code

- Every entity identifier and relationship identifier must use the `SYN-*` namespace.
- Records are immutable dataclasses.
- Autonomy labels A0–A5 are descriptive only; they grant no permission.
- Decision fixtures are always marked `simulation_only=True`; their outcomes cannot represent actual CEO approval.
- No network, credentials, external dispatch, payments, contracts, publication, or production behavior is implemented.
- No real venture or HUMANOVA data is included.

## Deliberate omissions

- No database or SQLite persistence in I1.
- No state machine or transition engine.
- No policy decision point / policy enforcement point.
- No agent runtime, scheduler, workers, retries, failover, or distributed fencing.
- No CLI, API, UI, or external integrations.
- No real approval workflow.

## Local validation

The package uses only the Python standard library. From the repository root on Windows:

```bat
py -3.14 -c "import sys; sys.path.insert(0, 'src'); from agn.domain import Venture, DecisionFixture; from agn.domain.types import LifecycleStage, DecisionFixtureOutcome; v = Venture('SYN-VEN-001', 'Synthetic Venture', LifecycleStage.INTAKE); d = DecisionFixture('SYN-DEC-001', v.id, DecisionFixtureOutcome.APPROVED_SIMULATED); assert d.simulation_only; print('I1 import and model smoke check: PASS')"
```

This command is a proposed local smoke check; it has not been executed on the CEO's computer by this change.
