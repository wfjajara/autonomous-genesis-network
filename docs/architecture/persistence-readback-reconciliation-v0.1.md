# AGN Persistence, Readback & Reconciliation — I4 v0.1

**Implementation slice:** I4 — Persistence, Readback & Reconciliation  
**Repository:** `wfjajara/autonomous-genesis-network`  
**Branch:** `mvp/local-prototype`  
**Runtime:** Python standard library + SQLite; local; single-process; synthetic-only

## Scope

- Persist a completed `WorkflowRun` snapshot and its ordered `WorkflowEvent` records in SQLite.
- Store canonical JSON and SHA-256 checksum for the run snapshot.
- Enforce synthetic identifiers, simulation-only records, unique run/event identities, and contiguous event sequence.
- Commit the run snapshot and all events in one SQLite transaction.
- Read back a run and its events; reconcile checksum, event count/order, event identity, and optional equality against the expected in-memory run.
- Reject duplicate run IDs rather than silently overwrite existing evidence.
- Use SQLite from Python's standard library; no package installation or service required.

## Data and safety boundaries

- Only `simulation_only=True` runs are accepted.
- All run, trace, request, coordinator, venture, and event IDs must use the `SYN-*` namespace.
- The database path is supplied explicitly by the local caller. The module does not create parent directories.
- No network, credentials, external integrations, dispatch, real approvals, grants, payments, publishing, production, multiworker, or distributed locking.
- A checksum detects accidental payload changes; it is not a tamper-proof signature or independent audit certification.
- SQLite transaction atomicity applies to this local database only. No cross-system synchronization is implied.

## API

- `SQLiteTraceStore(path)`: opens or creates the local database and initializes the schema.
- `save_run(run)`: inserts one immutable run snapshot and its events; duplicate IDs fail.
- `readback(run_id, expected_run=None)`: returns stored payload/events and reconciliation results.
- `close()`: closes the local SQLite connection. The store also supports a context manager.

## Reconciliation criteria

A readback is consistent only when:
1. The run exists.
2. The canonical payload checksum matches the stored checksum.
3. Stored event count matches the run snapshot and the event table.
4. Event sequence is contiguous from 1; event rows match the event list inside the checksummed run snapshot, including sequence and IDs.
5. The stored schema version matches the supported schema.
6. If an expected in-memory run is supplied, its canonical payload exactly matches the stored payload.

A missing run, checksum mismatch, event mismatch, or payload mismatch is reported as an issue; no automatic repair or overwrite is attempted.

## Local smoke check — Windows CMD

Run from the repository root after pulling the branch. This command uses only a temporary synthetic SQLite file and removes that same file at the end.

```bat
py -3.14 -c "import sys,tempfile,os; sys.path.insert(0,'src'); from agn.domain import Venture,Assessment,DecisionFixture; from agn.domain.types import LifecycleStage,DecisionFixtureOutcome; from agn.workflow import LocalWorkflowRuntime; from agn.persistence import SQLiteTraceStore; v=Venture('SYN-VEN-004','Synthetic Persistence Venture',LifecycleStage.INTAKE); a=Assessment('SYN-AST-004',v.id); f=DecisionFixture('SYN-DEC-004',v.id,DecisionFixtureOutcome.APPROVED_SIMULATED); run=LocalWorkflowRuntime().start_run(run_id='SYN-RUN-004',trace_id='SYN-TRC-004',request_id='SYN-REQ-004',coordinator_id='SYN-COORD-004',venture=v,assessment=a,fixture=f,objective='Validate local persistence',plan_steps=('Persist synthetic result','Read back and reconcile')); tmp=tempfile.NamedTemporaryFile(prefix='agn-i4-',suffix='.sqlite3',delete=False); db=tmp.name; tmp.close(); store=SQLiteTraceStore(db); checksum=store.save_run(run); read=store.readback(run.run_id,expected_run=run); assert read.checksum == checksum; assert read.reconciliation.consistent; assert len(read.events) == len(run.events); duplicate_blocked=False; exec('try:\n store.save_run(run)\nexcept Exception:\n duplicate_blocked=True'); assert duplicate_blocked; store.close(); os.remove(db); print('I4: PASS')"
```

Expected output: `I4: PASS`.

## Status and dependencies

- I4 source: IMPLEMENTED on `mvp/local-prototype`; GitHub readback verification pending.
- I4 documentation: IMPLEMENTED on `mvp/local-prototype`; GitHub readback verification pending.
- Local smoke check: pending CEO execution.
- I5 test/QA and I6 acceptance package remain blocked until I4 validation.
- AUD9-01 and AUD9-02 remain OPEN.
- No merge, release, deployment, production change, external integration, or change to `main`.
