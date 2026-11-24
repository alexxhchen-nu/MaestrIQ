"""Hybrid risk-tiered workflow orchestrator for MaestrIQ."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import questionary

from agentic_cli.models import (
    RiskLevel,
    StepExecutionRecord,
    StepStatus,
    WorkflowStep,
)
from agentic_cli.planner import WorkflowPlanner
from agentic_cli.storage import WorkflowStorage
from agentic_cli.tools import execute_tool_action, preview_tool_action
from agentic_cli.ui import TerminalUI
from agentic_cli.verifier import verify_step_execution

ConfirmCallback = Callable[[str], bool]
RecoveryCallback = Callable[[WorkflowStep, str], str]


def _default_confirm(message: str) -> bool:
    """Prompt the user for a Yes/No confirmation via questionary."""
    answer = questionary.confirm(message, default=True).ask()
    return bool(answer)


def _default_recovery(step: WorkflowStep, friendly_error: str) -> str:
    """Prompt the user for Retry, Skip, or Cancel when a step fails."""
    _ = (step, friendly_error)
    choice = questionary.select(
        "How would you like to proceed?",
        choices=["Retry", "Skip", "Cancel"],
        default="Cancel",
    ).ask()
    return str(choice or "Cancel")


class WorkflowOrchestrator:
    """Coordinates planning, safety guardrails, execution, and verification."""

    def __init__(
        self,
        planner: WorkflowPlanner | None = None,
        storage: WorkflowStorage | None = None,
        ui: TerminalUI | None = None,
        confirm_fn: ConfirmCallback | None = None,
        recovery_fn: RecoveryCallback | None = None,
    ) -> None:
        """Initialize the orchestrator with configurable collaborators."""
        self.planner = planner or WorkflowPlanner()
        self.storage = storage or WorkflowStorage()
        self.ui = ui or TerminalUI()
        self.confirm_fn = confirm_fn or _default_confirm
        self.recovery_fn = recovery_fn or _default_recovery

    def _should_confirm_step(
        self, step: WorkflowStep, auto_approve: bool
    ) -> bool:
        """Determine if a step requires interactive user confirmation."""
        if step.risk_level == RiskLevel.READ_ONLY:
            return False
        if step.risk_level == RiskLevel.WRITE_SAFE:
            return not auto_approve
        return True

    def execute_goal(
        self,
        goal: str,
        target_directory: Path | str,
        auto_approve: bool = False,
    ) -> StepStatus:
        """Plan, confirm, execute, and verify a multi-step workflow goal."""
        self.ui.show_welcome_banner()
        plan = self.planner.create_plan(goal, target_directory)
        self.ui.show_plan(plan)

        run_id = self.storage.create_run(
            goal=plan.goal,
            target_directory=plan.target_directory,
            used_fallback=plan.used_fallback,
        )

        if not auto_approve:
            proceed = self.confirm_fn(
                "Would you like to start this workflow plan?"
            )
            if not proceed:
                self.storage.update_run_status(run_id, StepStatus.CANCELLED)
                self.ui.console.print(
                    "[yellow]Workflow cancelled before making any changes."
                    "[/yellow]"
                )
                return StepStatus.CANCELLED

        for step in plan.steps:
            preview_lines = preview_tool_action(step)
            if step.risk_level != RiskLevel.READ_ONLY:
                self.ui.show_step_preview(step, preview_lines)

            if self._should_confirm_step(step, auto_approve):
                approved = self.confirm_fn(
                    f"Approve Step {step.step_number} ({step.title})?"
                )
                if not approved:
                    self.storage.record_step(
                        StepExecutionRecord(
                            run_id=run_id,
                            step_number=step.step_number,
                            title=step.title,
                            action_type=step.action_type,
                            risk_level=step.risk_level,
                            status=StepStatus.SKIPPED,
                            verified=False,
                            verification_summary="Skipped by user.",
                        )
                    )
                    self.ui.console.print(
                        f"[yellow]Skipped Step {step.step_number}: "
                        f"{step.title}[/yellow]"
                    )
                    continue

            while True:
                try:
                    output = execute_tool_action(step)
                    verification = verify_step_execution(step, output)
                    self.ui.show_step_verification(step, verification)
                    step_status = (
                        StepStatus.COMPLETED
                        if verification.verified
                        else StepStatus.FAILED
                    )
                    self.storage.record_step(
                        StepExecutionRecord(
                            run_id=run_id,
                            step_number=step.step_number,
                            title=step.title,
                            action_type=step.action_type,
                            risk_level=step.risk_level,
                            status=step_status,
                            verified=verification.verified,
                            verification_summary=verification.summary,
                        )
                    )
                    break
                except Exception as exc:
                    friendly = self.ui.show_error_panel(step, exc)
                    decision = (
                        "Cancel"
                        if auto_approve
                        else self.recovery_fn(step, friendly)
                    )
                    if decision == "Retry":
                        continue
                    if decision == "Skip":
                        self.storage.record_step(
                            StepExecutionRecord(
                                run_id=run_id,
                                step_number=step.step_number,
                                title=step.title,
                                action_type=step.action_type,
                                risk_level=step.risk_level,
                                status=StepStatus.SKIPPED,
                                verified=False,
                                verification_summary="Skipped after error.",
                                error_message=friendly,
                            )
                        )
                        break

                    self.storage.record_step(
                        StepExecutionRecord(
                            run_id=run_id,
                            step_number=step.step_number,
                            title=step.title,
                            action_type=step.action_type,
                            risk_level=step.risk_level,
                            status=StepStatus.FAILED,
                            verified=False,
                            verification_summary="Failed and cancelled.",
                            error_message=friendly,
                        )
                    )
                    self.storage.update_run_status(run_id, StepStatus.FAILED)
                    return StepStatus.FAILED

        self.storage.update_run_status(run_id, StepStatus.COMPLETED)
        self.ui.console.print(
            "\n[bold green]All done! Your workflow completed safely."
            "[/bold green]"
        )
        return StepStatus.COMPLETED
