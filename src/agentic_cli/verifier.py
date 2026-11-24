"""Post-step disk verification for MaestrIQ workflow steps."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from agentic_cli.models import ActionType, VerificationResult, WorkflowStep
from agentic_cli.tools import REPORT_FILENAME


def verify_step_execution(
    step: WorkflowStep, execution_output: dict[str, Any]
) -> VerificationResult:
    """Verify on disk that a workflow step produced its expected outcome."""
    root = Path(step.target_path)
    if not root.exists():
        return VerificationResult(
            verified=False,
            summary=f"Target folder `{root}` could not be found on disk.",
            details={"target_path": str(root)},
        )

    if step.action_type == ActionType.SCAN_DIRECTORY:
        file_count = int(execution_output.get("file_count", 0))
        folder_count = int(execution_output.get("folder_count", 0))
        return VerificationResult(
            verified=True,
            summary=(
                f"[✓] Verified: Scanned {file_count} file(s) and "
                f"{folder_count} folder(s)."
            ),
            details=execution_output,
        )

    if step.action_type == ActionType.ORGANIZE_BY_CATEGORY:
        moved_files = execution_output.get("moved_files", [])
        missing: list[str] = []
        for item in moved_files:
            dest_rel = item.get("destination", "")
            if not (root / dest_rel).exists():
                missing.append(dest_rel)
        if missing:
            return VerificationResult(
                verified=False,
                summary=(
                    f"Verification failed: {len(missing)} organized file(s) "
                    "were not found at their destination."
                ),
                details={"missing": missing},
            )
        return VerificationResult(
            verified=True,
            summary=(
                f"[✓] Verified: {len(moved_files)} file(s) safely sorted into "
                "category folders."
            ),
            details={"moved_count": len(moved_files)},
        )

    if step.action_type == ActionType.RENAME_WITH_PREFIX:
        renamed_files = execution_output.get("renamed_files", [])
        missing = [
            item["new_name"]
            for item in renamed_files
            if not (root / item["new_name"]).exists()
        ]
        if missing:
            return VerificationResult(
                verified=False,
                summary=(
                    f"Verification failed: {len(missing)} renamed file(s) "
                    "were not found on disk."
                ),
                details={"missing": missing},
            )
        return VerificationResult(
            verified=True,
            summary=(
                f"[✓] Verified: {len(renamed_files)} file(s) renamed with "
                f"prefix '{execution_output.get('prefix', '')}'."
            ),
            details={"renamed_count": len(renamed_files)},
        )

    if step.action_type == ActionType.GENERATE_REPORT:
        report_name = str(
            step.parameters.get("report_name", REPORT_FILENAME)
        )
        report_path = root / report_name
        if not report_path.is_file() or report_path.stat().st_size == 0:
            return VerificationResult(
                verified=False,
                summary=f"Verification failed: Report `{report_name}` is empty "
                "or missing.",
                details={"report_path": str(report_path)},
            )
        return VerificationResult(
            verified=True,
            summary=(
                f"[✓] Verified: Summary report `{report_name}` saved to disk."
            ),
            details={"report_path": str(report_path)},
        )

    return VerificationResult(
        verified=False,
        summary=f"Unknown action type: {step.action_type}",
        details={},
    )
