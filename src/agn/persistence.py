"""Local SQLite persistence and readback for synthetic AGN workflow runs.

Single-process, local-only storage. This module performs no network access,
agent dispatch, policy grants, or external effects.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .domain.validation import require_synthetic_id
from .workflow import WorkflowRun

SCHEMA_VERSION = "1"


@dataclass(frozen=True, slots=True)
class ReconciliationResult:
    run_id: str
    exists: bool
    checksum_valid: bool
    event_count_valid: bool
    expected_payload_match: bool | None
    issues: tuple[str, ...]

    @property
    def consistent(self) -> bool:
        return (
            self.exists
            and self.checksum_valid
            and self.event_count_valid
            and self.expected_payload_match is not False
            and not self.issues
        )


@dataclass(frozen=True, slots=True)
class ReadbackResult:
    run_id: str
    payload: dict[str, Any]
    events: tuple[dict[str, Any], ...]
    checksum: str
    reconciliation: ReconciliationResult

    @property
    def exists(self) -> bool:
        """Whether the run was found in the store (delegates to reconciliation)."""
        return self.reconciliation.exists


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class SQLiteTraceStore:
    """SQLite store for immutable synthetic run snapshots and ordered events.

    Keep one instance per local process. Use close() when finished. A file path
    persists across process restarts; ':memory:' is intended only for tests.
    """

    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)
        if self.database_path != ":memory:":
            path = Path(self.database_path).expanduser()
            if not path.parent.exists():
                raise ValueError(f"database parent directory does not exist: {path.parent}")
            self.database_path = str(path)
        self._connection = sqlite3.connect(self.database_path)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    def _initialize(self) -> None:
        with self._connection:
            self._connection.execute(
                """CREATE TABLE IF NOT EXISTS agn_metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )"""
            )
            self._connection.execute(
                """CREATE TABLE IF NOT EXISTS agn_runs (
                    run_id TEXT PRIMARY KEY,
                    trace_id TEXT NOT NULL,
                    request_id TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    payload_sha256 TEXT NOT NULL,
                    event_count INTEGER NOT NULL CHECK(event_count >= 0),
                    schema_version TEXT NOT NULL
                )"""
            )
            self._connection.execute(
                """CREATE TABLE IF NOT EXISTS agn_events (
                    run_id TEXT NOT NULL,
                    sequence INTEGER NOT NULL CHECK(sequence > 0),
                    event_id TEXT NOT NULL UNIQUE,
                    event_json TEXT NOT NULL,
                    PRIMARY KEY(run_id, sequence),
                    FOREIGN KEY(run_id) REFERENCES agn_runs(run_id)
                        ON DELETE RESTRICT
                )"""
            )
            row = self._connection.execute(
                "SELECT value FROM agn_metadata WHERE key = 'schema_version'"
            ).fetchone()
            if row is None:
                self._connection.execute(
                    "INSERT INTO agn_metadata(key, value) VALUES('schema_version', ?)",
                    (SCHEMA_VERSION,),
                )
            elif row["value"] != SCHEMA_VERSION:
                raise ValueError(
                    f"unsupported AGN database schema: {row['value']} "
                    f"(expected {SCHEMA_VERSION})"
                )

    def save_run(self, run: WorkflowRun) -> str:
        """Insert a run exactly once; duplicate run IDs fail closed."""
        if not run.simulation_only:
            raise ValueError("only simulation_only runs can be persisted")
        for value, name in (
            (run.run_id, "run_id"),
            (run.trace_id, "trace_id"),
            (run.request_id, "request_id"),
            (run.coordinator_id, "coordinator_id"),
            (run.venture_id, "venture_id"),
        ):
            require_synthetic_id(value, name)

        payload = asdict(run)
        payload_json = _canonical_json(payload)
        checksum = _sha256(payload_json)
        events = tuple(payload.get("events", ()))
        if len(events) != len(run.events):
            raise ValueError("event serialization count mismatch")
        for expected_sequence, event in enumerate(events, start=1):
            if event["sequence"] != expected_sequence:
                raise ValueError("event sequence must be contiguous from 1")
            if event["run_id"] != run.run_id or event["trace_id"] != run.trace_id:
                raise ValueError("event correlation does not match run")
            require_synthetic_id(event["id"], "event_id")

        with self._connection:
            self._connection.execute(
                """INSERT INTO agn_runs
                   (run_id, trace_id, request_id, payload_json, payload_sha256,
                    event_count, schema_version)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    run.run_id, run.trace_id, run.request_id, payload_json,
                    checksum, len(events), SCHEMA_VERSION,
                ),
            )
            self._connection.executemany(
                """INSERT INTO agn_events(run_id, sequence, event_id, event_json)
                   VALUES (?, ?, ?, ?)""",
                [
                    (run.run_id, event["sequence"], event["id"], _canonical_json(event))
                    for event in events
                ],
            )
        return checksum

    def readback(self, run_id: str, expected_run: WorkflowRun | None = None) -> ReadbackResult:
        """Read stored run/events and reconcile integrity and optional source equality."""
        require_synthetic_id(run_id, "run_id")
        row = self._connection.execute(
            "SELECT * FROM agn_runs WHERE run_id = ?", (run_id,)
        ).fetchone()
        if row is None:
            result = ReconciliationResult(
                run_id, False, False, False, None, ("run_not_found",)
            )
            return ReadbackResult(run_id, {}, (), "", result)

        payload_json = row["payload_json"]
        payload = json.loads(payload_json)
        checksum = _sha256(payload_json)
        checksum_valid = checksum == row["payload_sha256"]
        event_rows = self._connection.execute(
            """SELECT sequence, event_id, event_json FROM agn_events
               WHERE run_id = ? ORDER BY sequence ASC""",
            (run_id,),
        ).fetchall()
        events = tuple(json.loads(item["event_json"]) for item in event_rows)
        sequences = tuple(item["sequence"] for item in event_rows)
        payload_events = tuple(payload.get("events", []))
        event_count_valid = (
            row["schema_version"] == SCHEMA_VERSION
            and len(events) == row["event_count"]
            and sequences == tuple(range(1, len(events) + 1))
            and len(events) == len(payload_events)
            and events == payload_events
            and all(
                item["event_id"] == event["id"]
                and item["sequence"] == event["sequence"]
                for item, event in zip(event_rows, events)
            )
        )
        expected_match: bool | None = None
        if expected_run is not None:
            expected_match = _canonical_json(asdict(expected_run)) == payload_json

        issues: list[str] = []
        if not checksum_valid:
            issues.append("payload_checksum_mismatch")
        if not event_count_valid:
            issues.append("event_sequence_or_count_mismatch")
        if expected_match is False:
            issues.append("stored_payload_differs_from_expected_run")
        result = ReconciliationResult(
            run_id, True, checksum_valid, event_count_valid, expected_match, tuple(issues)
        )
        return ReadbackResult(run_id, payload, events, checksum, result)

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> "SQLiteTraceStore":
        return self

    def __exit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        self.close()
