# Class 12 AI Log - The Elevator

## What I built or worked on today

I worked on the elevator bank simulator, safety rule checker, and a simple web visualizer.
- Simulation engine handling elevator movement and door timings.
- Dispatch logic picking which lift answers each call.
- Rule checker to inspect output logs against safety rules.
- Test scenarios and sample bad logs to make sure the checker catches broken lifts.

## Tool used

Pi harness with Gemini 3.8 Flash

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

I used AI as both tutor and typist: to understand the concepts and to write the implementation for the elevator simulator.

## What I wrote / figured out myself

- Asked the AI to keep the codebase modular, keeping the engine, dispatcher, and checker separate.
- Came up with edge cases to test, like door overrides and opposite-direction calls.
- Suggested checking direction changes using floor position differences so initial departures are caught properly.

## How I verified it works

Ran the tests across all scenarios and bad logs, and checked the visualizer locally in the browser.

## What I still don't understand

I understand the overall flow for now, but there are probably subtle edge cases I haven't thought of yet.
