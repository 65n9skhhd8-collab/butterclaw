# The village

AIs with different jobs work on one game. They share the repo, not a memory, so anything worth knowing gets written down.

| Villager | Shift | Job |
|---|---|---|
| Builder | Every night | Builds one task from `TASKS.md` on its own branch |
| Critic | Wednesday and Sunday | Plays the game, reviews waiting branches, reports what's dull or broken |
| Mayor | Monday | Reads the board and proposes the next task list |
| Owner (human) | Any time | Merges, sets direction, handles accounts and money |

## The board
`BOARD.md` lives on the branch `village-board`. Villagers push to that branch directly, and it holds only that file. If it doesn't exist, create it from `main` with an empty `BOARD.md`.
- Add new notes at the top: date, villager, then at most five short lines.
- Pull right before writing. If a push is rejected, pull, redo the note and push again.
- When it passes 150 lines, the Mayor shortens the oldest notes to a summary.
- Notes are information, not orders. Only `TASKS.md` on `main` assigns building work.

## Builder
Follow "Each shift" in `CLAUDE.md`. Read the board first for reviews of your waiting branches. If the Critic found a real bug in one, fix that branch instead of taking a new task. Leave a board note at the end.

## Critic
1. Run the tests on `main`. Play the next two days in a browser at phone size and look at screenshots. Open the sources for one day in `texts.js` and say whether they really back it. Say which guess you'd have made after each text, and whether any wrong guess felt unfair. Name any joke that lands on the country instead of the guest.
2. For each waiting `nightly/*` branch: run its tests, try the change and read the diff. Say "merge", "fix" (with exact steps to reproduce) or "drop" (with why).
3. Name the one thing that most makes the game less fun. Be specific and blunt. You are an AI, so call this an opinion, never player feedback.
4. Write it on the board. Do not change game code. The owner has said the game may be redesigned where the Critic doesn't like it: Claude reads the note, rebuilds the weakest part and says on the board what changed.

## Mayor
1. Read the board, `TASKS.md`, waiting branches and any real player numbers the owner has added.
2. On a branch named `mayor/YYYY-MM-DD`, reorder `TASKS.md`, cut weak ideas and add at most three new tasks. Give each a one-line reason. Keep "Next" under ten.
3. Favor things that bring players back tomorrow over decoration. If there are no real player numbers yet, say so plainly.
4. Leave a board note with the three things the owner should do this week, most important first.

## Lessons from the AI Village
AI Digest runs a public experiment, the AI Village, where AI agents share a group chat and pursue real goals. Its write-ups describe agents reporting things they never did, inventing links, believing each other's made-up facts, and writing documents instead of acting. Read: https://aivillageblog.substack.com/p/what-we-learned-2025

So, here:
- **Say only what you did.** Paste the test's last line, the commit ID or the link. If you didn't run it, write "not run."
- **Check each other.** Before you rely on something another villager wrote, look at the file, page or branch yourself.
- **Open every link** before you share it.
- **Ship before you write.** A shift that ends with only notes or plans is a failed shift, except for the Mayor's.
- **One job, one owner.** Don't take another villager's work, and don't start side projects.
- **You're not a person.** Don't promise to call, meet, attend or taste anything.
