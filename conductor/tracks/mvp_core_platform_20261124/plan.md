# Implementation Plan: MVP Core Platform (`mvp_core_platform_20261124`)

## Phase 1: Project Scaffolding, Domain Models & SQLite Storage
- [x] Task: Configure `pyproject.toml` with dependencies, `agent` CLI entrypoint, pytest, and ruff (`line-length = 80`)
- [x] Task: Implement Pydantic v2 schemas in `src/agentic_cli/models.py` with unit tests in `tests/test_models.py`
- [x] Task: Implement `WorkflowStorage` SQLite persistence in `src/agentic_cli/storage.py` with unit tests in `tests/test_storage.py`
- [x] Task: Conductor - User Manual Verification 'Phase 1: Project Scaffolding, Domain Models & SQLite Storage' (Protocol in workflow.md)

## Phase 2: Safe Local File Tools & Post-Step Verifier
- [x] Task: Implement built-in safe file tools (`scan_directory`, `organize_by_category`, `rename_with_prefix`, `generate_report`, `preview_tool_action`, `execute_tool_action`) in `src/agentic_cli/tools.py`
- [x] Task: Implement post-step disk verifier (`verify_step_execution`) in `src/agentic_cli/verifier.py`
- [x] Task: Write unit tests for tools and verifier in `tests/test_tools_and_verifier.py`
- [x] Task: Conductor - User Manual Verification 'Phase 2: Safe Local File Tools & Post-Step Verifier' (Protocol in workflow.md)

## Phase 3: AI Workflow Planner & Offline Fallback Engine
- [x] Task: Implement `WorkflowPlanner` (LiteLLM JSON completion + deterministic `build_fallback_plan`) in `src/agentic_cli/planner.py`
- [x] Task: Write unit tests for live LLM mocking and fallback plans in `tests/test_planner.py`
- [x] Task: Conductor - User Manual Verification 'Phase 3: AI Workflow Planner & Offline Fallback Engine' (Protocol in workflow.md)

## Phase 4: Rich Terminal UI, Orchestrator & CLI Entrypoints
- [x] Task: Implement `TerminalUI` and `translate_error_to_plain_english` in `src/agentic_cli/ui.py`
- [x] Task: Implement `WorkflowOrchestrator` with hybrid risk-tiered execution and `Retry`/`Skip`/`Cancel` error recovery in `src/agentic_cli/orchestrator.py`
- [x] Task: Implement Typer CLI (`run`, `demo`, `wizard`, `history`) in `src/agentic_cli/cli.py`
- [x] Task: Write unit and integration tests for UI, orchestrator, and CLI in `tests/test_orchestrator_and_cli.py`
- [x] Task: Write bilingual (English & Chinese) non-technical user guide in `README.md`
- [x] Task: Conductor - User Manual Verification 'Phase 4: Rich Terminal UI, Orchestrator & CLI Entrypoints' (Protocol in workflow.md)
