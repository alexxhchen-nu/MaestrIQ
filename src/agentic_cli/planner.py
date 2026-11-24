"""AI and offline deterministic workflow planner for MaestrIQ."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import litellm

from agentic_cli.models import (
    ActionType,
    RiskLevel,
    WorkflowPlan,
    WorkflowStep,
)
from agentic_cli.tools import REPORT_FILENAME

SYSTEM_PROMPT = """You are MaestrIQ, an approachable workflow planner.
Convert the user's goal and target directory into a WorkflowPlan JSON object:
{
  "goal": "<user goal>",
  "target_directory": "<target directory>",
  "summary": "<friendly plain-English summary of the plan>",
  "steps": [
    {
      "step_number": 1,
      "title": "<short friendly title>",
      "description": "<plain-English description>",
      "action_type": "SCAN_DIRECTORY | ORGANIZE_BY_CATEGORY | ...",
      "risk_level": "READ_ONLY" | "WRITE_SAFE" | "DESTRUCTIVE",
      "target_path": "<target directory>",
      "parameters": {},
      "expected_outcome": "<plain-English expected result>"
    }
  ]
}
Return ONLY valid JSON without markdown fences."""


def _extract_prefix(goal: str) -> str:
    """Extract a requested filename prefix from a plain-English goal string."""
    match = re.search(
        r"prefix\s+['\"]?([A-Za-z0-9_-]+)['\"]?", goal, re.IGNORECASE
    )
    if match:
        prefix = match.group(1)
        if not prefix.endswith("_") and not prefix.endswith("-"):
            prefix = f"{prefix}_"
        return prefix
    return "organized_"


def build_fallback_plan(
    goal: str, target_directory: Path | str
) -> WorkflowPlan:
    """Build a deterministic, safe workflow plan without needing an API key."""
    target_str = str(Path(target_directory).resolve())
    goal_lower = goal.lower()

    steps: list[WorkflowStep] = [
        WorkflowStep(
            step_number=1,
            title="Inspect Folder Contents",
            description=(
                "Safely scan your folder to count files and see what "
                "categories are present."
            ),
            action_type=ActionType.SCAN_DIRECTORY,
            risk_level=RiskLevel.READ_ONLY,
            target_path=target_str,
            parameters={},
            expected_outcome=(
                "A complete list of top-level files and folders is gathered "
                "without changing anything."
            ),
        )
    ]

    wants_rename = "rename" in goal_lower or "prefix" in goal_lower
    wants_organize = (
        "organize" in goal_lower
        or "sort" in goal_lower
        or "clean" in goal_lower
        or "category" in goal_lower
        or not wants_rename
    )
    wants_report = (
        "report" in goal_lower
        or "summary" in goal_lower
        or wants_organize
    )

    next_num = 2
    if wants_rename:
        prefix = _extract_prefix(goal)
        steps.append(
            WorkflowStep(
                step_number=next_num,
                title=f"Add '{prefix}' Prefix to Files",
                description=(
                    f"Rename top-level files so they start with '{prefix}' "
                    "for consistent naming."
                ),
                action_type=ActionType.RENAME_WITH_PREFIX,
                risk_level=RiskLevel.WRITE_SAFE,
                target_path=target_str,
                parameters={"prefix": prefix},
                expected_outcome=(
                    f"Top-level files start with '{prefix}' without "
                    "overwriting existing files."
                ),
            )
        )
        next_num += 1

    if wants_organize:
        steps.append(
            WorkflowStep(
                step_number=next_num,
                title="Sort Files into Category Folders",
                description=(
                    "Group your files neatly into Documents, Images, "
                    "Archives, Data, and Other folders."
                ),
                action_type=ActionType.ORGANIZE_BY_CATEGORY,
                risk_level=RiskLevel.WRITE_SAFE,
                target_path=target_str,
                parameters={},
                expected_outcome=(
                    "Files are organized into tidy category folders with "
                    "automatic duplicate protection."
                ),
            )
        )
        next_num += 1

    if wants_report:
        steps.append(
            WorkflowStep(
                step_number=next_num,
                title="Write Summary Report",
                description=(
                    f"Save a readable checklist (`{REPORT_FILENAME}`) showing "
                    "where every file is stored."
                ),
                action_type=ActionType.GENERATE_REPORT,
                risk_level=RiskLevel.WRITE_SAFE,
                target_path=target_str,
                parameters={"report_name": REPORT_FILENAME},
                expected_outcome=(
                    f"A Markdown summary report `{REPORT_FILENAME}` is saved "
                    "in your folder."
                ),
            )
        )

    return WorkflowPlan(
        goal=goal,
        target_directory=target_str,
        summary=(
            "Inspect your folder safely, organize or rename your files with "
            "confirmation previews, and generate a clear summary report."
        ),
        steps=steps,
        used_fallback=True,
    )


class WorkflowPlanner:
    """Generates validated WorkflowPlans via LiteLLM or offline fallback."""

    def __init__(
        self,
        model: str = "gemini/gemini-2.5-flash",
        force_offline: bool = False,
    ) -> None:
        """Initialize the planner with model configuration."""
        self.model = model
        self.force_offline = force_offline

    def _has_api_key(self) -> bool:
        """Check whether an LLM API key is configured in the environment."""
        return any(
            bool(os.environ.get(key))
            for key in (
                "GEMINI_API_KEY",
                "GOOGLE_API_KEY",
                "OPENAI_API_KEY",
                "ANTHROPIC_API_KEY",
            )
        )

    def create_plan(
        self, goal: str, target_directory: Path | str
    ) -> WorkflowPlan:
        """Create a validated WorkflowPlan from a plain-English goal."""
        target_str = str(Path(target_directory).resolve())
        if self.force_offline or not self._has_api_key():
            return build_fallback_plan(goal, target_str)

        try:
            user_prompt = (
                f"Goal: {goal}\nTarget Directory: {target_str}\n"
                "Create a safe step-by-step WorkflowPlan JSON."
            )
            response = litellm.completion(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.1,
            )
            raw_content = (
                response["choices"][0]["message"]["content"] or ""
            ).strip()
            if raw_content.startswith("```"):
                raw_content = re.sub(
                    r"^```(?:json)?\s*|\s*```$", "", raw_content
                )
            payload = json.loads(raw_content)
            payload["used_fallback"] = False
            return WorkflowPlan.model_validate(payload)
        except Exception:
            return build_fallback_plan(goal, target_str)
