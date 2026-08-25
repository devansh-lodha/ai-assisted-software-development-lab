# Week 03 AI Log

## Tool used

Oh My Pi harness with Gemini 3.7 Flash.

## Prompt given

There was no single prompt given. The implementation was developed iteratively during the workshop session conducted by Arnav, using his reference codebase and guided step-by-step instructions across the modules.

## What AI produced

It scaffolded the `agent-lab/` project and implemented the three lab modules (`01-llm-api-call`, `02-chat-history`, and `03-tool-calling`) along with the shared configuration in `common/`.

## What I changed manually

Created the `.env` file and added my `OPENROUTER_API_KEY`.

## How I verified it

I simply ran each module to verify that it worked:
1. Ran `uv sync` to install dependencies.
2. Ran `01-llm-api-call/main.py` to see direct API completion and token usage output.
3. Ran `02-chat-history/main.py` and had a short chat to check that conversation history was preserved across turns.
4. Ran `03-tool-calling/main.py` with queries asking for time and weather to check that the tools were triggered and executed properly.

## What I still do not understand

I used AI as a tutor to walk me through the entire `agent-lab` codebase in depth, explaining the client setup, multi-turn message retention, and the OpenAI tool calling / execution loop step-by-step, so I now understand everything.
