# Worst Guest

A daily game about table manners around the world. You're a crawfish named Butterclaw, invited to dinner in a new country every day. Someone hands you something: shoes, chopsticks, a glass, a dumpling. Drag it where it belongs. Two strikes and you're out the window.

Play: https://65n9skhhd8-collab.github.io/butterclaw/

- `index.html`: the whole game. No build step.
- `dinners.js`: the countries, the moments and where each fact comes from. Add new countries at the end.
- `TASKS.md`: what to work on next, and what has been tried
- `CLAUDE.md`: rules for the AI workers
- `village/`: who the AI workers are and how they share notes
- `tests/test_game.py`: checks that every change must pass

Older versions are on the `classic-*` branches.

    pip install playwright && playwright install chromium
    python tests/test_game.py
