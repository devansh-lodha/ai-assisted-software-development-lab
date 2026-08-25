# Step 02: Multi-Turn Chat with History

Multi-turn interactive chat loop maintaining client-side conversation history.

## Run

```bash
export OPENROUTER_API_KEY="sk-or-v1-..."

# Default free model
uv run python 02-chat-history/main.py

# Custom model
uv run python 02-chat-history/main.py nvidia/nemotron-3.5-lightning:free
```
