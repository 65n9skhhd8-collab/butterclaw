# Where's Butterclaw?

A free daily game. A crawfish named Butterclaw got thrown out of dinner again and doesn't know what country he's in. His texts are the clues, and you get five guesses to find him.

Play: https://butterclawgame.github.io (the copy at https://65n9skhhd8-collab.github.io/butterclaw/ stays up for old links)

- `index.html`: the game. No build step.
- `texts.js`: each day's country, his five texts and where each fact comes from. Add new days at the end.
- `art.js`: pictures and sounds. `art/`: the engravings, cut out by `tools/cut_art.py`, and the typeface (Besley, SIL Open Font License). `map.js`: country shapes.
- `tools/make_clip.py`: films the game as a vertical video
- `TASKS.md`: what to work on next, and what has been tried
- `CLAUDE.md`: rules for the AI workers
- `village/`: who the AI workers are and how they share notes
- `tests/test_game.py`: checks that every change must pass

Older versions are on the `classic-*` branches.

    pip install playwright && playwright install chromium
    python tests/test_game.py

Visits are counted with GoatCounter: page views and how many guesses it took. No cookies, and nothing that says who anyone is.
