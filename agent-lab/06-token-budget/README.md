# Step 06: Token Usage Tracking and Context Budget Management

This module surfaces live token usage on every turn and enforces a maximum context budget to prevent memory explosion or exceeding model limits.

## Concepts

1. **Live Token Surfacing**: Reads `response.usage` on every turn, outputting prompt tokens, completion tokens, and a running cumulative total for the session.
2. **Context Budget / Rolling History**: Sets a ceiling (e.g. 1500 or 4000 tokens). When the cumulative usage or message payload size crosses the threshold, the harness automatically prunes older user/assistant messages while retaining the system prompt.

## Run

```bash
# Run with default budget (4000 tokens)
uv run python 06-token-budget/main.py

# Run with custom budget (e.g. 1000 tokens to test pruning quickly)
uv run python 06-token-budget/main.py 1000
```
