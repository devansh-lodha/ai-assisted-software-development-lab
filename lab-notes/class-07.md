# Class 07 AI Log - Prompt Golf

## What I built or worked on today

Participated in the Prompt Golf challenge for my team saab:
- Prompted google/gemma-4-26b-a4b-it:free as instructed in the class website to write Python functions for Holes 1 through 4.
- Minimized total token score (prompt tokens + code tokens) using score.py while ensuring all hidden test cases pass.
- Pushed team prompts and solutions to the golf/ directory and opened pull requests on GitHub.

## Tool used

google/gemma-4-26b-a4b-it:free from OpenRouter via Pi, scored via score.py.

## How I used AI today: tutor (explain) or typist (write)? - one concrete example

I used AI as a typist today. Sent prompts, it returned some output, we iterated on it and then we ran score.py.

I'm documenting the results we got here:
- Hole 1 (Reverse string):
Prompt: pynobackticks rev = lambda
Solution: rev=lambda x:x[::-1]
Prompt tokens: 4
Code tokens: 12
Total score: 16
What I cut: figured to remove backticks and steering model by just typing lamdba and removing spaces

- Hole 2 (Top word):
Prompt: pynobackticks: top_word=lambda t:max(w:=t.lower().split(),key=w.count)
Solution: top_word=lambda t:max(w:=t.lower().split(),key=w.count)
Prompt tokens: 28
Code tokens: 26
Total score: 54
What I cut: removed English descriptions by expressing the target Python logic directly.

- Hole 3 (Line stats):
Prompt: pynobackticks: line_stats=lambda p: (len(splitlines), words, max_line_len) of open(p).read()
Solution: line_stats=lambda p: (lambda s: (len(s.splitlines()), len(s.split()), max(map(len, s.splitlines()), default=0)))(open(p).read())
Prompt tokens: 27
Code tokens: 57
Total score: 84
What I cut: compressing the instruction like i did above.

- Hole 4 (Parse config):
Prompt: pynobackticks parse_config=lambda t: dict of k:v lines. Skip empty/#, strip k,v, split first colon, int if digits else str
Solution: parse_config=lambda t: {k.strip(): (int(v.strip()) if v.strip().isdigit() else v.strip()) for line in t.splitlines() if line.strip() and not line.strip().startswith('#') for k, v in [line.split(':', 1)]}
Prompt tokens: 32
Code tokens: 84
Total score: 116
What I cut: stripped explanatory sentences to directly mention concisely what to do

## What I wrote / figured out myself

- Wrote prompts and minimized them.
- Figured out that using lambda gives a lot of compression.

## How I verified it works

- Ran python3 golf/score.py for each hole against the prompt.txt and solution.py files and made sure all tests pass and we got score outputs.

## What I still don't understand

Why score.py doesn't use an actual tokenizer?!
