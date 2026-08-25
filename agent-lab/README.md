# Agent Lab

IITGN AI Agent Harness Lab exercises using uv.

## Structure

```
agent-lab/
  .env.example
  common/
  01-llm-api-call/
  02-chat-history/
  03-tool-calling/
  04-guardrails/
  05-personality/
  06-token-budget/
  07-baby-claude-code/
```

## Setup

1. Copy `.env.example` to `.env` and set your OpenRouter API key:
   ```bash
   cp agent-lab/.env.example agent-lab/.env
   # Open agent-lab/.env and set OPENROUTER_API_KEY=sk-or-v1-...
   ```
   *(Alternatively, export `OPENROUTER_API_KEY` directly in your shell environment)*

2. Sync dependencies:
   ```bash
   cd agent-lab
   uv sync
   ```

## Modules

* **01-llm-api-call**: Single direct API call and token statistics inspection.
* **02-chat-history**: Multi-turn conversational loop with message history retention.
* **03-tool-calling**: OpenAI-compatible tool call protocol and dispatch loop (`get_current_time`, `get_time_in`, `get_current_weather`, `roll_dice`, `calculator`).
* **04-guardrails**: Dangerous tool safety guardrail (`delete_file`, `list_files`) with human-in-the-loop confirmation.
* **05-personality**: System prompt steering comparing a Terse Senior Engineer vs. Socratic Tutor on identical questions.
* **06-token-budget**: Live turn-by-turn token inspection and automatic context pruning when crossing budget limits.
* **07-baby-claude-code**: Autonomous coding agent with `read_file`, `write_file`, and `run_bash` protected by confirmation guardrails.
