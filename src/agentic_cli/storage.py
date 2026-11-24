"""SQLite persistence layer for MaestrIQ workflow history and audit logs."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from agentic_cli.models import (
    ActionType,
    RiskLevel,
    StepExecutionRecord,
    StepStatus,
    WorkflowRunRecord,
)

DEFAULT_DB_PATH = Path.home() / ".agentic_platform" / "history.db"


class WorkflowStorage:
    """Manages SQLite persistence for workflow runs and step executions."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        """Initialize storage and create tables if they do not exist."""
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        """Create a SQLite connection with row factory enabled."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Ensure required SQLite tables exist."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS workflow_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    goal TEXT NOT NULL,
                    target_directory TEXT NOT NULL,
                    status TEXT NOT NULL,
                    used_fallback INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    completed_at TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS step_executions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER NOT NULL,
                    step_number INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    action_type TEXT NOT NULL,
                    risk_level TEXT NOT NULL,
                    status TEXT NOT NULL,
                    verified INTEGER NOT NULL DEFAULT 0,
                    verification_summary TEXT NOT NULL DEFAULT '',
                    error_message TEXT,
                    executed_at TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES workflow_runs(id)
                )
                """
            )
            conn.commit()

    def create_run(
        self,
        goal: str,
        target_directory: str,
        used_fallback: bool = False,
    ) -> int:
        """Insert a new workflow run record and return its row ID."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO workflow_runs (
                    goal, target_directory, status, used_fallback, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    goal,
                    target_directory,
                    StepStatus.RUNNING.value,
                    int(used_fallback),
                    now,
                ),
            )
            conn.commit()
            return int(cursor.lastrowid or 0)

    def update_run_status(self, run_id: int, status: StepStatus) -> None:
        """Update the status and completion timestamp of a workflow run."""
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE workflow_runs
                SET status = ?, completed_at = ?
                WHERE id = ?
                """,
                (status.value, now, run_id),
            )
            conn.commit()

    def record_step(self, record: StepExecutionRecord) -> int:
        """Insert a step execution record and return its row ID."""
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO step_executions (
                    run_id,
                    step_number,
                    title,
                    action_type,
                    risk_level,
                    status,
                    verified,
                    verification_summary,
                    error_message,
                    executed_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.run_id,
                    record.step_number,
                    record.title,
                    record.action_type.value,
                    record.risk_level.value,
                    record.status.value,
                    int(record.verified),
                    record.verification_summary,
                    record.error_message,
                    record.executed_at,
                ),
            )
            conn.commit()
            return int(cursor.lastrowid or 0)

    def get_run(self, run_id: int) -> WorkflowRunRecord | None:
        """Fetch a single workflow run by ID."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM workflow_runs WHERE id = ?", (run_id,)
            ).fetchone()
        if row is None:
            return None
        return WorkflowRunRecord(
            id=row["id"],
            goal=row["goal"],
            target_directory=row["target_directory"],
            status=StepStatus(row["status"]),
            used_fallback=bool(row["used_fallback"]),
            created_at=row["created_at"],
            completed_at=row["completed_at"],
        )

    def list_runs(self, limit: int = 20) -> list[WorkflowRunRecord]:
        """Return the most recent workflow runs ordered newest first."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM workflow_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            WorkflowRunRecord(
                id=row["id"],
                goal=row["goal"],
                target_directory=row["target_directory"],
                status=StepStatus(row["status"]),
                used_fallback=bool(row["used_fallback"]),
                created_at=row["created_at"],
                completed_at=row["completed_at"],
            )
            for row in rows
        ]

    def get_steps_for_run(self, run_id: int) -> list[StepExecutionRecord]:
        """Return all step execution records for a given workflow run."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM step_executions
                WHERE run_id = ?
                ORDER BY step_number ASC, id ASC
                """,
                (run_id,),
            ).fetchall()
        return [
            StepExecutionRecord(
                id=row["id"],
                run_id=row["run_id"],
                step_number=row["step_number"],
                title=row["title"],
                action_type=ActionType(row["action_type"]),
                risk_level=RiskLevel(row["risk_level"]),
                status=StepStatus(row["status"]),
                verified=bool(row["verified"]),
                verification_summary=row["verification_summary"],
                error_message=row["error_message"],
                executed_at=row["executed_at"],
            )
            for row in rows
        ]
