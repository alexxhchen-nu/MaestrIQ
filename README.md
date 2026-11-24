# MaestrIQ — Agentic Workflow & Automation Assistant

> **Orchestrate your everyday files and multi-step tasks with plain-English clarity, safety guardrails, and step-by-step confidence.**
>
> **用自然语言轻松编排日常文件与多步任务 —— 预览透明、安全护栏、步步验证。**

---

## English Guide (For Non-Technical Users)

### What is MaestrIQ?
**MaestrIQ** is a friendly desktop command-line assistant built for everyday people—not just programmers. Tell MaestrIQ what you want to do in plain English (for example, *"Clean up my Downloads folder and make a summary report"*), and it will:

1. **Build a Clear Checklist**: Turn your request into a numbered, plain-English step-by-step plan.
2. **Protect Your Files with Safety Tiers**:
   - **LOW RISK (`READ_ONLY`)**: Safely inspects folders automatically without changing anything.
   - **MEDIUM RISK (`WRITE_SAFE`)**: Pauses and shows you a preview of every file move or rename before asking for your approval.
   - **HIGH RISK (`DESTRUCTIVE`)**: Clearly warns you and always asks for explicit permission.
3. **Verify Every Step (`[✓] Verified`)**: Double-checks your hard drive after each step to confirm every file landed safely in the right place and never overwrites duplicates (automatically adding `_1`, `_2`, etc.).
4. **Work Online or Offline (Zero-Config)**: Works out-of-the-box without requiring any AI API keys using its built-in Smart Fallback Planner, or connects to Gemini / OpenAI / Anthropic via LiteLLM when an API key is set.

### Quick Start

#### 1. Install MaestrIQ
```bash
pip install -e ".[dev]"
```

#### 2. Try the Safe Interactive Demo
Not sure where to start? Run the built-in demo! It creates a sample folder (`./maestriq_demo_folder`) with 5 sample files and walks you through sorting them:
```bash
agent demo
```
*(Tip: Add `--yes` to watch it run automatically without pausing!)*

#### 3. Use the Guided Wizard
Prefer choosing from a simple menu?
```bash
agent wizard
```

#### 4. Run Any Goal in Plain English
```bash
agent run "Organize my files into categories and write a summary report" --path ./my_folder
```

#### 5. View Your Past Workflow History
Every workflow run is saved in a local audit log (`~/.agentic_platform/history.db`):
```bash
agent history
```

---

## 中文指南（零技术门槛用户指南）

### 什么是 MaestrIQ？
**MaestrIQ** 是一款专为非技术用户打造的智能文件整理与多步任务助手。您不需要记住复杂的命令，只需用日常语言说出目标，**MaestrIQ** 就会为您：

1. **生成清晰的分步清单**：把您的目标拆解成通俗易懂的步骤表格。
2. **三级安全护栏（Safety Guardrails）**：
   - **只读检查（`READ_ONLY`）**：仅查看文件夹内容，自动安全运行，绝不改动文件。
   - **安全写入（`WRITE_SAFE`）**：移动、重命名或生成报告前，先展示变更预览面板，经您确认后再执行（重复文件名自动添加 `_1` 后缀，绝不覆盖原文件）。
   - **高风险操作（`DESTRUCTIVE`）**：醒目红色提示，必须获得您的明确授权。
3. **步步核验（`[✓] Verified`）**：每一步执行完毕后自动检查磁盘，确保文件准确归档并生成 `organization_report.md` 汇总报告。
4. **免配置离线可用（Zero-Config Offline Mode）**：无需配置任何 API Key 即可开箱即用；配置 `GEMINI_API_KEY` 或 `OPENAI_API_KEY` 后可自动切换至大模型智能规划。

### 常用命令一览

| 命令 | 说明 |
| :--- | :--- |
| `agent` | 显示欢迎面板与快速入门命令提示 |
| `agent demo` | 自动创建包含 5 个示例文件的演示文件夹并体验完整分类整理流程 |
| `agent wizard` | 启动交互式向导菜单，一步步引导您选择任务和目标文件夹 |
| `agent run "整理文件并生成报告" --path ./folder` | 对指定文件夹执行自然语言任务（加 `--yes` 可自动确认安全写入步骤） |
| `agent history` | 查看本地 SQLite 数据库记录的历史执行记录与审计状态 |

---

## Architecture & Development (Conductor Spec-Driven Workflow)

MaestrIQ was designed and implemented using the **Conductor** Spec-Driven Development methodology:
- **Context & Specifications**: See [`conductor/index.md`](./conductor/index.md), [`conductor/product.md`](./conductor/product.md), [`conductor/product-guidelines.md`](./conductor/product-guidelines.md), and [`conductor/tech-stack.md`](./conductor/tech-stack.md).
- **Completed MVP Track**: [`conductor/tracks/mvp_core_platform_20261124/`](./conductor/tracks/mvp_core_platform_20261124/)
- **Run Tests & Linter**:
  ```bash
  CI=true pytest --cov=src/agentic_cli
  ruff check src tests
  ```
