"""Unit tests for MaestrIQ SQLite persistence in WorkflowStorage."""

from __future__ import annotations

from pathlib import Path

from agentic_cli.models import (
    ActionType,
    RiskLevel,
    StepExecutionRecord,
    StepStatus,
)
from agentic_cli.storage import WorkflowStorage


def test_create_and_get_run(tmp_path: Path) -> None:
    """Verify creating a workflow run and fetching it by ID."""
    storage = WorkflowStorage(db_path=tmp_path / "history.db")
    run_id = storage.create_run(
        goal="Organize Downloads",
        target_directory="/tmp/downloads",
        used_fallback=True,
    )
    assert run_id >= 1

    run = storage.get_run(run_id)
    assert run is not None
    assert run.goal == "Organize Downloads"
    assert run.status == StepStatus.RUNNING
    assert run.used_fallback is True


def test_update_run_status_and_missing_run(tmp_path: Path) -> None:
    """Verify updating run status and returning None for unknown run ID."""
    storage = WorkflowStorage(db_path=tmp_path / "history.db")
    run_id = storage.create_run(
        goal="Rename photos",
        target_directory="/tmp/photos",
    )
    storage.update_run_status(run_id, StepStatus.COMPLETED)

    updated = storage.get_run(run_id)
    assert updated is not None
    assert updated.status == StepStatus.COMPLETED
    assert updated.completed_at is not None
    assert storage.get_run(9999) is None


def test_record_and_query_steps_and_list_runs(tmp_path: Path) -> None:
    """Verify recording step executions and listing recent runs."""
    storage = WorkflowStorage(db_path=tmp_path / "history.db")
    first_id = storage.create_run("First goal", "/tmp/a")
    second_id = storage.create_run("Second goal", "/tmp/b")

    step_id = storage.record_step(
        StepExecutionRecord(
            run_id=second_id,
            step_number=1,
            title="Inspect folder",
            action_type=ActionType.SCAN_DIRECTORY,
            risk_level=RiskLevel.READ_ONLY,
            status=StepStatus.COMPLETED,
            verified=True,
            verification_summary="[✓] Verified",
        )
    )
    assert step_id >= 1

    steps = storage.get_steps_for_run(second_id)
    assert len(steps) == 1
    assert steps[0].title == "Inspect folder"
    assert steps[0].verified is True

    runs = storage.list_runs(limit=10)
    assert [r.id for r in runs] == [second_id, first_id]
