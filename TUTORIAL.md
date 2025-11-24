# Conveyor Sorter — Tutorial

This document explains the structure of `sorter_game_v2.py` so you can understand and modify it for your project.

Overview (contract)
- Inputs: keyboard arrows (LEFT/RIGHT) to sort, R to restart on game-over, Q/ESC to quit.
- Outputs: window rendering the conveyor, score, combo, and a persisted highscore file (`highscore.txt`).
- Success: correct sorts increase score; wrong sorts or missed items immediately end the run and show `WASTED`.

Key files
- `sorter_game_v2.py` — cleaned game implementation (main loop, rendering, IO).
- `highscore.txt` — created automatically when a new highscore is reached.

Main sections to read in the code
- Configuration: constants at top like `SCREEN_W`, `SPEED_START`, `SPAWN_X`. Tweak these for screen size and difficulty.
- Item class: small container for item position/kind and draw logic.
- Highscore helpers: `load_highscore()` and `save_highscore()` read/write a text file.
- `main()` function: game loop with event handling, spawn/update logic, rendering, and game-over handling.

How scoring & combo work
- `BASE_SCORE` is the base points for a correct sort.
- `combo` increments on each correct sort. The multiplier is `1 + (combo - 1) * 0.25`.
  For example: combo=1 -> x1.00, combo=2 -> x1.25, combo=5 -> x2.00.

When the game ends
- Either a wrong sort or an item leaving the right side triggers game-over.
- On game-over the code checks the current `score` against `highscore` and writes to `highscore.txt` if higher.

Restarting and debugging
- Press R after `WASTED` to restart. That clears items and resets speed, score and combo.
- If you see errors about fonts or pygame init, ensure Pygame is installed and you run the script on the main display.

Edge cases and extensions suggestions
- Input edge case: If multiple items are in the sort zone, the code picks the leftmost one. You can change this to pick the closest to center.
- Missed items: currently any missed item ends the run. If you'd like a life system, track lives and only end when lives==0.
- Persistence: switch highscore file to JSON or a small sqlite DB if you want more data (player name, date, etc.).
- Feedback: add sound or particles on correct/incorrect sorts to improve UX.

Testing
- Start the game and verify sorting with LEFT/RIGHT. Check `highscore.txt` is created when you beat the recorded highscore.

If you'd like, I can now:
- Clean up the original `sorter game.py` file and replace it with this cleaned implementation.
- Add sound and particle effects.
- Implement mouse/touch sorting and a menu/highscore screen.

Tell me which of these you'd like next and I'll implement it and run tests.
