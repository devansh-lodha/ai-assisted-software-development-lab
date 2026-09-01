# Class 06 AI Log - Teams, and Git Together

## What I built or worked on today

Set up our team repository and executed the group git collision drill:
- Formed group one, named "saab", with me as captain (Devansh Lodha, 23110091).
- Created the private repository https://github.com/devansh-lodha/cs437-saab, committed initial members.md on main, and added group members and instructors as collaborators.
- Configured branch protection rules on main requiring pull request reviews before merging.
- Cloned the repo, branched, and coordinated intentional concurrent edits to members.md to trigger, resolve, and compare merge and rebase conflicts across team PRs.

## Tool used

 Pi harness with Gemini 3.7 Flash High.

## How I used AI today: tutor (explain) or typist (write)? — one concrete example

I used AI as a tutor. I resolved conflicts and ran git commands myself in the terminal. I used the AI to explain how rebase works and also the merge conflict states and how git handles history rewrites.

## What I wrote / figured out myself

- Conflict markers: `<<<<<<< HEAD` marks the state of current checkout, `=======` is the separator, and `>>>>>>> <branch>` marks the incoming conflicting commit. Resolving just means deleting markers and editing the final desired content.
- Merge vs Rebase:
  - `git merge origin/main` combines divergent histories by creating a dedicated merge commit (diamond shape in graph), preserving the exact timeline of when branches diverged.
  - `git rebase origin/main` rewinds your branch commits, applies incoming commits from main first, and replays your commits on top (linear history), producing a clean single line of commits without merge bubbles.

## How I verified it works

- Initialized repository and verified branch protection blocks direct pushes to main.
- Merged initial PRs into main, triggering conflicts on remaining member branches editing the same line in members.md.
- Resolved conflict markers manually in members.md, staged, and pushed.
- Reviewed and merged all member PRs until members.md on main contained every teammate.
- Ran `git log --oneline --graph --all` to inspect and compare the merge diamonds against linear rebased commit chains.

## What I still don't understand

I'm not sure.