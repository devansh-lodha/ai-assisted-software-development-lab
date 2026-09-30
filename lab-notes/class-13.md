# Class 13 AI Log - Change Someone Else's Lift

## What I built or worked on today

I worked on adding destination dispatch to another team's lift, reviewed teammate changes, and found three bugs in their baseline.
- Handled destination dispatch inputs and logged the assignment event without turning on button lights.
- Updated their lift logic so assigned lifts handle private pickups and deliveries.
- Added test scenarios and a bad log test for destination dispatch.
- Tested their original code, found 3 confirmed bugs breaking rules 4, 5, and 6, and filed issues for the bonus.

## Tool used

Pi harness with Gemini 3.8 Flash

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

I used AI as both tutor and typist: to understand the concepts and to write the implementation for destination dispatch.

## What I wrote / figured out myself

- Asked the AI to integrate destination calls into their existing SCAN setup without breaking existing logic.
- Realized the rule checker would flag unlit destination stops as invalid, so had the AI update it to recognize assignments.
- Tested their frozen code with edge-case scenarios to pinpoint the exact inputs that trigger the 3 rule breaks.

## How I verified it works

Ran their test runner on the updated code to make sure all scenarios pass cleanly and all bad logs are caught.

## What I still don't understand

I understand how the destination calls work here for now, but there are probably edge cases I haven't run into yet when traffic gets really chaotic.
