"""Pydantic v2 domain models for MaestrIQ workflow orchestration."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class RiskLevel(str, Enum):
    """Safety tier for a workflow step."""

    READ_ONLY = "READ_ONLY"
    WRITE_SAFE = "WRITE_SAFE"
    DESTRUCTIVE = "DESTRUCTIVE"


class ActionType(str, Enum):
    """Built-in safe file operations supported by MaestrIQ."""

    SCAN_DIRECTORY = "SCAN_DIRECTORY"
    ORGANIZE_BY_CATEGORY = "ORGANIZE_BY_CATEGORY"
    RENAME_WITH_PREFIX = "RENAME_WITH_PREFIX"
    GENERATE_REPORT = "GENERATE_REPORT"


class StepStatus(str, Enum):
    """Execution lifecycle state of a workflow step or run."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    SKIPPED = "SKIPPED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class WorkflowStep(BaseModel):
    """A single actionable step in a MaestrIQ workflow plan."""

    step_number: int = Field(..., ge=1)
    title: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    action_type: ActionType
    risk_level: RiskLevel
    target_path: str = Field(..., min_length=1)
    parameters: dict[str, Any] = Field(default_factory=dict)
    expected_outcome: str = Field(..., min_length=1)


class WorkflowPlan(BaseModel):
    """A structured multi-step workflow plan generated from a user goal."""

    goal: str = Field(..., min_length=1)
    target_directory: str = Field(..., min_length=1)
    summary: str = Field(..., min_length=1)
    steps: list[WorkflowStep] = Field(..., min_length=1)
    used_fallback: bool = False

    @field_validator("steps")
    @classmethod
    def validate_sequential_steps(
        cls, steps: list[WorkflowStep]
    ) -> list[WorkflowStep]:
        """Ensure steps are sequentially numbered starting at 1."""
        for index, step in enumerate(steps, start=1):
            if step.step_number != index:
                msg = (
                    f"Steps must be numbered sequentially starting at 1; "
                    f"expected {index}, got {step.step_number}."
                )
                raise ValueError(msg)
        return steps


class VerificationResult(BaseModel):
    """Result of independent post-step disk verification."""

    verified: bool
    summary: str
    details: dict[str, Any] = Field(default_factory=dict)


class WorkflowRunRecord(BaseModel):
    """Persistent record of an entire workflow execution."""

    id: int | None = None
    goal: str
    target_directory: str
    status: StepStatus
    used_fallback: bool = False
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    completed_at: str | None = None


class StepExecutionRecord(BaseModel):
    """Persistent record of a single workflow step execution."""

    id: int | None = None
    run_id: int
    step_number: int
    title: str
    action_type: ActionType
    risk_level: RiskLevel
    status: StepStatus
    verified: bool = False
    verification_summary: str = ""
    error_message: str | None = None
    executed_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
