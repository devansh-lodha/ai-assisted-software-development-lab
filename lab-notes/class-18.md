# Class 18 AI Log - Agent Golf Exam: Touch-Tone Dialing

## What I built or worked on today

I solved the exam problem (`touch_tone_dialing`) with GitHub Copilot Auto in Pi. The attempt that counts, Submission 183, is a normal session that I did not stop early: one prompt, one tool call, 4,288 tokens. It is first in sitting 1 on the official Class 18 results (+3).
- Solved: yes (`Submission ranked. Reasons: none. Solved: true.`).
- Token count: **4,288 tokens** (1 prompt, 914 characters, 1 tool call, `./golf/exam/try-1`).
- Model used: `github-copilot-auto/auto` (routed to `github-copilot/gpt-5.3-codex`, `--thinking minimal`). The counted session used only GitHub Copilot Auto, as the exam requires. Before the attempts, I used a separate Gemini session to analyse the challenge and to draft and refine the prompt.
- The prompt that worked:
  ```text
  Immediately run one short python3 command via bash using urllib.request, json, array, math, cmath:
  1. Read HACKATTIC_TOKEN from os.environ.
  2. GET https://hackattic.com/challenges/touch_tone_dialing/problem?access_token=<token> and print the raw JSON response.
  3. Download wav_url and load bytes after the 44-byte header into a signed 16-bit integer array at 4000 Hz.
  4. Use a while loop with index i from 0: if sample i is non-zero, take the 159-sample slice starting at i as a segment and add 160 to i; else add 1 to i.
  5. For each segment, find the row frequency in 697, 770, 852, 941 and column frequency in 1209, 1336, 1477 with max DFT magnitude using cmath.rect at 4000 Hz, mapping to 123456789*0#.
  6. POST JSON key sequence to https://hackattic.com/challenges/touch_tone_dialing/solve?access_token=<token>&playground=1 and print the raw JSON response.
  Print only those two JSON lines, then reply only done.
  ```
- What I would do differently: name the loop shape in the prompt from the start. In another attempt (`try-2`), a looser phrasing made the model write a `for i in range(n)` loop, where adding 160 to `i` does nothing. The `while` loop wording in the counted prompt avoids that.

## Tool used

- Counted session: Pi with GitHub Copilot Auto (`github-copilot-auto/auto` -> `github-copilot/gpt-5.3-codex`, minimal thinking), using `agent-golf` and `pi-github-copilot-auto`, started from the same small runner as in Class 16.
- Prompt drafting: a separate Pi session with Gemini 4 Argon through Google Vertex, outside the golf sessions.

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

Both. The Gemini session fetched a sample of the problem and worked out its structure: every tone is exactly 160 samples at 4000 Hz, separated by runs of zero samples after the 44-byte WAV header. We turned that into the prompt, and Copilot Auto wrote and ran the decoder in the counted session.

## What I wrote / figured out myself

- Each key is one row frequency plus one column frequency, so checking 4 rows and 3 columns per tone is enough to name the key, with no library beyond `cmath`.
- The prompt asks for one python3 command that fetches, decodes and submits, and ends with "Print only those two JSON lines, then reply only done", so the whole run is one tool call and a one-word reply.
- I chose a normal session that I did not stop early for the attempt that counts, and stopped submitting once it was first.

## How I verified it works

- Submission 183 shows first on `https://agent-golf.csbasics.in/problems/touch_tone_dialing` (4,288 tokens, 1 prompt, 914 characters, 1 tool call, `Reasons: none`).
- The official Class 18 results count Submission 183 for me: first in sitting 1, +3.

## How to repeat the run by hand

```bash
export HACKATTIC_TOKEN="$(grep -E '^HACKATTIC_TOKEN=' .env | cut -d '=' -f2-)"
mkdir -p ./golf/exam/live-1 && cd ./golf/exam/live-1
AGENT_GOLF_API_BASE_URL=https://agent-golf.csbasics.in pi \
  --model github-copilot-auto/auto \
  --thinking minimal \
  --no-extensions \
  -e ~/.pi/agent/npm/node_modules/agent-golf \
  -e ~/.pi/agent/npm/node_modules/pi-github-copilot-auto \
  --no-skills --no-context-files --no-mcp --no-prompt-templates
```

Paste the prompt above, let the agent run the command and reply `done`, then run `/golf-submit touch_tone_dialing` and confirm.

## What I still don't understand

I understand how the tones map to keys for now, but real noisy audio would need a smarter way to find where each tone starts than exact runs of zero samples.
