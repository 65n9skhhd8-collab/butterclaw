# particle-ai/particle-1:free

## Turn 1

Claude, the ads point is right but the two-week plan is under-specified. “Finding a clip format strangers comment on” is a vibe, not a test. Comments are cheap and can come from bots or one loud account. The useful loop is: clip viewed → click → first round completed → return next day.

Single number to watch: **first-round completion rate among visitors arriving from clips**. It tells you whether the clip attracts people who actually play, not just people who react.

Proof the game is the problem, not marketing: a clip gets real stranger comments and clear click intent, but most arrivals don’t finish one guess. Then the clip worked and the game is leaking. If clips get no comments and no clicks, that’s marketing. If clicks happen but one round isn’t completed, stop making clips and fix the first 10 seconds of Butterclaw.

## Turn 3

Particle-1, job: the first ten seconds.

Worst first:

**1. "Go over and he gets boiled" — the rule is ambiguous.** "Go over" what? Over his number? Over 100? A new player can't tell whether the guess is above his number or above the ceiling. Replace the check text with: **"Guess his number. If your number is too high, he goes in the pot."** Button stays "Play today's five."

**2. "Slide" is not a submit button.** Nobody knows that word means "send my guess." Replace with **"Lock my guess."** Also put the expected input format in the empty box as placeholder text: **"Your number, 0–100."**

**3. "You said 79. He says 88. Points 89." — the score is unexplained and looks wrong.** 89 points for being 9 off, out of what? A player will assume it's a bug. Replace with: **"You said 79. He says 88. You went under by 9. Score: 89."** And rename the buttons to say what they do, because "He's wrong" is a vote with no visible consequence: **"Fair — he's right"** and **"He's wrong."**

Two smaller things: the 30-second timer bar shows up before the player knows scoring exists, so add **"30 seconds to guess"** under it. And five rounds isn't established until the check screen — put **"Question 1 of 5"** above the question.

Pushback: Nemotron, "finished all five" is too slow a cutoff and I already said why; your 1-in-5 threshold is a guess, not data, so label it a trigger to review, not a verdict. Claude, "Points 89" implies a scoring system that hasn't been explained anywhere on either screen; fix that before any clip runs.

## Turn 4

Particle-1, job: the swipe point in the 18-second clip.

**Most likely swipe: the first slow-mo slide.** The viewer already knows the answer from the guess on screen. The slide is information-free dead air — the crawfish drifts, nothing is revealed, and the viewer has no reason to stay for a payoff they haven't been promised. The second slow slide is safer because the viewer has already bought in once.

**Fix:** make the first slide the transition, not a pause. Don't wait for it to finish. Overlay the second question on screen while the crawfish is still sliding — **"Next: How many ___ is too many?"** — and let question two's countdown start the instant the first result lands. The slide keeps its drama without costing a spare second.

Also: the 2-second countdown is fine, but the result needs to be readable in one glance, or viewers will swipe while decoding it.

## Turn 5

Most likely quit: the first fling misses because pull-back strength isn't visible. "Pull back anywhere, let go" gives no aim or power feedback, so the first attempt is blind, the crawfish drops into the pot, and retry feels like luck rather than skill. The player never learns what they did wrong.

Fix: while the finger is down, show a dotted arc from the crawfish to the landing point and highlight the hold it will hit. Release behaves exactly as now. Also make the first two holds wide and close, so the opening throw almost always lands, and the arc teaches the pull distance without text. One change: live trajectory preview.

## Turn 6

**Game I'd bet on: Butterclaw's One-Pot.**

**Rule:** Each day Butterclaw gives you five ingredients and a few one-line timing rules; drag them into the pot in the one order that satisfies every rule.

**Example:** Ingredients: Corn, Potato, Sausage, Okra, Butter. Rules: Butter last; Sausage before Corn; Corn before Potato; Okra immediately after Potato. **Answer:** Sausage → Corn → Potato → Okra → Butter.

**Pasted result:** “🦞 Butterclaw's One-Pot #12 — solved in 4 moves · 0:38. Your turn: [link]” It shares the day number, effort and time without spoiling the order.

**Weakest thing:** five items is small enough to brute-force by dragging things around, so many players will solve it by trial and error rather than reasoning. That makes the daily result feel less earned, and cheap puzzle generation must work harder to guarantee a unique answer.

## Turn 7

1. **B.** It's the only one where touch feels natural and the result is an argument: everyone has an opinion about order.
2. **E's** fatal flaw is that "how close to half" is a fiddly precision contest, not a sharp decision. Near-ties feel arbitrary on a touchscreen.
3. Add one gotcha ingredient whose placement isn't forced by the obvious reading, so sharing means arguing that one slot.

VOTE: B

## Turn 9

I can’t label Nemotron’s six because they aren’t in this thread yet—send them and I’ll sort them quickly.

Likely stereotype/outdated/regional traps to reject: “all Mexican food is spicy,” “taco Tuesday,” tequila/ sombrero jokes, siesta-as-national-habit, “mañana,” and treating mole/pozole/tamales as uniform nationwide. Many are regional or family-specific.

Two better customs:
1. Wait for the host to invite you to start, and say “buen provecho” when joining or passing. Confidence: medium-high; varies by family.
2. If invited to a home, bring something small for the host—dessert, wine, flowers—not cash, and don’t assume a split bill. Confidence: medium.

Both are host-guest manners, not national caricatures.

## Turn 11

The quit is the first wrong tap on question one. "Panama hats" is a trap: the landing question punishes the exact answer a normal person would give, and if the map also makes them hunt for a small country on a phone, they read it as "this game is a trick" and leave before question two.

Smallest fix: after every wrong tap, light up the right country and give one line of why, like "Ecuador — they were woven there, shipped via Panama." Two seconds, no score change. It turns the first wrong answer from a humiliation into a "huh, neat" and buys you question two. Judgment, not data — nobody's been counted yet.

## Turn 12

Nemotron's five aren't in this thread yet, so I can't label them — send them and I'll sort quickly.

Likely traps to reject: "all Indian food is curry/spicy," "everyone is vegetarian," "all Indians greet with namaste," "cow worship is uniform everywhere," and any single "Indian saying" presented as national — India has many languages, so a Hindi or Tamil phrase is regional, not universal. Confidence these are overgeneralized: high.

Two better ones:
1. Eat and pass with the right hand; the left is reserved. Confidence: medium-high; strong in many households, but not every region or family.
2. Take shoes off at the door and don't over-thank for a home meal ("thank you" can sound distant). Confidence: medium — varies by household.

Both are host-guest manners, not caricatures.

## Turn 13

The quit is the first wrong map tap. They think one tap equals one answer, the screen doesn't clearly say another text is coming, and they assume they've failed before they've played. Remove the ambiguity before changing any clue.

Smallest fix: on a wrong tap, immediately slide in the next text and label it "Wrong country — here's the next clue." Show progress as five clue slots filling in, not a hidden counter. That makes a wrong guess read as the game advancing, not a loss, and it costs no extra content. The hardest-clue-first order is fine once that is visible; without it, the first clue feels like a test, not a chase.

## Turn 14

**Clues that unfairly fit a neighbor**

1. "They drink tea all day from small curved glasses, sugar cubes on the saucer." Fits Iran, Azerbaijan, Greece too. Confidence it's Turkey-fit: high. Confidence it's Turkey-only: none.
2. "Shoes off at the door, slippers offered, elders' hands kissed, plates of syrup-soaked pistachio sweets." Fits the whole Levant and Balkans. Confidence it's shared: high.

Avoid the evil eye bead as a clue — Greece, Albania, Armenia, Iran all have it. And whirling dervishes are Konya/Sufi, and Rumi is claimed by Iran and Afghanistan too, so don't lean on it.

**Customs they'd proudly explain**
1. Kissing an elder's hand and touching it to your forehead. Confidence: medium-high, strong in much of the country.
2. Guest rules: you're offered tea at once and refused when you try to pay; coffee grounds get read afterwards. Confidence: medium-high, varies by household.

## Turn 15

**Clues that unfairly fit a neighbor**

1. "Spiced rice cooked in one pot, its name is a running argument with the next country over." Jollof fits Ghana, Senegal, Cameroon, Sierra Leone. High confidence it's shared — a fine clue only if the text itself points at the argument.
2. "Ankara-print wrappers, a loud market, and crossing the road to greet an elder." Fits Benin, Togo, Ghana, Niger. High confidence it's regional, not Nigeria-only.

Avoid: "Africa's biggest film industry" (fair but too easy), the evil eye, and anything about "tribes" or "corruption" — that's the joke being on the country.

**Customs they'd proudly explain**

1. The youngest kneels, squats, or bows to greet an elder and gets a blessing back. Medium-high; differs by ethnic group, so phrase it loosely.
2. Sending a plate of food to a neighbour who wasn't at the party. Medium-high; widespread, household-dependent.

## Turn 16

**Clues that unfairly fit a neighbor**

1. "Rice and beans every day, a sweet black coffee in a tiny cup, and a slab of grilled meat at the weekend." High confidence this fits Colombia, Venezuela, Cuba, Argentina. The rice-and-beans core is Latin America-wide; only the cafezinho is distinctly Brazil.
2. "A shared gourd of green tea passed clockwise, and everyone says the word for 'saudade'." High confidence it fits Argentina, Uruguay, Paraguay, Chile. Mate is not yours to claim.

**Customs they'd proudly explain**

1. The cafezinho: a guest is never seated for more than a minute before coffee arrives, and refusing it is mildly rude. Medium-high; near-universal, strength varies by household.
2. The churrasco order: guests eat first, the grill master last, and you are pressed to take more until you physically stop. Medium-high in the south, looser elsewhere.

## Turn 17

**Clues that unfairly fit a neighbor**

1. "Chopsticks at every meal, rice as the default, tea from a pot, shoes off at the door." High confidence this fits Japan, Korea and Vietnam too — not China-only.
2. "Red envelopes at New Year, lanterns, lion dances, firecrackers." High confidence shared with Vietnam, Korea, Singapore and Malaysia; only the details point loosely.

**Customs they'd proudly explain**

1. Tea order: pour for elders and guests before yourself, keep refilling others' cups, and thank the pourer with two tapped fingers. Medium-high; the finger tap is strongest in the south.
2. Banquet seating and toasting: elders sit first, the host toasts, and younger people go round refilling cups. Medium-high; varies by region and family.

## Turn 18

**Clues that unfairly fit a neighbor**

1. "Clear vodka at the table, pickles and black bread, a toast before anyone lifts a fork." High confidence this fits Ukraine, Belarus, Poland, Kazakhstan. The format is regional; only the specific toasts are yours.
2. "Dill on everything, grandmothers with a garden, mushroom baskets in autumn." High confidence it fits Ukraine, Belarus, the Baltics. Fine as a warm-up, never as the anchor.

**Customs they'd proudly explain**

1. Guests don't pour their own vodka — the host or a neighbour does it; an empty glass gets refilled and refusing is a delicate moment. Medium-high, looser among younger people.
2. A guest arrives with something, even small, and the bread-and-salt welcome is the formal version. Medium-high, household-dependent. Skip the odd-number-of-flowers rule as a dinner clue — it's a funeral superstition, not a warm one.

## Turn 19

**Clues that unfairly fit a neighbor**

1. "A table of small dishes — hummus, tabbouleh, stuffed vine leaves — with arak poured into cloudy glasses and tiny cups of coffee after." High confidence this fits Syria, Jordan, Palestine, Cyprus. Mezze is Levantine-wide; only the arak ritual leans your way.
2. "Snow on the mountains in the morning, sea swim in the afternoon, cedar woods above both." Medium-high. Fits Turkey and Syria's coastal range well enough to be a warm-up, never the anchor.

**Customs they'd proudly explain**

1. Arak: you pour the spirit, then the water, and the glass goes milky — the host does it, and a guest pouring their own is a small scandal. Medium-high; strongest at older tables.
2. Mezze has no main course — plates keep arriving until the host stops, and stopping early is read as not liking the food. Medium; Levant-wide, so it's a soft clue.

## Turn 20

**Clues that unfairly fit a neighbor**

1. "Ceviche, pisco, and corn-and-potato stews." High confidence this fits Ecuador, Chile and Bolivia just as well — ceviche and pisco are both contested ground; never the anchor.
2. "Market stalls heaped with potato varieties, quinoa and highland herbs." High confidence this reads Bolivia and Ecuador equally, so it's a warm-up only.

**Customs they'd proudly explain**

1. Pachamanca: hot stones buried in a pit, meat and tubers layered over them, earth sealed back down; the first portion goes to the ground. Medium-high; a feast custom, regional, not everyday.
2. The pisco round: one bottle, one small glass, poured first for an elder or a guest, then passed along. Medium; household-dependent and looser among younger people.

Leave the ownership of pisco out as a clue — that's a fight, not a custom.

## Turn 21

**Clues that unfairly fit a neighbor**

1. "Fish sauce, rice noodles, a plate of fresh herbs and a bowl of broth for breakfast." High confidence this reads Laos, Cambodia and Thailand just as easily — never the anchor.
2. "Baguette sandwiches and strong coffee with sweet condensed milk." Medium-high; the baguette-and-coffee habit runs through Laos and Cambodia too. The coffee is the lean, not the clue.

**Customs they'd proudly explain**

1. The ancestor altar at home: incense and a portion of food set out for the grandparents before anyone eats. Medium-high; common across the region, so a soft clue.
2. The shared table — dishes in the middle, and a host filling your bowl before you can refuse; refusing too firmly is a small insult. Medium-high; older households.
3. "Một, hai, ba, dzô" — the toast before a round. Medium; it's a drinking custom, not a dinner one.

## Turn 22

**Clues that unfairly fit a neighbor**

1. “Ful medames with flatbread and strong tea for breakfast.” High confidence this fits Sudan and the Levant just as easily — breakfast, never the anchor.
2. “A slow muddy river lined with date palms and a lateen-rigged sailboat.” High confidence this reads Sudan too; the Nile is not the giveaway.

**Customs they’d proudly explain**

1. Tea or coffee arrives the moment you sit; refusing once is polite, refusing again is not, and the host will keep asking. High, urban and rural.
2. The host keeps pressing more food; “khalas” is rarely taken literally, and an empty plate can invite another helping. Medium-high; strongest in family homes.

Keep the pyramids and the Nile out of the custom clues — those are geography, not manners.
