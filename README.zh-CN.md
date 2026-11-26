<p align="right">
  <a href="./README.md">English</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="MaestrIQ 紫色 textart.sh 风格 ASCII 艺术字首屏横幅与真实终端分步安全预览、磁盘核验界面展示。">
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
║   TEXTART.SH // 用自然语言轻松编排日常文件与多步任务 · 预览透明 · 步步核验  ║
╚══════════════════════════════════════════════════════════════════════════╝
```

</div>

**MaestrIQ** 是一款专为**非技术日常用户**打造的 Python 智能文件整理与多步任务编排命令行助手。您无需编写复杂的 Shell 脚本，只要用日常语言描述目标（例如：*“整理杂乱的文件夹并生成汇总报告”*），MaestrIQ 就会自动拆解为清晰的分步清单，在改动任何文件前先展示变更预览，并在每一步执行后自动核验磁盘结果。

---

### 运行 `agent demo` 时会发生什么？

在阅读原理之前，先看一次对包含 5 个杂乱文件的示例文件夹（`invoice_march.pdf`、`meeting_notes.txt`、`vacation_photo.jpg`、`budget_2026.csv`、`backup_bundle.zip`）的真实执行结果：

| 步骤 | 执行动作与安全等级 | 干跑变更预览 / 实际磁盘结果 | 步后独立磁盘核验 |
| :---: | :--- | :--- | :--- |
| **1** | **安全扫描文件夹内容**<br>`LOW RISK · READ_ONLY` | 自动清点顶层文件与子文件夹数量及类型，不改动任何文件。 | `[✓] Verified: Scanned 5 file(s) and 0 folder(s).` |
| **2** | **按类别归档至分类目录**<br>`MEDIUM RISK · WRITE_SAFE` | 暂停并预览移动路径（归入 `Documents/`、`Images/`、`Archives/`、`Data/`、`Other/`；遇同名文件自动加 `_1` 防覆盖）。 | `[✓] Verified: 5 file(s) safely sorted into category folders.` |
| **3** | **生成 Markdown 汇总报告**<br>`MEDIUM RISK · WRITE_SAFE` | 在文件夹内生成结构清晰的归档清单报告 `organization_report.md`。 | `[✓] Verified: Summary report organization_report.md saved to disk.` |

<p align="center">
  <img src="./assets/readme/section-why.svg" width="100%" alt="01 每一次触碰文件前，先给您清晰的变更预览">
</p>

传统命令行工具要么参数晦涩难懂，要么在后台静默移动或覆盖上百个文件。**MaestrIQ** 通过**混合三级安全护栏（Hybrid 3-Tier Safety Guardrails）**与零术语错误恢复，让每一次操作都安心可控：

<p align="center">
  <img src="./assets/readme/safety-tiers.svg" width="100%" alt="MaestrIQ 三级风险护栏对比：只读检查自动安全运行、安全写入先预览再确认并自动防覆盖、高风险操作强制人工授权。">
</p>

- **零静默覆盖（`_1` 同名防冲突保护）**：当目标分类目录中已存在同名文件（例如 `note.txt`）时，MaestrIQ 会自动将新移入的文件命名为 `note_1.txt`、`note_2.txt`，绝不覆盖您原有的任何文件。
- **零术语错误翻译与交互式恢复**：遇到文件夹不存在或权限受限时，[`translate_error_to_plain_english`](./src/agentic_cli/ui.py) 会将底层 Python 异常转化为温和易懂的提示，并提供 **`Retry`（重试）**、**`Skip`（跳过该步）** 或 **`Cancel`（安全取消）** 三种交互选择。

<p align="center">
  <img src="./assets/readme/section-method.svg" width="100%" alt="02 把日常语言转化为可预览、可核验的分步任务">
</p>

MaestrIQ 将**任务规划**、**干跑安全预览**、**防冲突工具执行**与**独立磁盘核验**解耦为四个确定性阶段：

<p align="center">
  <img src="./assets/readme/workflow.svg" width="100%" alt="MaestrIQ 四步闭环工作流：01 智能或离线规划、02 干跑安全预览、03 安全工具执行、04 磁盘核验与 SQLite 审计。">
</p>

1. **AI 大模型或免配置离线智能规划 ([`planner.py`](./src/agentic_cli/planner.py))**：无需配置任何 API Key 即可通过内置的 `build_fallback_plan` 开箱即用；当环境变量配置了 `GEMINI_API_KEY`、`GOOGLE_API_KEY`、`OPENAI_API_KEY` 或 `ANTHROPIC_API_KEY` 时，自动通过 `litellm` 调用大模型生成 JSON 计划，并由 Pydantic v2 ([`models.py`](./src/agentic_cli/models.py)) 强制校验步骤连续性。
2. **干跑变更预览 ([`ui.py`](./src/agentic_cli/ui.py) & [`tools.py`](./src/agentic_cli/tools.py))**：在真正修改磁盘前，`preview_tool_action` 会计算出每一个文件的移动或重命名路径，并在 Rich 终端面板中清晰列出。
3. **内置安全文件工具集 ([`tools.py`](./src/agentic_cli/tools.py))**：
   - `scan_directory`：安全扫描顶层文件与目录结构。
   - `organize_by_category`：按扩展名自动归档至 `Documents/`、`Images/`、`Archives/`、`Data/` 与 `Other/`。
   - `rename_with_prefix`：批量添加统一前缀（如 `2026_`），自动跳过已带该前缀的文件。
   - `generate_report`：生成包含所有分类目录与文件清单的 `organization_report.md` 报告。
4. **独立磁盘核验与 SQLite 审计日志 ([`verifier.py`](./src/agentic_cli/verifier.py) & [`storage.py`](./src/agentic_cli/storage.py))**：每一步执行完毕后，`verify_step_execution` 会独立检查磁盘文件是否真实就位并输出 `[✓] Verified`，同时将完整执行记录保存在本地 `~/.agentic_platform/history.db`。

<p align="center">
  <img src="./assets/readme/section-use.svg" width="100%" alt="03 一条命令开启安全沙盒演示，零门槛即装即用">
</p>

### 1. 安装 MaestrIQ (Python 3.12+)

```bash
git clone https://github.com/alexxhchen-nu/MaestrIQ.git
cd MaestrIQ
pip install -e ".[dev]"
```

### 2. 30 秒快速体验

```bash
# 1. 运行内置安全沙盒演示（自动创建包含 5 个示例文件的 ./maestriq_demo_folder）
agent demo

# 2. 自动确认演示中的所有安全写入步骤（无需手动按键暂停）
agent demo --yes

# 3. 启动交互式引导向导（通过菜单轻松选择常用任务与目标文件夹）
agent wizard

# 4. 用自然语言对指定文件夹执行任务（离线或配置 API Key 均可运行）
agent run "Organize my files into categories and write a summary report" --path ./my_folder

# 5. 批量为文件添加自定义前缀并生成汇总报告
agent run "Rename files with prefix 2026_ and generate a report" --path ./my_folder

# 6. 查看本地 SQLite 数据库中的历史工作流执行审计记录
agent history --limit 10
```

### 3. CLI 命令速查表

| 命令 | 功能说明 | 常用参数 |
| :--- | :--- | :--- |
| `agent` | 显示 MaestrIQ 欢迎面板与快速上手命令提示 | — |
| `agent demo` | 自动创建包含 5 个示例文件的沙盒文件夹并演示分类整理全流程 | `--path / -p`, `--yes / -y` |
| `agent wizard` | 启动交互式菜单向导，一步步引导非技术用户选择任务和文件夹 | — |
| `agent run "<goal>"` | 将自然语言目标转化为经过预览和磁盘核验的分步工作流 | `--path / -p`, `--yes / -y`, `--offline` |
| `agent history` | 查看保存在 `~/.agentic_platform/history.db` 中的历史运行记录 | `--limit / -n` |

---

### 项目架构与质量验证（Conductor 规范驱动开发）

MaestrIQ 全程采用 **Conductor** 规范驱动开发（Spec-Driven Development）工作流构建与验收：

- **Conductor 规范文档**：[`conductor/index.md`](./conductor/index.md) · [`conductor/product.md`](./conductor/product.md) · [`conductor/product-guidelines.md`](./conductor/product-guidelines.md) · [`conductor/tech-stack.md`](./conductor/tech-stack.md) · [`conductor/tracks/mvp_core_platform_20261124/`](./conductor/tracks/mvp_core_platform_20261124/)
- **自动化测试与代码规范检查（35 项测试 100% 通过 · 98% 覆盖率 · Ruff 80 字符严格规范）**：

```bash
CI=true pytest --cov=src/agentic_cli
ruff check src tests
```

---

<p align="center">
  <a href="https://github.com/oil-oil/beautify-github-readme"><img src="./assets/readme/made-with-beautify.svg" width="300" alt="README made with beautify-github-readme"></a>
</p>
