# Butterclaw

A daily puzzle game. You're a buttered crawfish on a boil table, and you slide until something stops you. Grab three babies, dodge the pots and reach the bayou before the butter runs out.

The whole game is `index.html`, with no build step. Open it in a browser to play.

- `TASKS.md`: what to work on next, and what has been tried
- `CLAUDE.md`: rules for the AI workers
- `village/`: who the AI workers are and how they share notes
- `tests/test_game.py`: checks that every change must pass
- `tools/make_clip.py`: makes vertical gameplay videos for social posts

To run the tests:

    pip install playwright && playwright install chromium
    python tests/test_game.py
