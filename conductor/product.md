# Product Definition — MaestrIQ (Agentic Workflow & Automation Platform)

## Vision & Overview
**MaestrIQ** (*Agentic Workflow & Automation Platform*) is an approachable Python CLI filing and automation assistant designed specifically for **non-technical users**. It empowers everyday users to orchestrate files and multi-step tasks using plain English—with transparent previews, safety guardrails, and step-by-step verification.

## Target Users
- **Non-Technical Everyday Users**: People who want to clean up messy folders, organize documents/images/archives, rename batches of files, or generate tidy summary reports without learning complex shell scripts or risking accidental file loss.
- **Knowledge Workers & Creators**: Users seeking a reliable, explainable assistant that turns a plain-English goal into a clear checklist and asks before touching important files.

## Core Capabilities
1. **Multi-Step Task Orchestration & Planning**:
   - Converts natural-language goals into a structured, sequential `WorkflowPlan` with human-readable descriptions, action types, and risk levels.
2. **Hybrid Risk-Tiered Safety Guardrails**:
   - `READ_ONLY`: Automatically runs safe inspection and analysis steps without interrupting the user.
   - `WRITE_SAFE`: Pauses to display a plain-English preview of proposed file moves, renames, or report creations and asks for confirmation (unless `--yes` is explicitly passed).
   - `DESTRUCTIVE`: Always highlights high-risk operations with clear warnings and requires explicit user confirmation.
3. **Post-Step Verification (`[✓] Verified`)**:
   - After every action, an independent disk verifier inspects the filesystem to confirm the expected outcome actually occurred (e.g., files moved to target category folders, report written to disk).
4. **Zero-Config Offline Fallback Mode**:
   - Works out-of-the-box without requiring API keys via a deterministic local planner (`build_fallback_plan`), while seamlessly supporting live LLM planning via LiteLLM / Google GenAI when configured.
5. **Local Audit & Run History**:
   - Persists every workflow run and step execution in a local SQLite database (`~/.agentic_platform/history.db`) for full transparency and auditability.
