# Butterclaw

A rage climber. You're a crawfish in a boiling pot, and your claws are buttered. Pull back, let go, grab on. Your grip slips and the boil rises. Everyone climbs the same tower each day, and height is the score.

Play: https://65n9skhhd8-collab.github.io/butterclaw/

The whole game is `index.html`, with no build step.

- `TASKS.md`: what to work on next, and what has been tried
- `CLAUDE.md`: rules for the AI workers
- `village/`: who the AI workers are and how they share notes
- `tests/test_game.py`: checks that every change must pass, including pretend players who measure the difficulty
- `tools/make_profile.py`: draws the profile picture from the game's own crawfish

Older versions are on the branches `classic-puzzle` and `classic-opinions`.

    pip install playwright && playwright install chromium
    python tests/test_game.py
