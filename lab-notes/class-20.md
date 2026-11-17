# Class 20 AI Log - Teach Your Agent

## What I built or worked on today

I wrote the test-breaker agent for our hackathon repo and ran it on Sesh.
- File I wrote: `.claude/agents/test-breaker.md`.
- Pull request: [#5 Class 20: test-breaker (Devansh Lodha)](https://github.com/devansh-lodha/cs437-saab-hack/pull/5), approved and merged by Shivangi on 3 Nov. My own AI credits had run out, so I wrote it in Claude Code on Shivangi's seat. It first went up from her account as [#4](https://github.com/devansh-lodha/cs437-saab-hack/pull/4), so she closed that and I re-opened the same commits from mine.
- Shivangi's spec-status ([#3](https://github.com/devansh-lodha/cs437-saab-hack/pull/3)) and Anurag's new-feature ([#7](https://github.com/devansh-lodha/cs437-saab-hack/pull/7)) went in the same day, each reviewed by another member.
- I adapted the course template to our repo: code in `src/` instead of `app/`, tests in `tests/*.rs` plus the `#[cfg(test)]` blocks in `src/`, and cargo instead of `unittest`. It never edits tests and never commits.
- Run on E14 ("A removed person cannot rejoin that sesh"): it removed the `sesh.removed` check in `join_sesh` (`src/domain/board.rs:669`), and the tests noticed: `domain_lifecycle::removed_person_cannot_rejoin_that_sesh_but_can_join_others` failed. It then restored `src/`, and all 73 tests passed again.
- Later, in [#37](https://github.com/devansh-lodha/cs437-saab-hack/pull/37) (merged 15 Nov), I also added `CLAUDE.md`, the `record-decision` and `test-in-browser` skills, and `.claude/rules/` for writing, Rust and the interface.
- Also today, Sesh went live at https://seshx.app on an Azure for Students VM with a free name.com domain. I posted those steps in the CS437 space, and on 6 Nov Anup pointed every team to them.
- I set up a CS437 × InsIIT call for 4 Nov with Anup and Advait from InsIIT, about bringing the class's apps into InsIIT.

## Tool used

- Test-breaker: Claude Code on Shivangi's seat. Re-opening it from my account: Pi with Gemini 4 Argon.
- #37 on 14 and 15 Nov: Claude Code with Claude Opus 5.5.

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

Typist. Claude adapted the course template to our repo, then ran the break on E14.

## What I wrote / figured out myself

- One thing Claude did wrong before I fixed the file: it ran plain `cargo test`, which stops at the first failing test binary, so it hid whether `http_flows` would also have noticed the break. The agent now runs `cargo test --no-fail-fast`, so every test binary reports.
- A break must still compile, because our crate sets `warnings = "deny"`. A break that does not compile says nothing about the tests.
- A new agent file is only picked up when Claude Code restarts, so the first run gave the agent's instructions to a fresh subagent.

## How I verified it works

- The failing test's message ("a removed person cannot tap straight back in") matched the promise that was broken, so the break was real.
- After the restore, `git status --porcelain src/` was clean and the full suite passed (73 passed, 0 failed).

## What I still don't understand

I understand how the agent breaks one promise at a time for now, but not yet a cheap way to find which promises have no test that would catch a subtler break.
