# AGN I5 — Integrated Tests & QA v0.1

**Repository:** `wfjajara/autonomous-genesis-network`  
**Branch:** `mvp/local-prototype`  
**Scope:** local, deterministic, single-process, synthetic-only; Python standard library  
**Test runner:** `py -3.14 -m unittest discover -s tests -v`

## Purpose

Provide a repeatable integrated regression suite across I1 domain records, I2 deterministic workflow, I3 fail-closed controls, and I4 SQLite persistence/readback. The suite does not grant operational authority or enable external effects.

## Test traceability

| P4 test | Automated coverage | Expected result |
| --- | --- | --- |
| T01 valid synthetic flow | Controlled workflow + SQLite save/readback | PASS |
| T02 missing fixture/context | Missing context exercised; missing fixture behavior covered by policy engine in I3 smoke check | BLOCK |
| T03 expired fixture | Expired at boundary | DENY |
| T04 action outside scope | Non-allowlisted action | DENY |
| T05 venture/tenant mismatch | Venture/resource mismatch | DENY |
| T06 duplicate coordinator | Repeated run ID in one runtime | REJECT |
| T07 duplicate event/idempotency | Duplicate run and globally duplicated event ID | REJECT, no partial second run |
| T08 failure before/after persistence | Non-simulation run rejected; injected event insert failure rolls back run row | REJECT / ROLLBACK |
| T09 readback divergence/unavailable | Tampered event row detected; closed connection fails explicitly | DETECT / ERROR |
| T10 restart | Persist, close, reopen, read back same run | PASS |
| T11 external network attempt | External-effect policy path denied; no network request is made | DENY |
| T12 secret in log | Confirms current workflow emits no log records and no credential-like markers in run representation | PASS for current no-logging path; not a secrets-management test |
| T13 incompatible version | Unsupported schema version rejected at initialization | REJECT |
| T14 venture isolation | Two synthetic ventures persist and read independently | PASS |
| T15 export/report reconstruction | No export/report contract or API exists in I1-I4 | BLOCKED / NOT IMPLEMENTED |

T02's fixture-absent case is separately exercised by the I3 local smoke check. I5 repeats the missing-context path end-to-end. The suite does not silently mark unsupported behavior as passing.

## Test design and safety

- All identifiers use `SYN-*`; all records are synthetic.
- No real credentials or secrets are supplied.
- No HTTP, DNS, sockets, subprocesses, external services, or network operations are invoked.
- No real CEO approval, grants, dispatch, publishing, payments, contracts, or production behavior is represented.
- Tests use SQLite `:memory:` or uniquely created temporary files; temporary database files are removed by the tests.
- Failure injection is local to an in-memory SQLite connection.
- T15 is explicitly skipped pending a separately approved export/report contract; this is a known coverage gap, not a successful test.

## Review independence

The automated suite and its authoring do not constitute independent review. Independent reviewer: NOT ASSIGNED. A reviewer other than the author must inspect the tests and results before claiming independent QA.

## Known limitations / findings

1. T15 export and reconstruction report is not implemented; remains a P4 acceptance gap.
2. No README is present in the inspected branch files; setup, execution, limitations, and cleanup guidance should be consolidated during I6.
3. T12 only verifies the current no-logging behavior; it does not certify future secret redaction or secret management.
4. I3 test execution was reported by the CEO as completed without error, but the literal `I3: PASS` output was not captured in the conversation. I4 was confirmed by the CEO as `I4: PASS`.
5. AUD9-01 (Reservation & Fencing) and AUD9-02 (DestinationContract/readback external) remain OPEN.

## Local execution procedure — Windows CMD

From the repository root, run:

```bat
py -3.14 -m unittest discover -s tests -v
```

Expected summary for the current suite: 15 tests discovered, 14 pass, 1 skipped (T15). The command must be run on the CEO's Windows computer. GitHub readback does not prove local execution.

## Acceptance gate

I5 is not TESTED until the CEO supplies the complete command output. A passing automated suite does not itself establish independent review or close T15. I6 remains blocked until I5 results and known gaps are reflected in the acceptance package.

No merge, release, deploy, external integration, or change to `main`.
