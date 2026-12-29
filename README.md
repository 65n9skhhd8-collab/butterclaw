# Butterclaw

A daily opinion guessing game. The crawfish has a number for everything. Guess it as close as you can without going over. Your guess slides him toward a boiling pot, and if you go over, he's boiled. Then tell him he's wrong. Five questions a day, the same for everyone.

Play: https://65n9skhhd8-collab.github.io/butterclaw/

No build step. Open `index.html` in a browser.

- `questions.js`: the daily questions, in order
- `TASKS.md`: what to work on next, and what has been tried
- `CLAUDE.md`: rules for the AI workers
- `village/`: who the AI workers are and how they share notes
- `tests/test_game.py`: checks that every change must pass
- `tools/make_clip.py`: makes vertical play-along videos for social posts

The first version, a sliding puzzle, is on the branch `classic-puzzle`.

To run the tests:

    pip install playwright && playwright install chromium
    python tests/test_game.py
