"""Built-in safe local file tools for MaestrIQ workflow steps."""

from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agentic_cli.models import ActionType, WorkflowStep

CATEGORY_MAP: dict[str, set[str]] = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt"},
    "Images": {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp"},
    "Archives": {".zip", ".tar", ".gz", ".tgz", ".rar", ".7z"},
    "Data": {".csv", ".json", ".xlsx", ".xls", ".xml", ".yaml", ".yml"},
}

REPORT_FILENAME = "organization_report.md"


def classify_extension(ext: str) -> str:
    """Return the human-readable category folder for a file extension."""
    normalized = ext.lower()
    for category, extensions in CATEGORY_MAP.items():
        if normalized in extensions:
            return category
    return "Other"


def _resolve_collision(destination: Path) -> Path:
    """Return a non-colliding path by appending _1, _2, etc. if needed."""
    if not destination.exists():
        return destination
    stem = destination.stem
    suffix = destination.suffix
    parent = destination.parent
    counter = 1
    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def scan_directory(target_dir: Path | str) -> dict[str, Any]:
    """Inspect top-level files and folders in target_dir without changes."""
    root = Path(target_dir)
    if not root.exists():
        msg = f"Target directory does not exist: {root}"
        raise FileNotFoundError(msg)
    if not root.is_dir():
        msg = f"Target path is not a directory: {root}"
        raise NotADirectoryError(msg)

    files: list[str] = []
    folders: list[str] = []
    category_counts: dict[str, int] = {}

    for entry in sorted(root.iterdir(), key=lambda p: p.name):
        if entry.name.startswith("."):
            continue
        if entry.is_dir():
            folders.append(entry.name)
        elif entry.is_file():
            files.append(entry.name)
            cat = classify_extension(entry.suffix)
            category_counts[cat] = category_counts.get(cat, 0) + 1

    return {
        "file_count": len(files),
        "folder_count": len(folders),
        "files": files,
        "folders": folders,
        "category_counts": category_counts,
    }


def organize_by_category(target_dir: Path | str) -> dict[str, Any]:
    """Move top-level files into Documents, Images, Archives, Data, or Other."""
    root = Path(target_dir)
    if not root.exists():
        msg = f"Target directory does not exist: {root}"
        raise FileNotFoundError(msg)

    moved: list[dict[str, str]] = []
    for entry in sorted(root.iterdir(), key=lambda p: p.name):
        if (
            entry.name.startswith(".")
            or entry.is_dir()
            or entry.name == REPORT_FILENAME
        ):
            continue
        category = classify_extension(entry.suffix)
        category_dir = root / category
        category_dir.mkdir(parents=True, exist_ok=True)
        dest = _resolve_collision(category_dir / entry.name)
        shutil.move(str(entry), str(dest))
        moved.append(
            {
                "source": entry.name,
                "destination": f"{category}/{dest.name}",
                "category": category,
            }
        )

    return {"moved_count": len(moved), "moved_files": moved}


def rename_with_prefix(
    target_dir: Path | str, prefix: str = "organized_"
) -> dict[str, Any]:
    """Add a consistent prefix to top-level files that do not yet have it."""
    root = Path(target_dir)
    if not root.exists():
        msg = f"Target directory does not exist: {root}"
        raise FileNotFoundError(msg)

    clean_prefix = prefix.strip() or "organized_"
    renamed: list[dict[str, str]] = []

    for entry in sorted(root.iterdir(), key=lambda p: p.name):
        if (
            entry.name.startswith(".")
            or entry.is_dir()
            or entry.name == REPORT_FILENAME
            or entry.name.startswith(clean_prefix)
        ):
            continue
        dest = _resolve_collision(root / f"{clean_prefix}{entry.name}")
        entry.rename(dest)
        renamed.append({"old_name": entry.name, "new_name": dest.name})

    return {
        "prefix": clean_prefix,
        "renamed_count": len(renamed),
        "renamed_files": renamed,
    }


def generate_report(
    target_dir: Path | str, report_name: str = REPORT_FILENAME
) -> dict[str, Any]:
    """Write a plain-English Markdown summary report of the directory."""
    root = Path(target_dir)
    if not root.exists():
        msg = f"Target directory does not exist: {root}"
        raise FileNotFoundError(msg)

    report_path = root / report_name
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    lines = [
        "# MaestrIQ Folder Organization Report",
        "",
        f"- **Folder**: `{root}`",
        f"- **Generated At**: {timestamp}",
        "",
        "## Contents Overview",
    ]

    total_files = 0
    for entry in sorted(root.iterdir(), key=lambda p: p.name):
        if entry.name.startswith("."):
            continue
        if entry.is_dir():
            subfiles = [
                f.name
                for f in sorted(entry.iterdir(), key=lambda p: p.name)
                if f.is_file() and not f.name.startswith(".")
            ]
            total_files += len(subfiles)
            lines.append(f"- **{entry.name}/** ({len(subfiles)} files)")
            for sf in subfiles:
                lines.append(f"  - `{sf}`")
        elif entry.is_file() and entry.name != report_name:
            total_files += 1
            lines.append(f"- `{entry.name}`")

    lines.extend(["", f"**Total Tracked Files**: {total_files}", ""])
    report_path.write_text("\n".join(lines), encoding="utf-8")

    return {
        "report_path": str(report_path),
        "total_files": total_files,
    }


def preview_tool_action(step: WorkflowStep) -> list[str]:
    """Generate a plain-English dry-run preview of what a step will change."""
    root = Path(step.target_path)
    if not root.exists():
        return [f"Folder `{root}` does not exist yet."]

    if step.action_type == ActionType.SCAN_DIRECTORY:
        return [f"Inspect files in `{root}` (no files will be changed)."]

    if step.action_type == ActionType.ORGANIZE_BY_CATEGORY:
        previews: list[str] = []
        for entry in sorted(root.iterdir(), key=lambda p: p.name):
            if (
                entry.name.startswith(".")
                or entry.is_dir()
                or entry.name == REPORT_FILENAME
            ):
                continue
            category = classify_extension(entry.suffix)
            previews.append(
                f"Move `{entry.name}` -> `{category}/{entry.name}`"
            )
        return previews or ["No top-level files need to be moved."]

    if step.action_type == ActionType.RENAME_WITH_PREFIX:
        prefix = str(step.parameters.get("prefix", "organized_"))
        previews = []
        for entry in sorted(root.iterdir(), key=lambda p: p.name):
            if (
                entry.name.startswith(".")
                or entry.is_dir()
                or entry.name == REPORT_FILENAME
                or entry.name.startswith(prefix)
            ):
                continue
            previews.append(
                f"Rename `{entry.name}` -> `{prefix}{entry.name}`"
            )
        return previews or ["No top-level files need to be renamed."]

    if step.action_type == ActionType.GENERATE_REPORT:
        report_name = str(
            step.parameters.get("report_name", REPORT_FILENAME)
        )
        return [
            f"Create or update summary report `{root / report_name}`."
        ]

    return [f"Execute {step.action_type.value} on `{root}`."]


def execute_tool_action(step: WorkflowStep) -> dict[str, Any]:
    """Dispatch and execute the built-in tool for a WorkflowStep."""
    target = Path(step.target_path)
    if step.action_type == ActionType.SCAN_DIRECTORY:
        return scan_directory(target)
    if step.action_type == ActionType.ORGANIZE_BY_CATEGORY:
        return organize_by_category(target)
    if step.action_type == ActionType.RENAME_WITH_PREFIX:
        prefix = str(step.parameters.get("prefix", "organized_"))
        return rename_with_prefix(target, prefix=prefix)
    if step.action_type == ActionType.GENERATE_REPORT:
        report_name = str(
            step.parameters.get("report_name", REPORT_FILENAME)
        )
        return generate_report(target, report_name=report_name)
    msg = f"Unsupported action type: {step.action_type}"
    raise ValueError(msg)
