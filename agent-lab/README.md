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
* **03-tool-calling**: OpenAI-compatible tool call protocol and dispatch loop.
