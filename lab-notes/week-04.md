# Week 04 AI Log - Agent Extensions, Guardrails, Steering and Baby Claude Code

## What I built or worked on today

Implemented five agent extensions on branch feature/week-04-agent-extensions:
- Custom tools roll_dice, get_time_in, and calculator with JSON schemas in 03-tool-calling.
- Confirmation guardrails for destructive operations like delete_file in 04-guardrails.
- System prompt persona steering comparing a terse senior engineer and a Socratic tutor in 05-personality.
- Live token usage tracking and context budget pruning in 06-token-budget.
- Baby Claude Code with read_file, write_file, and run_bash tools in 07-baby-claude-code.

## Tool used

Oh My Pi harness with Gemini 3.7 Flash.

## How I used AI today: tutor (explain) or typist (write)? — one concrete example

I used AI both as a tutor and typist. I asked it to generate code and then asked it to explain it while I went through the original file, and then asked it to make changes/improvements and iterate.

## What I wrote / figured out myself

I figured out that if a user rejects running a dangerous tool, we need to explicitly tell the model in the tool response not to call the same tool again in that turn, otherwise it keeps repeatedly asking for confirmation in an infinite loop.

## How I verified it works

I am copy pasting my terminal logs for each of the tasks.

### 03-tool-calling
```
User: Please roll a 20-sided die and tell me the current time in Paris.           
                  
Tool Call: roll_dice({'sides': 20})
Tool Output: Rolled a 20-sided dice: result is 2.

Tool Call: get_time_in({'city': 'Paris'})
Tool Output: 2026-08-25 13:12:41 (Europe/Paris)

Model: Here’s your roll and the current time in Paris:

- 20‑sided die roll: 2
- Current time in Paris: 2026‑08‑25 13:12:41 (Europe/Paris)
```

### 04-guardrails
```
User: Please delete the file dummy.txt
                  
[Tool Requested] delete_file({'path': 'dummy.txt'})
[GUARDRAIL] 'delete_file' is a destructive operation.
   Allow execution with arguments {'path': 'dummy.txt'}? [y/N]: N
Operation rejected by user.
                  
[Tool Requested] list_files({'directory': '.'})
[Tool Output] Files in .: 01-llm-api-call, 02-chat-history, 03-tool-calling, 04-guardrails, 05-personality, 06-token-budget, 07-baby-claude-code, README.md, common, dummy.txt, pyproject.toml, uv.lock
```

### 05-personality
```
# Senior persona
User: how do i reverse a linked list in python
Model (senior): Reverse iteratively using three pointers—prev=None, curr=head, and while curr: next=curr.next; curr.next=prev; prev=curr; curr=next—and return prev as the new head.

# Tutor persona
User: how do i reverse a linked list in python
Model (tutor): What do you need to keep track of before changing a node's next pointer, so you don't lose access to the rest of the list?
How could you iteratively update three variables to reverse the direction of the links as you traverse the list?
```

### 06-token-budget
```
User: explain quicksort in 2 sentences.
Model: Quicksort is a divide-and-conquer sorting algorithm that works by selecting a 'pivot' element and partitioning the remaining elements into two sub‑arrays: those less than the pivot and those greater than it. The sub‑arrays are then recursively sorted, producing a fully sorted array once the base case of sub‑arrays of size zero or one is reached.

[Turn Tokens] Prompt: 46 | Completion: 238 | Turn Total: 284
[Session Tokens] Prompt: 46 | Completion: 238 | Total: 284 / 500
[Context Size] Active messages: 3

User: Explain binary search in 2 sentences.
Model: Binary search locates a target value within a sorted array by repeatedly comparing it to the middle element and discarding the half where the target cannot lie. The process continues until the target is found or the search interval is empty, achieving O(log n) time complexity.

[Turn Tokens] Prompt: 141 | Completion: 475 | Turn Total: 616
[Session Tokens] Prompt: 187 | Completion: 713 | Total: 900 / 500
[Context Size] Active messages: 5
```

### 07-baby-claude-code
```
User: What are the first 5 lines of ../games/week-01/game.js?

[Tool Call] read_file({'path': '../games/week-01/game.js'})
[Tool Output] // Canvas setup
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

// UI elements
const scoreEl = document.getElementById('score');
const highScoreEl = documen... [truncated]

Model: // Canvas setup
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
// UI elements
const scoreEl = document.getElementById('score');

User: Check what files are in ../games/week-01/ using bash.

[Tool Call] run_bash({'command': 'ls -la ../games/week-01/'})
[GUARDRAIL] 'run_bash' modifies workspace state or executes shell command.
   Command: ls -la ../games/week-01/
   Allow execution? [y/N]: y
[Tool Output] total 32
drwxr-xr-x@ 5 devanshlodha  staff   160 Aug 18 23:42 .
drwxr-xr-x@ 3 devanshlodha  staff    96 Aug 18 23:30 ..
-rw-r--r--@ 1 devanshlodha  staff  7244 Aug 18 23:42 game.js
-rw-r--r--@ 1 devan... [truncated]

Model: Files in ../games/week-01/:
- game.js
- index.html
- style.css
```

## What I still don't understand

I understand everything coded till now on a high level.
