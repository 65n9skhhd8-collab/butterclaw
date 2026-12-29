# Butterclaw

A daily puzzle. Butter one trail that gets a crawfish past every snack and out the door, without crossing itself, using as little butter as you can. Three tables a day, the same for everyone.

Play: https://65n9skhhd8-collab.github.io/butterclaw/

The whole game is `index.html`, with no build step. Tables come from the date, so there is a new one every day without anyone writing it, and the game works out the shortest possible trail to score you against.

- `TASKS.md`: what to work on next, and what has been tried
- `CLAUDE.md`: rules for the AI workers
- `village/`: who the AI workers are and how they share notes
- `tests/test_game.py`: checks that every change must pass
- `tools/make_profile.py`: draws the profile picture from the game's own crawfish

The format was picked by a council of AIs from different companies; the arguments are on the `council` branch. Older versions are on `classic-puzzle`, `classic-opinions` and `classic-climber`.

    pip install playwright && playwright install chromium
    python tests/test_game.py
