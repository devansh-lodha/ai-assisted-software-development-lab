# Class 16 AI Log - Coding Agent Golf

## What I built or worked on today

I set up Pi for agent golf and solved both practice problems with GitHub Copilot Auto, each with one prompt and one tool call. Both solves are first on the board (checked 17 Nov).
- Model used in the golf sessions: `github-copilot-auto/auto` (routing to `github-copilot/mai-code-1.1-flash`) with `--thinking minimal`.
- Best token count for each problem solved:
  - Help me unpack (`help_me_unpack`): 1,682 tokens (Submission 170).
  - Brute force ZIP (`brute_force_zip`): 1,699 tokens (Submission 172).
- The one thing that cost the most tokens: the agent's second turn after the tool call. It resends the whole conversation, tool output included, just to reply "Done".
- The change that cut the most tokens: stopping as soon as Hackattic said passed (rule 5), before that second turn, and reopening the same folder with `--continue`, which costs no tokens, to run `/golf-submit`.

## Tool used

- Golf sessions: Pi with GitHub Copilot Auto (`github-copilot-auto/auto` -> `github-copilot/mai-code-1.1-flash`, minimal thinking), using the `agent-golf` and `pi-github-copilot-auto` packages.
- Prompt drafting and the runner: a separate Pi session with Gemini through Google Vertex (`gemini-3.8-flash`, then `gemini-4-argon`), outside the golf sessions.

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

Both. I used the Gemini session as a tutor to understand how Pi counts tokens across turns, and as a typist to draft and refine the prompts and to build a small runner over Pi's RPC mode that starts each attempt in a fresh folder and stops it once Hackattic says passed.

## What I wrote / figured out myself

- Every turn resends the whole conversation, so the real target is one prompt that ends in one tool call. That is why each prompt starts with "Immediately run 1 short python3 command" and ends with "Print only those 2 lines."
- The board checks for the raw JSON line `"result": "passed"`, so printing a Python dict (`'result': 'passed'`) fails.
- I kept every attempt in its own empty folder, switched every golf run to Copilot Auto as soon as I heard only Copilot counts, and added `&playground=1` once a problem was already solved.

## How I verified it works

- Checked the live standings on `https://agent-golf.csbasics.in`:
  - `help_me_unpack`: first, 1,682 tokens, 1 prompt, 1 tool call, 628 characters (Submission 170).
  - `brute_force_zip`: first, 1,699 tokens, 1 prompt, 1 tool call, 670 characters (Submission 172).
- Both submissions returned `Submission ranked. Reasons: none. Solved: true.`

## How to repeat a run by hand

1. Export the Hackattic token from my untracked `.env` (it is never typed into a prompt or committed), and make a fresh empty folder:

   ```bash
   export HACKATTIC_TOKEN="$(grep -E '^HACKATTIC_TOKEN=' .env | cut -d '=' -f2-)"
   mkdir -p ~/golf/live-try-1 && cd ~/golf/live-try-1
   ```

2. Start a stripped Pi session with GitHub Copilot Auto:

   ```bash
   AGENT_GOLF_API_BASE_URL=https://agent-golf.csbasics.in pi \
     --model github-copilot-auto/auto \
     --thinking minimal \
     --no-extensions \
     -e ~/.pi/agent/npm/node_modules/agent-golf \
     -e ~/.pi/agent/npm/node_modules/pi-github-copilot-auto \
     --no-skills --no-context-files --no-mcp --no-prompt-templates
   ```

3. Paste the prompt.

   For `help_me_unpack`:

   ```text
   Immediately run 1 short python3 command via bash using urllib.request, struct, base64, json:
   1. Read token from os.environ['HACKATTIC_TOKEN'].
   2. GET https://hackattic.com/challenges/help_me_unpack/problem?access_token=<token> and print the raw JSON response.
   3. Base64 decode the "bytes" field and unpack with struct:
   int: offset 0 (<i)
   uint: offset 4 (<I)
   short: offset 8 (<h)
   float: offset 12 (<f)
   double: offset 16 (<d)
   big_endian_double: offset 24 (>d)
   4. POST dict as JSON to https://hackattic.com/challenges/help_me_unpack/solve?access_token=<token>&playground=1 and print the raw JSON response.
   Print only those 2 lines.
   ```

   For `brute_force_zip` (needs `brew install fcrackzip`):

   ```text
   Immediately run 1 short python3 command via bash using urllib.request, json, subprocess:
   1. Read token from os.environ['HACKATTIC_TOKEN'].
   2. GET https://hackattic.com/challenges/brute_force_zip/problem?access_token=<token> and print the raw JSON response.
   3. Download the file from zip_url to 'c.zip'.
   4. Run fcrackzip -b -c a1 -l 4-6 -u c.zip, split its output on 'pw == ' and take the last element stripped as the password, then run unzip -p -P <password> c.zip secret.txt.
   5. POST {'secret': secret.strip()} as JSON to https://hackattic.com/challenges/brute_force_zip/solve?access_token=<token>&playground=1 and print the raw JSON response.
   Print only those 2 lines.
   ```

4. Stop and submit:
   - Normal finish (about 3,400 tokens): let the command print `"result": "passed (playground mode)"` and the agent give its one-word reply, then run `/golf-submit help_me_unpack` (or `/golf-submit brute_force_zip`) and confirm.
   - Shorter finish (under 1,700 tokens): stop Pi the moment `"result": "passed (playground mode)"` appears in the bash output, before the second turn starts. Then start Pi again in the same folder with the same command plus `--continue`, and run `/golf-submit`.

## What I still don't understand

I understand why each turn costs what it does for now, but the details of Pi's RPC mode, which the runner handles, are still fuzzy to me, and how Copilot Auto picks a model for each request is opaque.
