"""I5 integrated QA suite for the AGN local synthetic prototype.

Run with: py -3.14 -m unittest discover -s tests -v
No network, credentials, real approvals, or external effects are used.
"""
from __future__ import annotations

import logging
import os
import sqlite3
import tempfile
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from agn.controls import (
    ActionClass,
    DecisionStatus,
    FailClosedPolicyEngine,
    PolicyContext,
    PolicyDeniedError,
    PolicyFixture,
    block_external_effect,
)
from agn.domain import Assessment, DecisionFixture, Venture
from agn.domain.types import DecisionFixtureOutcome, LifecycleStage
from agn.persistence import SQLiteTraceStore
from agn.workflow import LocalWorkflowRuntime, WorkflowStage


NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)


def make_inputs(suffix: str = "101"):
    venture = Venture(f"SYN-VEN-{suffix}", f"Synthetic Venture {suffix}", LifecycleStage.INTAKE)
    assessment = Assessment(f"SYN-AST-{suffix}", venture.id)
    decision = DecisionFixture(
        f"SYN-DEC-{suffix}", venture.id, DecisionFixtureOutcome.APPROVED_SIMULATED
    )
    policy = PolicyFixture(
        f"SYN-POL-{suffix}",
        venture.id,
        "SIMULATE_WORKFLOW",
        venture.id,
        "LOCAL_SANDBOX",
        NOW - timedelta(minutes=1),
        NOW + timedelta(minutes=10),
    )
    context = PolicyContext(
        f"SYN-ACTOR-{suffix}",
        venture.id,
        "SIMULATE_WORKFLOW",
        venture.id,
        "LOCAL_SANDBOX",
        ActionClass.C1,
        NOW,
    )
    return venture, assessment, decision, policy, context


def make_run(suffix: str = "101"):
    venture, assessment, decision, _, _ = make_inputs(suffix)
    return LocalWorkflowRuntime().start_run(
        run_id=f"SYN-RUN-{suffix}",
        trace_id=f"SYN-TRC-{suffix}",
        request_id=f"SYN-REQ-{suffix}",
        coordinator_id=f"SYN-COORD-{suffix}",
        venture=venture,
        assessment=assessment,
        fixture=decision,
        objective="Integrated synthetic QA run",
        plan_steps=("Prepare synthetic task", "Read back synthetic evidence"),
    )


class TestI5IntegratedQA(unittest.TestCase):
    def test_T01_valid_controlled_workflow_persists_and_reads_back(self):
        venture, assessment, decision, policy, context = make_inputs("101")
        run = LocalWorkflowRuntime().start_controlled_run(
            policy_context=context,
            policy_fixture=policy,
            run_id="SYN-RUN-101",
            trace_id="SYN-TRC-101",
            request_id="SYN-REQ-101",
            coordinator_id="SYN-COORD-101",
            venture=venture,
            assessment=assessment,
            fixture=decision,
            objective="Integrated controlled run",
            plan_steps=("Prepare", "Review"),
        )
        self.assertEqual(run.stage, WorkflowStage.TASK_READY)
        self.assertTrue(run.simulation_only)
        with SQLiteTraceStore(":memory:") as store:
            checksum = store.save_run(run)
            result = store.readback(run.run_id, expected_run=run)
        self.assertTrue(checksum)
        self.assertTrue(result.reconciliation.consistent)
        self.assertEqual(len(result.events), 6)

    def test_T02_missing_policy_context_fails_closed(self):
        venture, assessment, decision, policy, _ = make_inputs("102")
        decision_result = FailClosedPolicyEngine().evaluate(None, policy)
        self.assertEqual(decision_result.status, DecisionStatus.INDETERMINATE)
        with self.assertRaises(PolicyDeniedError):
            LocalWorkflowRuntime().start_controlled_run(
                policy_context=None, policy_fixture=policy,
                run_id="SYN-RUN-102", trace_id="SYN-TRC-102",
                request_id="SYN-REQ-102", coordinator_id="SYN-COORD-102",
                venture=venture, assessment=assessment, fixture=decision,
                objective="Must remain blocked", plan_steps=("No execution",),
            )

    def test_T03_expired_policy_fixture_is_denied(self):
        venture, assessment, decision, policy, context = make_inputs("103")
        expired = replace(context, evaluated_at=policy.expires_at)
        self.assertEqual(
            FailClosedPolicyEngine().evaluate(expired, policy).status,
            DecisionStatus.DENY,
        )
        with self.assertRaises(PolicyDeniedError):
            LocalWorkflowRuntime().start_controlled_run(
                policy_context=expired, policy_fixture=policy,
                run_id="SYN-RUN-103", trace_id="SYN-TRC-103",
                request_id="SYN-REQ-103", coordinator_id="SYN-COORD-103",
                venture=venture, assessment=assessment, fixture=decision,
                objective="Expired fixture", plan_steps=("Must not run",),
            )

    def test_T04_action_outside_allowlist_is_denied(self):
        _, _, _, policy, context = make_inputs("104")
        outside = replace(context, action="PUBLISH")
        self.assertEqual(
            FailClosedPolicyEngine().evaluate(outside, policy).status,
            DecisionStatus.DENY,
        )

    def test_T05_venture_scope_mismatch_is_denied(self):
        _, _, _, policy, context = make_inputs("105")
        mismatch = replace(
            context, venture_id="SYN-VEN-OTHER", resource_id="SYN-VEN-OTHER"
        )
        self.assertEqual(
            FailClosedPolicyEngine().evaluate(mismatch, policy).status,
            DecisionStatus.DENY,
        )

    def test_T06_duplicate_run_coordinator_assignment_is_rejected(self):
        venture, assessment, decision, _, _ = make_inputs("106")
        runtime = LocalWorkflowRuntime()
        kwargs = dict(
            run_id="SYN-RUN-106", trace_id="SYN-TRC-106",
            request_id="SYN-REQ-106", coordinator_id="SYN-COORD-106",
            venture=venture, assessment=assessment, fixture=decision,
            objective="Duplicate coordinator test", plan_steps=("Prepare",),
        )
        runtime.start_run(**kwargs)
        with self.assertRaisesRegex(ValueError, "coordinator already assigned"):
            runtime.start_run(**kwargs)

    def test_T07_duplicate_run_and_event_identity_are_rejected(self):
        first = make_run("107")
        second = make_run("108")
        with SQLiteTraceStore(":memory:") as store:
            store.save_run(first)
            with self.assertRaises(sqlite3.IntegrityError):
                store.save_run(first)
            duplicated_event = replace(second.events[0], id=first.events[0].id)
            altered_second = replace(
                second, events=(duplicated_event,) + second.events[1:]
            )
            with self.assertRaises(sqlite3.IntegrityError):
                store.save_run(altered_second)
            self.assertTrue(store.readback(first.run_id, first).reconciliation.consistent)
            self.assertFalse(store.readback(second.run_id).exists)

    def test_T08_failed_persistence_rolls_back_and_invalid_run_is_rejected(self):
        run = make_run("109")
        invalid_run = replace(run, simulation_only=False)
        with SQLiteTraceStore(":memory:") as store:
            with self.assertRaisesRegex(ValueError, "simulation_only"):
                store.save_run(invalid_run)
            store._connection.execute(
                """CREATE TRIGGER reject_i5_event BEFORE INSERT ON agn_events
                   BEGIN SELECT RAISE(ABORT, 'injected I5 persistence failure'); END"""
            )
            with self.assertRaisesRegex(sqlite3.IntegrityError, "injected I5"):
                store.save_run(run)
            count = store._connection.execute(
                "SELECT COUNT(*) FROM agn_runs WHERE run_id = ?", (run.run_id,)
            ).fetchone()[0]
            self.assertEqual(count, 0)

    def test_T09_readback_detects_event_divergence_and_closed_store_failure(self):
        run = make_run("110")
        store = SQLiteTraceStore(":memory:")
        store.save_run(run)
        store._connection.execute(
            "UPDATE agn_events SET event_json = ? WHERE run_id = ? AND sequence = 1",
            ('{"tampered":true}', run.run_id),
        )
        result = store.readback(run.run_id, expected_run=run)
        self.assertFalse(result.reconciliation.consistent)
        self.assertFalse(result.reconciliation.event_count_valid)
        store.close()
        with self.assertRaises(sqlite3.ProgrammingError):
            store.readback(run.run_id)

    def test_T10_persisted_run_survives_store_restart(self):
        run = make_run("111")
        handle, database = tempfile.mkstemp(prefix="agn-i5-", suffix=".sqlite3")
        os.close(handle)
        try:
            with SQLiteTraceStore(database) as store:
                store.save_run(run)
            with SQLiteTraceStore(database) as reopened:
                result = reopened.readback(run.run_id, expected_run=run)
            self.assertTrue(result.reconciliation.consistent)
            self.assertEqual(result.payload["run_id"], run.run_id)
        finally:
            if os.path.exists(database):
                os.remove(database)

    def test_T11_external_effect_is_denied(self):
        venture, assessment, decision, policy, context = make_inputs("112")
        external = replace(context, external_effect=True)
        self.assertEqual(
            FailClosedPolicyEngine().evaluate(external, policy).status,
            DecisionStatus.DENY,
        )
        self.assertEqual(block_external_effect("network_call").status, DecisionStatus.DENY)
        with self.assertRaises(PolicyDeniedError):
            LocalWorkflowRuntime().start_controlled_run(
                policy_context=external, policy_fixture=policy,
                run_id="SYN-RUN-112", trace_id="SYN-TRC-112",
                request_id="SYN-REQ-112", coordinator_id="SYN-COORD-112",
                venture=venture, assessment=assessment, fixture=decision,
                objective="External action must be blocked", plan_steps=("Blocked",),
            )

    def test_T12_workflow_emits_no_logs_or_secret_material(self):
        logger = logging.getLogger()
        captured = []

        class Capture(logging.Handler):
            def emit(self, record):
                captured.append(record.getMessage())

        handler = Capture()
        logger.addHandler(handler)
        try:
            run = make_run("113")
        finally:
            logger.removeHandler(handler)
        self.assertEqual(captured, [])
        serialized = repr(run)
        self.assertNotIn("API_KEY", serialized)
        self.assertNotIn("PASSWORD", serialized)

    def test_T13_incompatible_schema_version_is_rejected(self):
        store = SQLiteTraceStore(":memory:")
        store._connection.execute(
            "UPDATE agn_metadata SET value = '999' WHERE key = 'schema_version'"
        )
        store.close()
        with self.assertRaisesRegex(ValueError, "unsupported AGN database schema"):
            SQLiteTraceStore(":memory:") if False else self._open_incompatible_schema()

    @staticmethod
    def _open_incompatible_schema():
        # Reproduce a database carrying an unsupported schema without retaining
        # a test artifact: use a temporary file and remove it after the failed open.
        handle, database = tempfile.mkstemp(prefix="agn-i5-schema-", suffix=".sqlite3")
        os.close(handle)
        try:
            with SQLiteTraceStore(database) as store:
                store._connection.execute(
                    "UPDATE agn_metadata SET value = '999' WHERE key = 'schema_version'"
                )
            return SQLiteTraceStore(database)
        finally:
            if os.path.exists(database):
                os.remove(database)

    def test_T14_two_ventures_remain_isolated(self):
        first, second = make_run("114"), make_run("115")
        with SQLiteTraceStore(":memory:") as store:
            store.save_run(first)
            store.save_run(second)
            first_read = store.readback(first.run_id, expected_run=first)
            second_read = store.readback(second.run_id, expected_run=second)
        self.assertTrue(first_read.reconciliation.consistent)
        self.assertTrue(second_read.reconciliation.consistent)
        self.assertNotEqual(first_read.payload["venture_id"], second_read.payload["venture_id"])
        self.assertNotEqual(first_read.payload["run_id"], second_read.payload["run_id"])

    @unittest.skip("T15 requires a formal export/report contract, not implemented in I1-I4.")
    def test_T15_export_and_report_reconstruction(self):
        self.fail("Do not claim export/report reconstruction until a contract is approved and implemented.")


if __name__ == "__main__":
    unittest.main()
