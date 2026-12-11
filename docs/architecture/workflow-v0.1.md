# AGN Deterministic Workflow — v0.1

**Implementation slice:** I2 — Deterministic Workflow  
**Repository:** `wfjajara/autonomous-genesis-network`  
**Branch:** `mvp/local-prototype`  
**Runtime:** Python standard library; in-memory; local; single-process

## Demonstrated behavior

- Accepts synthetic Venture, Assessment, and DecisionFixture domain records.
- Produces a stable run, trace, request, coordinator, work-request, plan, task, and event identity using the supplied synthetic run key.
- Records a deterministic sequence of in-memory workflow events.
- Enforces one coordinator assignment per run ID within one runtime instance.
- A PENDING fixture holds the run; a REJECTED_SIMULATED fixture stops it; an APPROVED_SIMULATED fixture allows creation of an in-memory work request, plan, and READY task.
- Every returned run is marked `simulation_only=True`.

## Safety and scope boundaries

- A simulated approval is test data, not CEO approval, a grant, or production authorization.
- READY means planned and available in the synthetic workflow only; the task is not dispatched or executed.
- No persistence, database, filesystem writes at runtime, network, credentials, external tools, production policy enforcement, retry, concurrency, multiworker, failover, or distributed fencing.
- The coordinator registry is process-local and does not prove global uniqueness or reservation/fencing.
- The event list is in-memory trace data, not an immutable audit ledger.
- I3 adds a separate fail-closed policy simulation in `src/agn/controls.py` and a guarded entrypoint `LocalWorkflowRuntime.start_controlled_run`; see `docs/architecture/fail-closed-controls-v0.1.md`.
- The legacy `start_run` method remains a low-level, in-memory synthetic test primitive for I2 compatibility. It cannot perform external effects; controlled workflow entry must use `start_controlled_run`.
- I4 persistence/readback/reconciliation is not implemented.

## Local smoke check (Windows CMD)

Run from the repository root:

```bat
py -3.14 -c "import sys; sys.path.insert(0, 'src'); from agn.domain import Venture, Assessment, DecisionFixture; from agn.domain.types import LifecycleStage, DecisionFixtureOutcome; from agn.workflow import LocalWorkflowRuntime, WorkflowStage; v=Venture('SYN-VEN-002','Synthetic Venture',LifecycleStage.INTAKE); a=Assessment('SYN-AST-002',v.id); f=DecisionFixture('SYN-DEC-002',v.id,DecisionFixtureOutcome.APPROVED_SIMULATED); r=LocalWorkflowRuntime().start_run(run_id='SYN-RUN-002',trace_id='SYN-TRC-002',request_id='SYN-REQ-002',coordinator_id='SYN-COORD-002',venture=v,assessment=a,fixture=f,objective='Demonstrate local workflow',plan_steps=('Prepare synthetic task','Review synthetic result')); assert r.stage == WorkflowStage.TASK_READY; assert r.simulation_only and r.task is not None and r.task.status.value == 'READY'; assert len(r.events) == 6; print('I2: PASS')"
```

The command is a local validation instruction. It must be run on the CEO's Windows machine; repository writes and GitHub readback do not prove local execution.

## Slice status

- I2 source and documentation: implemented on the authorized prototype branch.
- GitHub readback: confirmed after commit; final content readback follows the hardening update.
- Local smoke check: pending CEO execution.
- I3–I6: not started.


## I3 relationship

I3 is implemented as a separate control boundary. It does not change the deterministic behavior of the I2 smoke check above. For policy-gated workflow execution, use `LocalWorkflowRuntime.start_controlled_run` with an explicit `PolicyContext` and time-bounded synthetic `PolicyFixture`. Missing or invalid control inputs do not execute the controlled workflow.
