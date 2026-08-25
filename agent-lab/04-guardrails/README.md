# Step 04: Guardrails and Dangerous Tools

This module demonstrates safe tool execution with a human-in-the-loop guardrail before running potentially destructive operations (e.g. `delete_file`).

## Concepts

1. **Dangerous Tools**: Tools that alter file systems, execute arbitrary code, or mutate external state.
2. **Human-in-the-loop Confirmation**: The harness catches any call to a protected tool, displays the target operation/arguments to the user, and requires explicit confirmation (`y`/`yes`) before proceeding. If denied, the action is aborted cleanly and feedback is sent back to the model.

## Run

```bash
uv run python 04-guardrails/main.py
```
