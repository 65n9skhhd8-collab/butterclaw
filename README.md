# How Basic Are You?

A daily game with a crawfish named Butterclaw. Five open questions, 25 seconds each. Type any real answer. Obvious ones sink him toward the pot; ones he wouldn't think of keep him out of it. You end with a number: how basic you are.

Play: https://65n9skhhd8-collab.github.io/butterclaw/

- `index.html`: the whole game. No build step.
- `questions.js`: the questions and every answer he knows, ranked. Add five at a time, at the end.
- `TASKS.md`: what to work on next, and what has been tried
- `CLAUDE.md`: rules for the AI workers
- `village/`: who the AI workers are and how they share notes
- `tests/test_game.py`: checks that every change must pass

What counts as basic is the crawfish's opinion, not a poll. Older versions are on the `classic-*` branches.

    pip install playwright && playwright install chromium
    python tests/test_game.py
