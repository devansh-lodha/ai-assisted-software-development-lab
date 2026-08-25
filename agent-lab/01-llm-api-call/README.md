# Step 01: Direct LLM API Call

Direct API call to OpenRouter LLM endpoint with token usage inspection.

## Run

```bash
export OPENROUTER_API_KEY="sk-or-v1-..."

# Default prompt and model
uv run python 01-llm-api-call/main.py

# Custom prompt
uv run python 01-llm-api-call/main.py "Explain quicksort in two sentences."

# Custom prompt and model
uv run python 01-llm-api-call/main.py "What is recursion?" nvidia/nemotron-3.5-lightning:free
```
