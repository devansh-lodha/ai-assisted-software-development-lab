# Step 03: Function Calling and Tool Execution

Multi-turn chat loop with model-directed tool calling and execution.

## Available Tools

* `get_current_time(city)`: Resolves time using `zoneinfo` and `datetime`.
* `get_current_weather(city)`: Fetches weather data via `wttr.in`.

## Run

```bash
export OPENROUTER_API_KEY="sk-or-v1-..."

# Default free model
uv run python 03-tool-calling/main.py

# Custom model
uv run python 03-tool-calling/main.py nvidia/nemotron-3.5-lightning:free
```
