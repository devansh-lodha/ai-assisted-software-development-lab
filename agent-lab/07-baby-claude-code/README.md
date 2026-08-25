# Step 07: Baby Claude Code (Coding Agent with Tools & Guardrails)

A minimal coding agent harness featuring core software development capabilities:
- `read_file(path)`: Inspect source code and documentation.
- `write_file(path, content)`: Modify or create files (Guarded by human confirmation).
- `run_bash(command)`: Execute terminal commands (Guarded by human confirmation).

## Safety & Guardrails

Any modifying action (`write_file`, `run_bash`) pauses the autonomous loop and requests explicit human confirmation before executing on your system.

## Run

```bash
uv run python 07-baby-claude-code/main.py
```
