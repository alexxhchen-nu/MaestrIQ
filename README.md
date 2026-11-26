<p align="right">
  <strong>English</strong> · <a href="./README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <img src="./assets/readme/en/hero.svg" width="100%" alt="MaestrIQ purple textart.sh ASCII heading banner and live CLI terminal workflow proof showing risk-tiered file organization and disk verification.">
</p>

<div align="center">

```text
╔══════════════════════════════════════════════════════════════════════════╗
║   ███╗   ███╗ █████╗ ███████╗███████╗████████╗██████╗ ██╗ ██████╗        ║
║   ████╗ ████║██╔══██╗██╔════╝██╔════╝╚══██╔══╝██╔══██╗██║██╔═══██╗       ║
║   ██╔████╔██║███████║█████╗  ███████╗   ██║   ██████╔╝██║██║   ██║       ║
║   ██║╚██╔╝██║██╔══██║██╔══╝  ╚════██║   ██║   ██╔══██╗██║██║▄▄ ██║       ║
║   ██║ ╚═╝ ██║██║  ██║███████╗███████║   ██║   ██║  ██║██║╚██████╔╝       ║
║   ╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝ ╚══▀▀═╝        ║
║   TEXTART.SH // PLAIN-ENGLISH FILE & TASK ORCHESTRATION WITH GUARDRAILS  ║
╚══════════════════════════════════════════════════════════════════════════╝
```

</div>

**MaestrIQ** is an approachable Python CLI assistant built for **everyday, non-technical users**—not just programmers. Describe what you want to do with a folder in plain English (for example, *"Organize my messy Downloads folder and write a summary report"*), and MaestrIQ turns your request into a numbered checklist, previews every file change before touching disk, and verifies every step after execution.

---

### What Happens When You Run `agent demo`

Before reading about how it works, here is a real run on a sample messy folder containing 5 files (`invoice_march.pdf`, `meeting_notes.txt`, `vacation_photo.jpg`, `budget_2026.csv`, `backup_bundle.zip`):

| Step | Action & Safety Tier | Dry-Run Preview / Disk Result | Post-Step Verification |
| :---: | :--- | :--- | :--- |
| **1** | **Inspect Folder Contents**<br>`LOW RISK · READ_ONLY` | Automatically scans top-level files and folders without modifying anything. | `[✓] Verified: Scanned 5 file(s) and 0 folder(s).` |
| **2** | **Sort Files into Category Folders**<br>`MEDIUM RISK · WRITE_SAFE` | Pauses to preview moves into `Documents/`, `Images/`, `Archives/`, `Data/`, and `Other/` (auto-appends `_1` if a filename already exists). | `[✓] Verified: 5 file(s) safely sorted into category folders.` |
| **3** | **Write Summary Report**<br>`MEDIUM RISK · WRITE_SAFE` | Generates a human-readable Markdown checklist (`organization_report.md`) inside the folder. | `[✓] Verified: Summary report organization_report.md saved to disk.` |

<p align="center">
  <img src="./assets/readme/en/section-why.svg" width="100%" alt="01 See every change before it touches your files">
</p>

Most command-line scripts either demand arcane flags or modify hundreds of files silently in the background. **MaestrIQ** replaces guesswork with a **Hybrid 3-Tier Safety Model** and plain-English error recovery:

<p align="center">
  <img src="./assets/readme/en/safety-tiers.svg" width="100%" alt="Comparison of MaestrIQ's three safety tiers: LOW READ_ONLY auto-runs safely, MEDIUM WRITE_SAFE previews and confirms with _1 collision protection, and HIGH DESTRUCTIVE always requires explicit manual approval.">
</p>

- **Zero Silent Overwrites**: Whenever a target folder already contains a file with the same name (such as `note.txt`), MaestrIQ automatically renames the incoming file to `note_1.txt`, `note_2.txt`, etc.
- **Plain-English Error Recovery**: If a folder is missing or locked by another application, MaestrIQ translates raw Python exceptions (`FileNotFoundError`, `PermissionError`, `NotADirectoryError`) into friendly guidance and lets you interactively choose **`Retry`**, **`Skip`**, or **`Cancel`**.

<p align="center">
  <img src="./assets/readme/en/section-method.svg" width="100%" alt="02 How MaestrIQ turns plain English into verified actions">
</p>

MaestrIQ separates **planning**, **dry-run previewing**, **tool execution**, and **independent disk verification** into four deterministic stages:

<p align="center">
  <img src="./assets/readme/en/workflow.svg" width="100%" alt="MaestrIQ four-stage pipeline: 01 Plan with LiteLLM or Zero-Config Offline Fallback, 02 Preview changes and risk badges, 03 Execute collision-safe file tools, and 04 Verify on disk and log to SQLite.">
</p>

1. **AI or Zero-Config Offline Planning ([`planner.py`](./src/agentic_cli/planner.py))**: Works out-of-the-box with zero API keys using its deterministic `build_fallback_plan`, or connects to Gemini / OpenAI / Anthropic via `litellm` when `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY` is set. Every plan is validated by strict Pydantic v2 schemas ([`models.py`](./src/agentic_cli/models.py)).
2. **Dry-Run Safety Previews ([`ui.py`](./src/agentic_cli/ui.py) & [`tools.py`](./src/agentic_cli/tools.py))**: `preview_tool_action` computes the exact file moves or renames and displays them in a bordered Rich terminal panel before executing.
3. **Built-In Safe File Tools ([`tools.py`](./src/agentic_cli/tools.py))**:
   - `scan_directory`: Count top-level files, folders, and category breakdowns.
   - `organize_by_category`: Sort files into `Documents/`, `Images/`, `Archives/`, `Data/`, and `Other/`.
   - `rename_with_prefix`: Add a clean prefix (e.g. `2026_`) without double-prefixing existing files.
   - `generate_report`: Write a Markdown inventory (`organization_report.md`) of every folder and file.
4. **Independent Disk Verifier & SQLite Audit Log ([`verifier.py`](./src/agentic_cli/verifier.py) & [`storage.py`](./src/agentic_cli/storage.py))**: `verify_step_execution` inspects the filesystem after every tool call to confirm expected files exist on disk, then logs the run and step records to `~/.agentic_platform/history.db`.

<p align="center">
  <img src="./assets/readme/en/section-use.svg" width="100%" alt="03 Try the safe interactive demo in one command">
</p>

### 1. Install MaestrIQ (Python 3.12+)

```bash
git clone https://github.com/alexxhchen-nu/MaestrIQ.git
cd MaestrIQ
pip install -e ".[dev]"
```

### 2. Run Your First Workflow

```bash
# 1. Try the built-in sandbox demo (creates ./maestriq_demo_folder with 5 sample files)
agent demo

# 2. Or auto-approve safe write steps in the demo without interactive prompts
agent demo --yes

# 3. Launch the interactive menu-driven wizard for non-technical users
agent wizard

# 4. Run any plain-English goal on a folder (works offline or with an LLM API key)
agent run "Organize my files into categories and write a summary report" --path ./my_folder

# 5. Rename files with a custom prefix and generate a report
agent run "Rename files with prefix 2026_ and generate a report" --path ./my_folder

# 6. Inspect your local SQLite workflow audit history
agent history --limit 10
```

### 3. CLI Command Reference

| Command | Description | Key Options |
| :--- | :--- | :--- |
| `agent` | Display the welcome banner and quick-start command cheatsheet | — |
| `agent demo` | Create a sample messy folder with 5 files and organize it safely | `--path / -p`, `--yes / -y` |
| `agent wizard` | Interactive guided menu for choosing common tasks and folders | — |
| `agent run "<goal>"` | Turn a plain-English goal into a verified step-by-step workflow | `--path / -p`, `--yes / -y`, `--offline` |
| `agent history` | Display recent workflow runs stored in `~/.agentic_platform/history.db` | `--limit / -n` |

---

### Project Structure & Verification (Conductor Spec-Driven Development)

MaestrIQ is built and verified with the **Conductor** Spec-Driven Development workflow:

- **Conductor Specifications**: [`conductor/index.md`](./conductor/index.md) · [`conductor/product.md`](./conductor/product.md) · [`conductor/product-guidelines.md`](./conductor/product-guidelines.md) · [`conductor/tech-stack.md`](./conductor/tech-stack.md) · [`conductor/tracks/mvp_core_platform_20261124/`](./conductor/tracks/mvp_core_platform_20261124/)
- **Quality Suite (35 Unit & Integration Tests · 98% Coverage · Ruff 80-Char Style Check)**:

```bash
CI=true pytest --cov=src/agentic_cli
ruff check src tests
```

---

<p align="center">
  <a href="https://github.com/oil-oil/beautify-github-readme"><img src="./assets/readme/made-with-beautify.svg" width="300" alt="README made with beautify-github-readme"></a>
</p>
