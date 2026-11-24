"""Typer CLI entrypoints for MaestrIQ (agent run, demo, wizard, history)."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import questionary
import typer

from agentic_cli.models import StepStatus
from agentic_cli.orchestrator import WorkflowOrchestrator
from agentic_cli.planner import WorkflowPlanner
from agentic_cli.storage import WorkflowStorage
from agentic_cli.ui import TerminalUI

app = typer.Typer(
    name="agent",
    help=(
        "MaestrIQ — Orchestrate your everyday files and multi-step tasks "
        "with plain-English clarity, safety guardrails, and step-by-step "
        "confidence."
    ),
    no_args_is_help=False,
)


def _create_sample_demo_files(demo_dir: Path) -> None:
    """Populate a sample messy folder for the interactive demo."""
    demo_dir.mkdir(parents=True, exist_ok=True)
    samples = {
        "invoice_march.pdf": "Sample PDF invoice content",
        "meeting_notes.txt": "Notes from the Monday planning call",
        "vacation_photo.jpg": "Fake JPEG binary header",
        "budget_2026.csv": "month,amount\nJanuary,1200\n",
        "backup_bundle.zip": "PK sample archive placeholder",
    }
    for filename, content in samples.items():
        (demo_dir / filename).write_text(content, encoding="utf-8")


@app.callback(invoke_without_command=True)
def default_callback(ctx: typer.Context) -> None:
    """Show the friendly MaestrIQ welcome banner when invoked with no args."""
    if ctx.invoked_subcommand is not None:
        return
    ui = TerminalUI()
    ui.show_welcome_banner()
    ui.console.print(
        "\n[bold]Quick Start Commands:[/bold]\n"
        "  • [cyan]agent demo[/cyan]     Try a safe interactive demo in a "
        "sample folder\n"
        "  • [cyan]agent wizard[/cyan]   Guided step-by-step assistant\n"
        '  • [cyan]agent run "Organize my files" --path ./my_folder[/cyan]\n'
        "  • [cyan]agent history[/cyan]  View past workflow runs and audit "
        "logs\n"
    )


@app.command("run")
def run_command(
    goal: Annotated[
        str,
        typer.Argument(
            help="Plain-English description of what you want to accomplish."
        ),
    ],
    path: Annotated[
        Path,
        typer.Option(
            "--path",
            "-p",
            help="Target folder to organize or inspect.",
        ),
    ] = Path("."),
    yes: Annotated[
        bool,
        typer.Option(
            "--yes",
            "-y",
            help="Auto-approve safe write steps without interactive prompts.",
        ),
    ] = False,
    offline: Annotated[
        bool,
        typer.Option(
            "--offline",
            help="Use the zero-config offline planner instead of a live LLM.",
        ),
    ] = False,
    db_path: Annotated[
        Path | None,
        typer.Option(
            "--db-path",
            hidden=True,
            help="Optional custom SQLite database path.",
        ),
    ] = None,
) -> None:
    """Turn a plain-English goal into a safe, verified step-by-step workflow."""
    planner = WorkflowPlanner(force_offline=offline)
    storage = WorkflowStorage(db_path=db_path)
    orchestrator = WorkflowOrchestrator(planner=planner, storage=storage)
    status = orchestrator.execute_goal(
        goal=goal,
        target_directory=path,
        auto_approve=yes,
    )
    if status == StepStatus.FAILED:
        raise typer.Exit(code=1)


@app.command("demo")
def demo_command(
    path: Annotated[
        Path,
        typer.Option(
            "--path",
            "-p",
            help="Where to create the sample messy folder.",
        ),
    ] = Path("./maestriq_demo_folder"),
    yes: Annotated[
        bool,
        typer.Option(
            "--yes",
            "-y",
            help="Run the demo end-to-end without pausing for confirmation.",
        ),
    ] = False,
    db_path: Annotated[
        Path | None,
        typer.Option("--db-path", hidden=True),
    ] = None,
) -> None:
    """Create a sample messy folder with 5 files and organize it safely."""
    _create_sample_demo_files(path)
    planner = WorkflowPlanner(force_offline=True)
    storage = WorkflowStorage(db_path=db_path)
    orchestrator = WorkflowOrchestrator(planner=planner, storage=storage)
    orchestrator.execute_goal(
        goal="Organize this messy folder into categories and write a report",
        target_directory=path,
        auto_approve=yes,
    )


@app.command("wizard")
def wizard_command(
    db_path: Annotated[
        Path | None,
        typer.Option("--db-path", hidden=True),
    ] = None,
) -> None:
    """Launch an interactive guided menu for non-technical users."""
    ui = TerminalUI()
    ui.show_welcome_banner()

    preset = questionary.select(
        "What would you like MaestrIQ to help you with today?",
        choices=[
            "Organize files into category folders and create a summary report",
            "Rename files with a clean prefix and create a summary report",
            "Type my own custom goal in plain English",
        ],
    ).ask()

    if not preset:
        ui.console.print("[yellow]Wizard cancelled.[/yellow]")
        return

    if preset == "Type my own custom goal in plain English":
        goal = (
            questionary.text("Describe your goal in plain English:").ask()
            or "Organize files and generate report"
        )
    elif "Rename" in str(preset):
        prefix = (
            questionary.text(
                "What prefix would you like to add?", default="2026_"
            ).ask()
            or "2026_"
        )
        goal = f"Rename files with prefix {prefix} and generate a report"
    else:
        goal = str(preset)

    folder_answer = (
        questionary.text(
            "Which folder should we work on?", default="./maestriq_demo_folder"
        ).ask()
        or "./maestriq_demo_folder"
    )
    target_path = Path(folder_answer)
    if not target_path.exists():
        _create_sample_demo_files(target_path)

    orchestrator = WorkflowOrchestrator(
        planner=WorkflowPlanner(),
        storage=WorkflowStorage(db_path=db_path),
        ui=ui,
    )
    orchestrator.execute_goal(goal=goal, target_directory=target_path)


@app.command("history")
def history_command(
    limit: Annotated[
        int,
        typer.Option("--limit", "-n", help="Maximum number of runs to show."),
    ] = 10,
    db_path: Annotated[
        Path | None,
        typer.Option("--db-path", hidden=True),
    ] = None,
) -> None:
    """View recent workflow runs and their completion status."""
    storage = WorkflowStorage(db_path=db_path)
    ui = TerminalUI()
    runs = storage.list_runs(limit=limit)
    ui.show_history(runs)


def main() -> None:
    """Entrypoint function for the `agent` console script."""
    app()


if __name__ == "__main__":  # pragma: no cover
    main()
