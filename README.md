# Butterclaw World Test

How worldly are you? A crawfish named Butterclaw makes five stops around the world every day, and no two are alike: find it on the map, crack a saying, get through dinner without being thrown out the window, match three hellos, and guess a number. One score out of 100, and every country you get right is colored in on your map.

Play: https://butterclawgame.github.io (the copy at https://65n9skhhd8-collab.github.io/butterclaw/ stays up for old links)

- `index.html`: the game. No build step.
- `days.js`: each day's questions and where each fact comes from. Add new days at the end.
- `dinners.js`: the dinner tables. `art.js`: pictures and sounds. `art/`: the engravings, cut out by `tools/cut_art.py`, and the typeface (Besley, SIL Open Font License). `map.js`: country shapes.
- `tools/make_clip.py`: films the game as a vertical video
- `TASKS.md`: what to work on next, and what has been tried
- `CLAUDE.md`: rules for the AI workers
- `village/`: who the AI workers are and how they share notes
- `tests/test_game.py`: checks that every change must pass

Older versions are on the `classic-*` branches.

    pip install playwright && playwright install chromium
    python tests/test_game.py

Visits are counted with GoatCounter: page views and which stop people reach. No cookies, and nothing that says who anyone is.
