"""Rich terminal UI and plain-English error translation for MaestrIQ."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from agentic_cli.models import (
    RiskLevel,
    VerificationResult,
    WorkflowPlan,
    WorkflowRunRecord,
    WorkflowStep,
)


def translate_error_to_plain_english(error: Exception) -> str:
    """Convert a technical Python exception into friendly plain English."""
    if isinstance(error, FileNotFoundError):
        return (
            "We couldn't find that folder or file. Please double-check that "
            "the folder path exists and hasn't been moved or renamed."
        )
    if isinstance(error, PermissionError):
        return (
            "Your computer didn't allow access to this file or folder. Please "
            "check that the file isn't locked or open in another program."
        )
    if isinstance(error, NotADirectoryError):
        return (
            "The path you gave points to a single file instead of a folder. "
            "Please provide a folder path."
        )
    if isinstance(error, IsADirectoryError):
        return (
            "We expected a file here, but found a folder instead. Please "
            "check the target folder contents."
        )
    return (
        f"Something unexpected happened while working on this step: "
        f"{error}. Your existing files are safe."
    )


def format_risk_badge(risk_level: RiskLevel) -> str:
    """Return a Rich-styled badge for a step's RiskLevel."""
    if risk_level == RiskLevel.READ_ONLY:
        return "[bold green]LOW RISK (Read-Only)[/bold green]"
    if risk_level == RiskLevel.WRITE_SAFE:
        return "[bold yellow]MEDIUM RISK (Preview & Confirm)[/bold yellow]"
    return "[bold red]HIGH RISK (Requires Explicit Approval)[/bold red]"


class TerminalUI:
    """Renders friendly panels, checklists, and prompts for MaestrIQ."""

    def __init__(self, console: Console | None = None) -> None:
        """Initialize TerminalUI with an optional Rich Console."""
        self.console = console or Console()

    def show_welcome_banner(self) -> None:
        """Display the MaestrIQ welcome banner."""
        banner = Panel(
            "[bold cyan]MaestrIQ — Agentic Workflow Assistant[/bold cyan]\n"
            "[dim]Orchestrate your everyday files and multi-step tasks with "
            "plain-English clarity,\nsafety guardrails, and step-by-step "
            "confidence.[/dim]",
            border_style="cyan",
            expand=False,
        )
        self.console.print(banner)

    def show_plan(self, plan: WorkflowPlan) -> None:
        """Render the numbered workflow plan table with risk badges."""
        mode_label = (
            "Offline Smart Planner (Zero-Config)"
            if plan.used_fallback
            else "AI Workflow Planner"
        )
        self.console.print(
            Panel(
                f"[bold]Goal:[/bold] {plan.goal}\n"
                f"[bold]Target Folder:[/bold] `{plan.target_directory}`\n"
                f"[bold]Summary:[/bold] {plan.summary}\n"
                f"[bold]Planner Mode:[/bold] {mode_label}",
                title="[bold cyan]Proposed Step-by-Step Plan[/bold cyan]",
                border_style="cyan",
            )
        )

        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Step", justify="right", width=6)
        table.add_column("What We'll Do", min_width=24)
        table.add_column("Safety Level", min_width=22)
        table.add_column("Expected Outcome", min_width=26)

        for step in plan.steps:
            table.add_row(
                str(step.step_number),
                f"[bold]{step.title}[/bold]\n[dim]{step.description}[/dim]",
                format_risk_badge(step.risk_level),
                step.expected_outcome,
            )

        self.console.print(table)

    def show_step_preview(
        self, step: WorkflowStep, preview_lines: list[str]
    ) -> None:
        """Display a plain-English preview panel before modifying files."""
        max_lines = 12
        shown = preview_lines[:max_lines]
        body = "\n".join(f"• {line}" for line in shown)
        if len(preview_lines) > max_lines:
            extra = len(preview_lines) - max_lines
            body += f"\n• ...and {extra} more change(s)."

        self.console.print(
            Panel(
                f"[bold]Step {step.step_number}: {step.title}[/bold]\n"
                f"Safety Tier: {format_risk_badge(step.risk_level)}\n\n"
                f"[bold]Proposed Changes:[/bold]\n{body}",
                title="[bold yellow]Safety Preview[/bold yellow]",
                border_style="yellow",
            )
        )

    def show_step_verification(
        self, step: WorkflowStep, result: VerificationResult
    ) -> None:
        """Print the post-step verification badge and summary."""
        if result.verified:
            self.console.print(
                f"[bold green]Step {step.step_number} ({step.title}): "
                f"{result.summary}[/bold green]"
            )
        else:
            self.console.print(
                f"[bold red]Step {step.step_number} ({step.title}): "
                f"{result.summary}[/bold red]"
            )

    def show_error_panel(
        self, step: WorkflowStep, error: Exception
    ) -> str:
        """Display a friendly error explanation and return the message."""
        friendly = translate_error_to_plain_english(error)
        self.console.print(
            Panel(
                f"[bold]Step {step.step_number}: {step.title}[/bold]\n\n"
                f"{friendly}",
                title="[bold red]We Hit a Small Snag[/bold red]",
                border_style="red",
            )
        )
        return friendly

    def show_history(self, runs: list[WorkflowRunRecord]) -> None:
        """Render a table of recent workflow runs from SQLite history."""
        if not runs:
            self.console.print(
                "[yellow]No workflow runs recorded yet. Try `agent demo` or "
                "`agent run`![/yellow]"
            )
            return

        table = Table(
            title="MaestrIQ Recent Workflow Runs",
            show_header=True,
            header_style="bold cyan",
        )
        table.add_column("Run ID", justify="right", width=8)
        table.add_column("Goal", min_width=24)
        table.add_column("Target Folder", min_width=20)
        table.add_column("Status", width=12)
        table.add_column("Created At (UTC)", width=26)

        for run in runs:
            status_color = (
                "green"
                if run.status.value == "COMPLETED"
                else "red"
                if run.status.value == "FAILED"
                else "yellow"
            )
            table.add_row(
                str(run.id),
                run.goal,
                run.target_directory,
                f"[{status_color}]{run.status.value}[/{status_color}]",
                run.created_at,
            )

        self.console.print(table)
