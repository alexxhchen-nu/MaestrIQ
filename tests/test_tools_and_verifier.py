"""Unit tests for built-in safe file tools and post-step disk verifier."""

from __future__ import annotations

from pathlib import Path

import pytest

from agentic_cli.models import ActionType, RiskLevel, WorkflowStep
from agentic_cli.tools import (
    REPORT_FILENAME,
    classify_extension,
    execute_tool_action,
    generate_report,
    organize_by_category,
    preview_tool_action,
    rename_with_prefix,
    scan_directory,
)
from agentic_cli.verifier import verify_step_execution


def _step(
    action: ActionType,
    target_path: Path,
    params: dict[str, str] | None = None,
) -> WorkflowStep:
    """Build a WorkflowStep helper for testing tools and verification."""
    return WorkflowStep(
        step_number=1,
        title=f"Run {action.value}",
        description="Test step description",
        action_type=action,
        risk_level=RiskLevel.WRITE_SAFE,
        target_path=str(target_path),
        parameters=params or {},
        expected_outcome="Expected outcome",
    )


def test_classify_extension() -> None:
    """Verify extension mapping to Documents, Images, Archives, Data, Other."""
    assert classify_extension(".PDF") == "Documents"
    assert classify_extension(".png") == "Images"
    assert classify_extension(".zip") == "Archives"
    assert classify_extension(".csv") == "Data"
    assert classify_extension(".unknown") == "Other"


def test_scan_directory_and_verifier(tmp_path: Path) -> None:
    """Verify scan_directory counts files and folders and passes verifier."""
    (tmp_path / "doc.pdf").write_text("pdf", encoding="utf-8")
    (tmp_path / "pic.jpg").write_text("jpg", encoding="utf-8")
    (tmp_path / ".hidden").write_text("secret", encoding="utf-8")
    (tmp_path / "Subfolder").mkdir()

    step = _step(ActionType.SCAN_DIRECTORY, tmp_path)
    preview = preview_tool_action(step)
    assert "no files will be changed" in preview[0]

    output = execute_tool_action(step)
    assert output["file_count"] == 2
    assert output["folder_count"] == 1

    result = verify_step_execution(step, output)
    assert result.verified is True
    assert "[✓] Verified" in result.summary


def test_scan_directory_errors(tmp_path: Path) -> None:
    """Ensure scan_directory raises clear errors on missing or file path."""
    with pytest.raises(FileNotFoundError):
        scan_directory(tmp_path / "missing")

    single_file = tmp_path / "file.txt"
    single_file.write_text("hi", encoding="utf-8")
    with pytest.raises(NotADirectoryError):
        scan_directory(single_file)


def test_organize_by_category_with_collision_protection(
    tmp_path: Path,
) -> None:
    """Verify organize_by_category sorts files and prevents overwrites."""
    docs_dir = tmp_path / "Documents"
    docs_dir.mkdir()
    (docs_dir / "note.txt").write_text("existing", encoding="utf-8")
    (tmp_path / "note.txt").write_text("new note", encoding="utf-8")
    (tmp_path / "photo.png").write_text("img", encoding="utf-8")

    step = _step(ActionType.ORGANIZE_BY_CATEGORY, tmp_path)
    preview = preview_tool_action(step)
    assert len(preview) == 2

    output = execute_tool_action(step)
    assert output["moved_count"] == 2
    assert (docs_dir / "note.txt").read_text(encoding="utf-8") == "existing"
    assert (docs_dir / "note_1.txt").read_text(encoding="utf-8") == "new note"
    assert (tmp_path / "Images" / "photo.png").exists()

    verification = verify_step_execution(step, output)
    assert verification.verified is True


def test_rename_with_prefix_and_verify(tmp_path: Path) -> None:
    """Verify rename_with_prefix renames files without double-prefixing."""
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "2026_b.txt").write_text("b", encoding="utf-8")

    step = _step(
        ActionType.RENAME_WITH_PREFIX, tmp_path, {"prefix": "2026_"}
    )
    preview = preview_tool_action(step)
    assert preview == ["Rename `a.txt` -> `2026_a.txt`"]

    output = execute_tool_action(step)
    assert output["renamed_count"] == 1
    assert (tmp_path / "2026_a.txt").exists()

    verification = verify_step_execution(step, output)
    assert verification.verified is True


def test_generate_report_and_verify(tmp_path: Path) -> None:
    """Verify generate_report creates organization_report.md on disk."""
    sub = tmp_path / "Documents"
    sub.mkdir()
    (sub / "report_source.pdf").write_text("pdf", encoding="utf-8")
    (tmp_path / "loose.txt").write_text("loose", encoding="utf-8")

    step = _step(ActionType.GENERATE_REPORT, tmp_path)
    preview = preview_tool_action(step)
    assert REPORT_FILENAME in preview[0]

    output = execute_tool_action(step)
    assert output["total_files"] == 2
    report_file = tmp_path / REPORT_FILENAME
    assert report_file.exists()
    assert "MaestrIQ Folder Organization Report" in report_file.read_text(
        encoding="utf-8"
    )

    verification = verify_step_execution(step, output)
    assert verification.verified is True


def test_verifier_failure_branches(tmp_path: Path) -> None:
    """Verify verifier detects missing folders, files, or empty reports."""
    missing_step = _step(ActionType.SCAN_DIRECTORY, tmp_path / "nope")
    res_missing = verify_step_execution(missing_step, {})
    assert res_missing.verified is False

    org_step = _step(ActionType.ORGANIZE_BY_CATEGORY, tmp_path)
    res_org_fail = verify_step_execution(
        org_step,
        {"moved_files": [{"destination": "Documents/ghost.pdf"}]},
    )
    assert res_org_fail.verified is False

    ren_step = _step(ActionType.RENAME_WITH_PREFIX, tmp_path)
    res_ren_fail = verify_step_execution(
        ren_step,
        {"renamed_files": [{"new_name": "ghost.txt"}]},
    )
    assert res_ren_fail.verified is False

    rep_step = _step(ActionType.GENERATE_REPORT, tmp_path)
    res_rep_fail = verify_step_execution(rep_step, {})
    assert res_rep_fail.verified is False


def test_tools_missing_dir_errors(tmp_path: Path) -> None:
    """Verify tools raise FileNotFoundError and preview handles missing path."""
    missing = tmp_path / "does_not_exist"
    step = _step(ActionType.ORGANIZE_BY_CATEGORY, missing)
    assert "does not exist yet" in preview_tool_action(step)[0]

    with pytest.raises(FileNotFoundError):
        organize_by_category(missing)
    with pytest.raises(FileNotFoundError):
        rename_with_prefix(missing)
    with pytest.raises(FileNotFoundError):
        generate_report(missing)
