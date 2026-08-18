# Week 01 AI Log

## Tool used
Oh My Pi harness with Anthropic Claude 3.7 Sonnet.

## Prompt given
"Create a simple browser game called Bug Dodger using only HTML, CSS, and JavaScript.

Rules:
- The player controls a square at the bottom of the screen.
- Bugs fall from the top.
- The player moves left and right using arrow keys.
- If a bug hits the player, the game ends.
- The score increases over time.
- Add a restart button.
- Keep the files as index.html, style.css, and game.js.
- Explain how to run it locally.

Put the files in games/week-01/. Run the game by opening games/week-01/index.html in a browser."

## What AI produced
Three files in `games/week-01/`:
- `index.html`: Canvas container, score displays, start screen overlay, persistent in-header restart button, and game over modal with a restart trigger.
- `style.css`: Minimalist dark UI styling, absolute-positioned modal overlays with backdrop filter, and responsive canvas sizing.
- `game.js`: Canvas rendering loop (`requestAnimationFrame`), delta-time physics, axis-aligned bounding box (AABB) collision detection with inward padding, dynamic bug spawning rates scaled to elapsed score, keyboard input handling (`ArrowLeft`, `ArrowRight`, `KeyA`, `KeyD`), reset/restart state transitions, and persistent high scores via `localStorage`.

## What I changed manually
None. The generated implementation matched all stated game constraints and structure requirements on the first generation pass.

## How I verified it
1. Static analysis: Evaluated DOM bindings, event listeners, and game loop state transitions across `index.html` and `game.js`.
2. Syntax and asset check: Verified file integrity and parsing via Node.js runtime script.
3. Functional browser execution: Opened `games/week-01/index.html` locally to test player movement boundaries, collision termination, continuous score accumulation, and state reset on restart.

## What I still do not understand
How the browser runtime's `requestAnimationFrame` timing variance and frame drops on low-power devices affect high-speed bug spawn density when delta time spikes.
