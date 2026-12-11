# AGN Fail-Closed Controls — I3 v0.1

**Implementation slice:** I3 — Fail-Closed Controls  
**Repository:** `wfjajara/autonomous-genesis-network`  
**Branch:** `mvp/local-prototype`  
**Runtime:** Python standard library; deterministic; local; synthetic-only

## Scope implemented

- `src/agn/controls.py` defines `PolicyContext`, `PolicyFixture`, `PolicyDecision`, `FailClosedPolicyEngine`, and an external-effect denial function.
- The policy fixture is synthetic, time-bounded, and immutable. It is not a CEO approval, grant, identity, or production policy.
- The only ALLOW path is `SIMULATE_WORKFLOW`, class C1, in `LOCAL_SANDBOX`, for a matching synthetic venture/resource/action/environment and a currently valid fixture.
- Missing context or fixture returns INDETERMINATE (non-executable).
- Expiration, scope mismatch, unsupported action/class/environment, and external-effect requests return DENY.
- `LocalWorkflowRuntime.start_controlled_run` evaluates the policy fixture before entering the existing in-memory workflow.
- The existing `start_run` remains a low-level, in-memory synthetic test primitive. It has no filesystem, network, agent, or external-effect capability. Controlled workflow entry must use `start_controlled_run`.

## Explicitly blocked

- C2–C5 actions.
- Any external effect, including publishing, sending, purchasing, payment, contracting, production, or external dispatch.
- Real grants, credentials, policy services, Hub Runtime/PDP/PEP integration, network calls, or production authorization.
- Automatic inference of CEO approval from a simulated fixture.
- Expired, missing, mismatched, or out-of-scope policy fixtures.

## Local smoke check (Windows CMD)

Run from the repository root after pulling the branch:

```bat
py -3.14 -c "import sys; sys.path.insert(0, 'src'); from datetime import datetime, timezone, timedelta; from agn.controls import ActionClass, DecisionStatus, FailClosedPolicyEngine, PolicyContext, PolicyFixture, block_external_effect; from agn.domain import Venture, Assessment, DecisionFixture; from agn.domain.types import LifecycleStage, DecisionFixtureOutcome; from agn.workflow import LocalWorkflowRuntime, WorkflowStage; now=datetime(2026,12,10,12,0,tzinfo=timezone.utc); v=Venture('SYN-VEN-003','Synthetic Controlled Venture',LifecycleStage.INTAKE); a=Assessment('SYN-AST-003',v.id); df=DecisionFixture('SYN-DEC-003',v.id,DecisionFixtureOutcome.APPROVED_SIMULATED); pf=PolicyFixture('SYN-POL-003',v.id,'SIMULATE_WORKFLOW',v.id,'LOCAL_SANDBOX',now-timedelta(minutes=1),now+timedelta(minutes=10)); ctx=PolicyContext('SYN-ACTOR-001',v.id,'SIMULATE_WORKFLOW',v.id,'LOCAL_SANDBOX',ActionClass.C1,now); engine=FailClosedPolicyEngine(); assert engine.evaluate(ctx,pf).status == DecisionStatus.ALLOW; assert engine.evaluate(None,pf).status == DecisionStatus.INDETERMINATE; assert engine.evaluate(ctx,None).status == DecisionStatus.INDETERMINATE; expired=PolicyContext('SYN-ACTOR-001',v.id,'SIMULATE_WORKFLOW',v.id,'LOCAL_SANDBOX',ActionClass.C1,now+timedelta(hours=1)); assert engine.evaluate(expired,pf).status == DecisionStatus.DENY; outside=PolicyContext('SYN-ACTOR-001',v.id,'PUBLISH','SYN-PUB-001','LOCAL_SANDBOX',ActionClass.C4,now,True); assert engine.evaluate(outside,pf).status == DecisionStatus.DENY; mismatch=PolicyContext('SYN-ACTOR-001','SYN-VEN-OTHER','SIMULATE_WORKFLOW','SYN-VEN-OTHER','LOCAL_SANDBOX',ActionClass.C1,now); assert engine.evaluate(mismatch,pf).status == DecisionStatus.DENY; assert block_external_effect('publish').status == DecisionStatus.DENY; run=LocalWorkflowRuntime().start_controlled_run(policy_context=ctx,policy_fixture=pf,run_id='SYN-RUN-003',trace_id='SYN-TRC-003',request_id='SYN-REQ-003',coordinator_id='SYN-COORD-003',venture=v,assessment=a,fixture=df,objective='Controlled synthetic run',plan_steps=('Review synthetic output',)); assert run.stage == WorkflowStage.TASK_READY and run.simulation_only; print('I3: PASS')"
```

Expected output: `I3: PASS`.

The command uses a fixed UTC timestamp to keep the checks deterministic. It performs no external action.

## Acceptance mapping

- Missing context/fixture: INDETERMINATE, which does not execute.
- Expired fixture: DENY.
- Venture/resource/action/environment mismatch: DENY.
- C2–C5 or external-effect request: DENY.
- Valid local synthetic C1 request: ALLOW only for the in-memory simulated workflow.
- Controlled workflow entrypoint: rejects non-ALLOW decisions before starting the run.

## Limitations

- This is a local policy simulation, not an institutional PDP/PEP or Hub Runtime.
- Fixture authenticity, identity authentication, grant issuance/revocation, distributed reservation/fencing, tamper-resistant audit, and independent security certification are not implemented.
- The policy fixture is supplied by the caller; the prototype does not prove who issued it.
- `start_run` remains a low-level synthetic primitive for backward compatibility; it cannot perform external effects. The controlled path is `start_controlled_run`.
- AUD9-01 and AUD9-02 remain OPEN.
- I3 source and documentation commits do not establish local test success.

## Slice status

- Source: implemented on `mvp/local-prototype`.
- GitHub readback: pending final verification.
- Local smoke check: pending CEO execution.
- I4–I6: not started.
