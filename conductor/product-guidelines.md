# Product Guidelines — MaestrIQ

## Voice & Tone
- **Friendly, Clear, and Jargon-Free**: Speak to non-technical users in plain, reassuring English. Avoid raw stack traces, cryptic errno codes, or developer jargon.
- **Transparent & Confidence-Building**: Always explain *what* will happen, *where* it will happen, and *how risky* it is before modifying files.

## Terminal UI & Visual Design
- **Rich Visual Terminal Panels**: Present a welcoming `MaestrIQ — Agentic Workflow Assistant` banner, clear bordered panels, and structured tables using `Rich`.
- **Progress Checklists & Verification Badges**: Show numbered step plans with status indicators and post-step verification badges (`[✓] Verified`).
- **Color-Coded Risk Badges**:
  - `READ_ONLY`: Green / low-risk indicator (auto-runs safely).
  - `WRITE_SAFE`: Yellow / medium-risk indicator (shows file preview panel before writing).
  - `DESTRUCTIVE`: Red / high-risk indicator (requires explicit user confirmation).

## Error Handling & Recovery
- **Plain-English Error Translation**: Translate technical exceptions (`FileNotFoundError`, `PermissionError`, `IsADirectoryError`, etc.) into friendly, actionable explanations via `translate_error_to_plain_english`.
- **Interactive Recovery Prompts**: When a step fails, offer the user clear recovery choices:
  - `Retry`: Try running the step again after fixing the issue.
  - `Skip`: Skip the failed step and continue with the remaining steps.
  - `Cancel`: Safely stop the workflow immediately.
