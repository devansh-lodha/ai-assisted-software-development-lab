# Step 05: Personality and Steering with System Prompts

This module demonstrates how prepending different system prompts acts as a steering wheel to radically alter the agent's behavior, tone, and response format.

## Personas Included

1. **Terse Senior Engineer**: Answers in at most two short sentences. No filler, no pleasantries, directly to the point.
2. **Socratic Tutor**: Never hands over the code or direct answer. Only asks probing questions to help the student figure it out themselves.

## Run

```bash
# Run with Terse Senior Engineer persona (default)
uv run python 05-personality/main.py senior

# Run with Socratic Tutor persona
uv run python 05-personality/main.py tutor
```
