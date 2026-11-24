# Specification: MVP Core Platform (`mvp_core_platform_20261124`)

## Overview
Build the complete MVP core platform for **MaestrIQ** (*Agentic Workflow & Automation Platform*), a Python CLI assistant that lets non-technical users orchestrate everyday file organization and multi-step tasks in plain English with hybrid risk-tiered safety guardrails, post-step verification, and offline fallback support.

## Functional Requirements
1. **Domain Models & Validation (`models.py`)**:
   - Define `RiskLevel` (`READ_ONLY`, `WRITE_SAFE`, `DESTRUCTIVE`), `ActionType` (`SCAN_DIRECTORY`, `ORGANIZE_BY_CATEGORY`, `RENAME_WITH_PREFIX`, `GENERATE_REPORT`), and `StepStatus` (`PENDING`, `RUNNING`, `COMPLETED`, `SKIPPED`, `FAILED`, `CANCELLED`).
   - Define `WorkflowStep`, `WorkflowPlan` (with sequential 1..N `step_number` validator), `VerificationResult`, `WorkflowRunRecord`, and `StepExecutionRecord`.
2. **SQLite Persistence (`storage.py`)**:
   - Persist workflow runs (`workflow_runs`) and individual step executions (`step_executions`) in SQLite (`~/.agentic_platform/history.db` by default).
3. **Built-in Safe File Tools (`tools.py`)**:
   - `scan_directory`: Inspect files and subdirectories without modifying disk.
   - `organize_by_category`: Sort files into `Documents/`, `Images/`, `Archives/`, `Data/`, and `Other/` with automatic `_1`, `_2` filename collision protection.
   - `rename_with_prefix`: Add a consistent prefix to top-level files safely without duplicating existing prefixes.
   - `generate_report`: Generate a clean Markdown summary (`organization_report.md`) of the folder contents.
   - Provide `preview_tool_action` (dry-run preview lines) and `execute_tool_action`.
4. **Post-Step Verification (`verifier.py`)**:
   - `verify_step_execution` independently checks disk state after each tool run and returns a `VerificationResult` with `[✓] Verified` summary details.
5. **Planner (`planner.py`)**:
   - `WorkflowPlanner` supports live LLM JSON plan generation via `litellm.completion` and deterministic zero-config offline planning via `build_fallback_plan`.
6. **Terminal UI (`ui.py`)**:
   - `TerminalUI` renders the `MaestrIQ — Agentic Workflow Assistant` welcome banner, numbered plan preview tables, color-coded risk badges, safety confirmation preview panels, run history tables, and `translate_error_to_plain_english`.
7. **Orchestrator (`orchestrator.py`)**:
   - `WorkflowOrchestrator` coordinates planning, plan confirmation, hybrid risk-tiered step confirmation (`READ_ONLY` auto-runs; `WRITE_SAFE` and `DESTRUCTIVE` show preview & prompt unless auto-approved), post-step verification, SQLite logging, and interactive `Retry` / `Skip` / `Cancel` error recovery.
8. **CLI Commands (`cli.py`)**:
   - `agent run`: Execute a plain-English goal on a target folder.
   - `agent demo`: Create a sample messy folder and walk through organizing it.
   - `agent wizard`: Interactive guided prompt for choosing a common task and folder.
   - `agent history`: View recent workflow runs from SQLite storage.
   - Default `agent` callback showing friendly quick-start help when invoked with no subcommand.

## Non-Functional Requirements
- **Test Coverage**: >80% unit & integration test coverage via `pytest` and `pytest-cov`.
- **Code Style**: Google Python Style Guide compliance, enforced via `ruff` with `line-length = 80`.
