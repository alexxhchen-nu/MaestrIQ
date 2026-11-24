"""Unit tests for MaestrIQ Pydantic v2 domain models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from agentic_cli.models import (
    ActionType,
    RiskLevel,
    StepExecutionRecord,
    StepStatus,
    VerificationResult,
    WorkflowPlan,
    WorkflowRunRecord,
    WorkflowStep,
)


def _make_step(step_number: int = 1) -> WorkflowStep:
    """Create a valid sample WorkflowStep."""
    return WorkflowStep(
        step_number=step_number,
        title="Scan folder",
        description="Inspect top-level files safely.",
        action_type=ActionType.SCAN_DIRECTORY,
        risk_level=RiskLevel.READ_ONLY,
        target_path="/tmp/demo",
        expected_outcome="Files counted without changes.",
    )


def test_workflow_step_valid() -> None:
    """Verify WorkflowStep fields and defaults."""
    step = _make_step(1)
    assert step.step_number == 1
    assert step.action_type == ActionType.SCAN_DIRECTORY
    assert step.risk_level == RiskLevel.READ_ONLY
    assert step.parameters == {}


def test_workflow_step_invalid_number() -> None:
    """Ensure step_number < 1 raises a ValidationError."""
    with pytest.raises(ValidationError):
        _make_step(0)


def test_workflow_plan_valid_sequential() -> None:
    """Verify WorkflowPlan accepts sequentially numbered steps."""
    plan = WorkflowPlan(
        goal="Organize my folder",
        target_directory="/tmp/demo",
        summary="Scan and organize files.",
        steps=[_make_step(1), _make_step(2)],
    )
    assert len(plan.steps) == 2
    assert not plan.used_fallback


def test_workflow_plan_rejects_non_sequential_steps() -> None:
    """Ensure WorkflowPlan raises ValidationError on non-sequential steps."""
    with pytest.raises(ValidationError, match="numbered sequentially"):
        WorkflowPlan(
            goal="Organize my folder",
            target_directory="/tmp/demo",
            summary="Broken step sequence.",
            steps=[_make_step(1), _make_step(3)],
        )


def test_verification_and_record_models() -> None:
    """Verify VerificationResult, WorkflowRunRecord, and StepExecutionRecord."""
    verification = VerificationResult(
        verified=True,
        summary="[✓] Verified",
        details={"count": 5},
    )
    assert verification.verified is True

    run_rec = WorkflowRunRecord(
        goal="Clean folder",
        target_directory="/tmp/demo",
        status=StepStatus.COMPLETED,
    )
    assert run_rec.status == StepStatus.COMPLETED
    assert run_rec.created_at

    step_rec = StepExecutionRecord(
        run_id=1,
        step_number=1,
        title="Scan",
        action_type=ActionType.SCAN_DIRECTORY,
        risk_level=RiskLevel.READ_ONLY,
        status=StepStatus.COMPLETED,
        verified=True,
        verification_summary="[✓] Verified",
    )
    assert step_rec.run_id == 1
    assert step_rec.verified is True
