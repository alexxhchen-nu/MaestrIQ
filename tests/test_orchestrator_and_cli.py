"""Unit and integration tests for UI, WorkflowOrchestrator, and Typer CLI."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

from typer.testing import CliRunner

from agentic_cli.cli import app
from agentic_cli.models import (
    ActionType,
    RiskLevel,
    StepStatus,
    VerificationResult,
    WorkflowPlan,
    WorkflowStep,
)
from agentic_cli.orchestrator import (
    WorkflowOrchestrator,
    _default_confirm,
    _default_recovery,
)
from agentic_cli.planner import WorkflowPlanner
from agentic_cli.storage import WorkflowStorage
from agentic_cli.ui import (
    TerminalUI,
    format_risk_badge,
    translate_error_to_plain_english,
)

runner = CliRunner()


def test_translate_error_to_plain_english_variants() -> None:
    """Verify plain-English translation for common filesystem exceptions."""
    assert "couldn't find" in translate_error_to_plain_english(
        FileNotFoundError("no file")
    )
    assert "didn't allow access" in translate_error_to_plain_english(
        PermissionError("denied")
    )
    msg = translate_error_to_plain_english(NotADirectoryError("not dir"))
    assert "single file instead of a folder" in msg
    assert "found a folder instead" in translate_error_to_plain_english(
        IsADirectoryError("is dir")
    )
    assert "Your existing files are safe" in translate_error_to_plain_english(
        RuntimeError("boom")
    )


def test_format_risk_badge_and_ui_methods() -> None:
    """Verify risk badges, step preview truncation, and verification display."""
    assert "LOW RISK" in format_risk_badge(RiskLevel.READ_ONLY)
    assert "MEDIUM RISK" in format_risk_badge(RiskLevel.WRITE_SAFE)
    assert "HIGH RISK" in format_risk_badge(RiskLevel.DESTRUCTIVE)

    ui = TerminalUI()
    step = WorkflowStep(
        step_number=1,
        title="Organize",
        description="Sort files",
        action_type=ActionType.ORGANIZE_BY_CATEGORY,
        risk_level=RiskLevel.DESTRUCTIVE,
        target_path="/tmp/demo",
        expected_outcome="Sorted",
    )
    lines = [f"Move file_{i}.txt" for i in range(15)]
    ui.show_step_preview(step, lines)
    ui.show_step_verification(
        step, VerificationResult(verified=False, summary="Failed check")
    )
    ui.show_history([])


def test_orchestrator_auto_approve_end_to_end(tmp_path: Path) -> None:
    """Verify full workflow execution when auto_approve is True."""
    target = tmp_path / "messy"
    target.mkdir()
    (target / "doc.pdf").write_text("pdf", encoding="utf-8")
    (target / "pic.png").write_text("png", encoding="utf-8")

    storage = WorkflowStorage(db_path=tmp_path / "history.db")
    planner = WorkflowPlanner(force_offline=True)
    orchestrator = WorkflowOrchestrator(planner=planner, storage=storage)

    status = orchestrator.execute_goal(
        goal="Organize files and write a report",
        target_directory=target,
        auto_approve=True,
    )
    assert status == StepStatus.COMPLETED
    assert (target / "Documents" / "doc.pdf").exists()
    assert (target / "Images" / "pic.png").exists()
    assert (target / "organization_report.md").exists()


def test_orchestrator_cancel_before_start(tmp_path: Path) -> None:
    """Verify workflow cancels cleanly if user declines initial plan prompt."""
    storage = WorkflowStorage(db_path=tmp_path / "history.db")
    orchestrator = WorkflowOrchestrator(
        planner=WorkflowPlanner(force_offline=True),
        storage=storage,
        confirm_fn=lambda _: False,
    )
    status = orchestrator.execute_goal(
        goal="Organize files",
        target_directory=tmp_path,
        auto_approve=False,
    )
    assert status == StepStatus.CANCELLED
    runs = storage.list_runs()
    assert runs[0].status == StepStatus.CANCELLED


def test_orchestrator_skip_individual_write_step(tmp_path: Path) -> None:
    """Verify user can approve plan but skip a single WRITE_SAFE step."""
    (tmp_path / "sample.txt").write_text("hello", encoding="utf-8")
    storage = WorkflowStorage(db_path=tmp_path / "history.db")
    responses = iter([True, False, True])

    orchestrator = WorkflowOrchestrator(
        planner=WorkflowPlanner(force_offline=True),
        storage=storage,
        confirm_fn=lambda _: next(responses),
    )
    status = orchestrator.execute_goal(
        goal="Organize files and generate report",
        target_directory=tmp_path,
        auto_approve=False,
    )
    assert status == StepStatus.COMPLETED
    assert (tmp_path / "sample.txt").exists()
    runs = storage.list_runs()
    steps = storage.get_steps_for_run(runs[0].id or 1)
    assert any(s.status == StepStatus.SKIPPED for s in steps)


def test_orchestrator_destructive_always_confirms(tmp_path: Path) -> None:
    """Verify DESTRUCTIVE steps still ask for confirmation even with --yes."""
    plan = WorkflowPlan(
        goal="High risk task",
        target_directory=str(tmp_path),
        summary="Test destructive confirmation.",
        steps=[
            WorkflowStep(
                step_number=1,
                title="High risk step",
                description="Requires confirmation.",
                action_type=ActionType.GENERATE_REPORT,
                risk_level=RiskLevel.DESTRUCTIVE,
                target_path=str(tmp_path),
                expected_outcome="Report written.",
            )
        ],
    )
    planner = MagicMock()
    planner.create_plan.return_value = plan
    storage = WorkflowStorage(db_path=tmp_path / "history.db")

    prompts: list[str] = []

    def confirm_cb(msg: str) -> bool:
        prompts.append(msg)
        return True

    orchestrator = WorkflowOrchestrator(
        planner=planner,
        storage=storage,
        confirm_fn=confirm_cb,
    )
    status = orchestrator.execute_goal(
        "High risk task", tmp_path, auto_approve=True
    )
    assert status == StepStatus.COMPLETED
    assert len(prompts) == 1


def test_orchestrator_error_recovery_retry_and_skip(tmp_path: Path) -> None:
    """Verify Retry and Skip recovery choices when a step raises an error."""
    missing_dir = tmp_path / "missing_folder"
    storage = WorkflowStorage(db_path=tmp_path / "history.db")

    decisions = iter(["Retry", "Skip"])

    def recovery_cb(step: WorkflowStep, err: str) -> str:
        _ = (step, err)
        choice = next(decisions)
        if choice == "Retry":
            missing_dir.mkdir(parents=True, exist_ok=True)
            (missing_dir / "item.txt").write_text("ok", encoding="utf-8")
        return choice

    orchestrator = WorkflowOrchestrator(
        planner=WorkflowPlanner(force_offline=True),
        storage=storage,
        confirm_fn=lambda _: True,
        recovery_fn=recovery_cb,
    )
    status = orchestrator.execute_goal(
        "Organize files", missing_dir, auto_approve=False
    )
    assert status == StepStatus.COMPLETED


def test_orchestrator_error_recovery_skip_and_cancel(tmp_path: Path) -> None:
    """Verify Skip and Cancel branches when a step fails on a missing folder."""
    missing_dir = tmp_path / "never_created"
    storage = WorkflowStorage(db_path=tmp_path / "history.db")
    decisions = iter(["Skip", "Cancel"])

    orchestrator = WorkflowOrchestrator(
        planner=WorkflowPlanner(force_offline=True),
        storage=storage,
        confirm_fn=lambda _: True,
        recovery_fn=lambda _s, _e: next(decisions),
    )
    status = orchestrator.execute_goal(
        "Organize files", missing_dir, auto_approve=False
    )
    assert status == StepStatus.FAILED


def test_default_questionary_callbacks() -> None:
    """Verify _default_confirm and _default_recovery wrappers with mocks."""
    step = WorkflowStep(
        step_number=1,
        title="Scan",
        description="Scan",
        action_type=ActionType.SCAN_DIRECTORY,
        risk_level=RiskLevel.READ_ONLY,
        target_path="/tmp",
        expected_outcome="Done",
    )
    with patch("questionary.confirm") as mock_confirm:
        mock_confirm.return_value.ask.return_value = True
        assert _default_confirm("Proceed?") is True

    with patch("questionary.select") as mock_select:
        mock_select.return_value.ask.return_value = "Skip"
        assert _default_recovery(step, "error") == "Skip"


def test_cli_default_banner() -> None:
    """Verify running `agent` with no arguments prints the welcome banner."""
    result = runner.invoke(app, [])
    assert result.exit_code == 0
    assert "MaestrIQ" in result.stdout
    assert "Quick Start Commands" in result.stdout


def test_cli_demo_and_history_commands(tmp_path: Path) -> None:
    """Verify `agent demo --yes` and `agent history` work end-to-end."""
    demo_dir = tmp_path / "demo_target"
    db_path = tmp_path / "history.db"

    res_demo = runner.invoke(
        app,
        [
            "demo",
            "--path",
            str(demo_dir),
            "--yes",
            "--db-path",
            str(db_path),
        ],
    )
    assert res_demo.exit_code == 0
    assert (demo_dir / "Documents" / "invoice_march.pdf").exists()
    assert (demo_dir / "organization_report.md").exists()

    res_hist = runner.invoke(
        app, ["history", "--db-path", str(db_path), "--limit", "5"]
    )
    assert res_hist.exit_code == 0
    assert "MaestrIQ Recent Workflow Runs" in res_hist.stdout


def test_cli_run_command_success_and_failure(tmp_path: Path) -> None:
    """Verify `agent run` succeeds on valid dir and exits 1 on failure."""
    work_dir = tmp_path / "work"
    work_dir.mkdir()
    (work_dir / "data.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    db_path = tmp_path / "history.db"

    res_ok = runner.invoke(
        app,
        [
            "run",
            "Organize my folder",
            "--path",
            str(work_dir),
            "--yes",
            "--offline",
            "--db-path",
            str(db_path),
        ],
    )
    assert res_ok.exit_code == 0
    assert (work_dir / "Data" / "data.csv").exists()

    res_fail = runner.invoke(
        app,
        [
            "run",
            "Organize missing folder",
            "--path",
            str(tmp_path / "ghost_dir"),
            "--yes",
            "--offline",
            "--db-path",
            str(db_path),
        ],
    )
    assert res_fail.exit_code == 1


def test_cli_wizard_command_preset_and_cancel(tmp_path: Path) -> None:
    """Verify `agent wizard` handles user cancellation and rename preset."""
    db_path = tmp_path / "history.db"
    target_dir = tmp_path / "wiz_folder"

    with patch("questionary.select") as mock_select:
        mock_select.return_value.ask.return_value = None
        res_cancel = runner.invoke(
            app, ["wizard", "--db-path", str(db_path)]
        )
        assert res_cancel.exit_code == 0
        assert "Wizard cancelled" in res_cancel.stdout

    with (
        patch("questionary.select") as mock_select,
        patch("questionary.text") as mock_text,
        patch("questionary.confirm") as mock_confirm,
    ):
        mock_select.return_value.ask.return_value = (
            "Rename files with a clean prefix and create a summary report"
        )
        mock_text.return_value.ask.side_effect = [
            "proj_",
            str(target_dir),
        ]
        mock_confirm.return_value.ask.return_value = True

        res_wiz = runner.invoke(
            app, ["wizard", "--db-path", str(db_path)]
        )
        assert res_wiz.exit_code == 0


def test_cli_wizard_custom_goal(tmp_path: Path) -> None:
    """Verify `agent wizard` custom plain-English goal flow."""
    db_path = tmp_path / "history.db"
    target_dir = tmp_path / "wiz_custom"
    target_dir.mkdir()
    (target_dir / "notes.txt").write_text("hi", encoding="utf-8")

    with (
        patch("questionary.select") as mock_select,
        patch("questionary.text") as mock_text,
        patch("questionary.confirm") as mock_confirm,
    ):
        mock_select.return_value.ask.return_value = (
            "Type my own custom goal in plain English"
        )
        mock_text.return_value.ask.side_effect = [
            "Organize files and write a report",
            str(target_dir),
        ]
        mock_confirm.return_value.ask.return_value = True

        res = runner.invoke(app, ["wizard", "--db-path", str(db_path)])
        assert res.exit_code == 0
        assert (target_dir / "Documents" / "notes.txt").exists()
