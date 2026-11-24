"""Unit tests for MaestrIQ WorkflowPlanner and deterministic fallback."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from agentic_cli.models import ActionType
from agentic_cli.planner import WorkflowPlanner, build_fallback_plan


def test_build_fallback_plan_organize_and_report(tmp_path: Path) -> None:
    """Verify fallback plan for organizing a folder and generating a report."""
    plan = build_fallback_plan(
        "Organize my messy folder and create a summary report", tmp_path
    )
    assert plan.used_fallback is True
    actions = [s.action_type for s in plan.steps]
    assert actions == [
        ActionType.SCAN_DIRECTORY,
        ActionType.ORGANIZE_BY_CATEGORY,
        ActionType.GENERATE_REPORT,
    ]


def test_build_fallback_plan_rename_with_custom_prefix(tmp_path: Path) -> None:
    """Verify fallback plan extracts a requested prefix for renaming."""
    plan = build_fallback_plan(
        "Rename files with prefix archive2026 and make a report", tmp_path
    )
    rename_steps = [
        s for s in plan.steps if s.action_type == ActionType.RENAME_WITH_PREFIX
    ]
    assert len(rename_steps) == 1
    assert rename_steps[0].parameters["prefix"] == "archive2026_"


def test_planner_uses_fallback_when_no_api_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify WorkflowPlanner uses fallback when no API keys are present."""
    for key in (
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY",
    ):
        monkeypatch.delenv(key, raising=False)

    planner = WorkflowPlanner()
    plan = planner.create_plan("Clean up files", tmp_path)
    assert plan.used_fallback is True


def test_planner_live_llm_json_parsing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify WorkflowPlanner parses valid JSON returned by litellm."""
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    payload = {
        "goal": "Scan only",
        "target_directory": str(tmp_path.resolve()),
        "summary": "Quick scan.",
        "steps": [
            {
                "step_number": 1,
                "title": "Scan folder",
                "description": "Scan top-level files.",
                "action_type": "SCAN_DIRECTORY",
                "risk_level": "READ_ONLY",
                "target_path": str(tmp_path.resolve()),
                "parameters": {},
                "expected_outcome": "Folder scanned.",
            }
        ],
    }
    fenced_json = f"```json\n{json.dumps(payload)}\n```"
    mock_response = {"choices": [{"message": {"content": fenced_json}}]}

    with patch("litellm.completion", return_value=mock_response):
        planner = WorkflowPlanner()
        plan = planner.create_plan("Scan only", tmp_path)

    assert plan.used_fallback is False
    assert len(plan.steps) == 1
    assert plan.steps[0].title == "Scan folder"


def test_planner_falls_back_on_llm_exception(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify WorkflowPlanner falls back if litellm raises an error."""
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    with patch("litellm.completion", side_effect=RuntimeError("API down")):
        planner = WorkflowPlanner()
        plan = planner.create_plan("Organize files", tmp_path)

    assert plan.used_fallback is True
    assert len(plan.steps) >= 2
