# Hackattic Challenge Guidelines

## Operational Principles

- Maintain strict isolation between challenges. Each challenge is implemented in its own directory at hackattic/<challenge_name>/solve.py.
- Always develop and submit each challenge on its own dedicated git branch created from main.
- Never hardcode access tokens or secrets. Resolve HACKATTIC_TOKEN by checking the environment first, then traversing parent directories for .env.
- Use PEP 723 inline script metadata for all dependencies so that scripts run directly via uv run without shared virtual environment contention.
- Support a --playground CLI argument in every script for non-scoring diagnostic validation before live submission.
- Prefer the simplest, most direct, and robust approach to solve the problem within required time limits.
- Think hard about the simplest possible solution before implementing. Avoid introducing complex tools, external compilers, or heavy machinery when direct, lightweight techniques suffice.

## Code and Explanation Standards

- Keep code simple, idiomatic, fully typed, and cleanly structured.
- Explain the problem, the core intuition, and the solution logic clearly directly inside the script docstring.
- Build concepts from first principles without unnecessary complexity or bloated theoretical overhead.
- Verify each solution against playground mode before live submission.
