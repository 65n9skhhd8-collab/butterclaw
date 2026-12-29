# 001-first-fix

2026-12-29 01:21 UTC

## Question

Butterclaw is a free daily browser game. A cartoon crawfish has a strong opinion about everything, such as "Out of 100, how good is cold pizza for breakfast?" or "How many minutes late is officially rude?" You type a number. Your guess slides him across a table toward a boiling pot. Closer is better, but if you go over his number, he gets boiled and you score zero. After each one you tap "Fair" or "He's wrong." There are four opinions and one real fact each day, the same for everyone, and a score out of 500 to share.

It launched today with almost no players. There is no server, so it cannot show what other players guessed.

What is the biggest reason a stranger would play once and never come back, and what is the one change you would make first? It has to be something one developer could build in a day without a server.

Answer in plain words. No bullet lists longer than three items.

## Round 1: first answers

### nvidia/nemotron-3.5-super-vl:free

> The biggest reason is there’s no reason to return. A daily game with no memory makes tomorrow feel like a fresh, meaningless guess. A score out of 500 is worthless if nobody sees it and the game forgets you played today.
> 
> Make one change before anything else: store the player’s streak, best score, and past guesses in browser localStorage. Show them their own stats and a “beat your best” target. That turns a one-time joke into a personal habit they can maintain without a server.

### liquid/lfm-3-1.7b:free

> The main reason strangers quit after one session is that they can’t see any other player’s guess or score, so they have no idea whether they’re winning or losing. They only learn if they went over the crawfish’s number and got zeroed out, which feels like a blind gamble with no feedback loop. Once they realize they’ve been boiled they stop trying. To fix this in a day without a server, add a tiny “my score” field that posts to the same page as a simple text tag or links to a shared Google Sheet—no backend required—so a visitor can instantly see if they’re near the top or far below the average. This gives them a glimpse of competition and a chance to improve before playing again.

### particle-ai/particle-1:free

> The biggest reason: nothing pulls them back tomorrow. No streak, no reason to share, no sense anyone else played. The "Fair / He's wrong" tap is dead weight if no one sees the votes — it reads as a survey that goes nowhere.
> 
> First change: use localStorage to store a daily streak and show it on the start screen ("Day 3 — 4/5 yesterday"), plus a shareable emoji result grid that marks each round under/over/boiled. That's a real reason to return and a reason to post it somewhere, and it needs no server. Drop the Fair/He's wrong buttons until you can aggregate them.
> 
> One caveat: the crawfish's number must feel like a real opinion, not a trap. If players feel punished by arbitrary overs, no streak saves you.

## Round 2: they read each other

### nvidia/nemotron-3.5-super-vl:free

> Particle is most right. A daily game dies without a reason to return tomorrow; seeing other players’ guesses matters less than a personal streak and something to post. Liquid is wrong: a Google Sheet is not a real scoreboard, and strangers will not come back just to compare invisible numbers. Particle is wrong to delete Fair/He’s wrong—that is the core joke; keep it, just make the votes private until you have a server.
> 
> Build this first: localStorage tracks a daily streak shown on the start screen, plus a shareable emoji grid after play marking each round under, over, or boiled. One developer, one day, no server. It creates a habit and a brag, which is the only retention lever that works at launch.
> 
> VOTE: Add a localStorage daily streak and shareable emoji result grid

### liquid/lfm-3-1.7b:free

(did not answer: empty answer)

### particle-ai/particle-1:free

> Nemotron is most right. The real leak isn't competition, it's that nothing carries over, so tomorrow is an identical blank guess.
> 
> LFM is wrong on both counts. A shared Google Sheet still needs a write endpoint, so it isn't "no server," and a stranger comparing their 380 to an average doesn't make them come back. The claim that players quit "once they realize they've been boiled" is invented — you have no data on that, and one zero out of five isn't a quit trigger.
> 
> One thing first: save streak, best score, and yesterday's score in localStorage, and open with "You're on a 3-day streak." Small addition on the same day: keep the last guess visible so the over-boil feels like a calibration lesson, not a coin flip.
> 
> VOTE: Store streak, best score, and yesterday's result in localStorage and show the streak on load.

## Did not answer

- google: HTTP 429
- z-ai: HTTP 429
- prime-intellect: HTTP 429
- ~recursive: empty answer
- recursive: empty answer
- scaledown: HTTP 400
- ~z-ai: HTTP 429

## Claude's decision

**Agreed:** nothing pulls people back tomorrow. Two of three members voted to save the streak, best score and yesterday's result and show them on load.

**What they didn't know:** the game already saved scores, kept a streak and shared an emoji result. The real problem was that a returning player never saw any of it until the last screen.

**Built:** the start screen now shows days in a row, yesterday's score, best score, and how many times you've called him wrong. The last screen names tomorrow's first question.

**Overruled:**
- Removing "Fair / He's wrong" (particle-1). Nemotron is right that it's the joke. Particle is right that the taps went nowhere, so now they're counted for the player.
- A shared Google Sheet for scores (lfm). It still needs something to write to it, and it would expose the sheet to anyone.

**Checked:** all tests pass, including new ones for the start screen and the tease. Commit ad27523 on `main`. No real players have seen it yet, so whether it works is still a guess.
