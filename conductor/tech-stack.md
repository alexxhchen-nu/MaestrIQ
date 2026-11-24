# Tech Stack — MaestrIQ

## Core Runtime & Language
- **Language**: Python 3.12+
- **Package Name**: `agentic-cli` (CLI entrypoint: `agent = "agentic_cli.cli:app"`)

## Frameworks & Libraries
- **Data Validation & Schemas**: Pydantic v2 (`pydantic>=2.7.0`)
- **LLM & AI Planning**: Google GenAI / LiteLLM (`litellm>=1.40.0`) with deterministic zero-config offline fallback
- **CLI Framework**: Typer (`typer>=0.12.0`)
- **Terminal UI & Formatting**: Rich (`rich>=13.7.0`)
- **Interactive Prompts**: Questionary (`questionary>=2.0.1`)
- **Local Persistence**: SQLite (`sqlite3` standard library, default path `~/.agentic_platform/history.db`)

## Quality, Testing & Linting
- **Testing Framework**: Pytest (`pytest>=8.2.0`) with `pytest-cov>=5.0.0` (target >80% coverage, achieved 98%)
- **Linter & Formatter**: Ruff (`ruff>=0.4.0`), enforcing Google Python Style Guide conventions with `line-length = 80`
