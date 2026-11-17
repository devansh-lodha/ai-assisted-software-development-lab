# Class 21 AI Log - Ship it, then make it better

## What I built or worked on today

I worked through our first code review and fixed all eight issues in one pull request.
- Code-review issues I worked on: #9 to #16, including both [High] ones: #9 (an upcoming sesh could be joined, and arrival confirmed, before the host checked in) and #10 (the 5-try arrival code limit reset when you left and rejoined).
- What I did: my pull request [#17 fix: address the Nov 9 code review (#9 to #16)](https://github.com/devansh-lodha/cs437-saab-hack/pull/17), reviewed by Anurag and merged on 10 Nov. Each fix comes with a new test, and SPEC.md gained S36 to S43. Anup confirmed in the InsIIT chat that SeshX had closed all its review issues.
- Level 1 was already done: I had posted our live link, https://seshx.app, in the InsIIT integration chat on 7 Nov.
- The most useful thing Prof. Neeldhara noticed: she could not try joining, because the board was empty ([#20](https://github.com/devansh-lodha/cs437-saab-hack/issues/20)). Anyone who arrives first, a reviewer included, has nothing to join. That led to an empty board that explains how to see joining (S46) and to Maybe (S47 to S52).

## Tool used

Claude Code with Claude Opus 5.5.

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

Typist. Claude wrote the tests and the fixes for all eight issues, each fix starting from a failing test.

## What I wrote / figured out myself

- #9 taught me that a reviewer can be right that something is broken and still be wrong about the cause. Reserving a seat ahead is in our spec on purpose (S4); the real bug was that code entry, the host's Arrived tap and Can't find host all worked before check-in. So the fix keeps reserving and makes those three wait for a live sesh (S37).
- #10: wrong codes were counted per seat, so leaving and rejoining gave five fresh guesses. Counting them per person in the sesh fixes it (S36).

## How I verified it works

Before merging, the full check passed (`cargo fmt --check`, `check`, `clippy`, `test` with 92 passing, and `doc --no-deps`), and each fix was tried in the browser as two people (`localhost` and `127.0.0.1`).

## What I still don't understand

I understand each fix on its own for now, but not yet how to catch bugs like #9 before a reviewer does.
