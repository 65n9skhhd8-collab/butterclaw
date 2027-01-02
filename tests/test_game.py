"""Checks every change must pass. Run: python tests/test_game.py [--shots DIR]
Needs: pip install playwright && playwright install chromium"""
import functools, http.server, pathlib, sys, threading
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
WEB = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT))); threading.Thread(target=WEB.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{WEB.server_port}/index.html"
SHOTS = pathlib.Path(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else None
fails = []

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not ok: fails.append(name)

with sync_playwright() as p:
    b = p.chromium.launch(); errors = []
    def page(w=390, h=760, hash="", day=1, saved=None, **k):
        x = b.new_context(viewport={"width": w, "height": h}, has_touch=True, reduced_motion="reduce", **k)
        x.add_init_script("window.FAST=1;" + (f"if(!localStorage.getItem('butterclaw-world'))localStorage.setItem('butterclaw-world',{saved!r});" if saved else ""))
        q = x.new_page(); q.on("pageerror", lambda e: errors.append(str(e)))
        q.goto(URL + hash, wait_until="domcontentloaded"); q.wait_for_timeout(120)
        q.evaluate("d=>{today=()=>d;open()}", day); q.wait_for_timeout(80)
        return q
    def guess(q, *ids):
        for i in ids:
            q.wait_for_function("!busy||state==='end'")   # Send is off while he's typing, so wait like a player has to
            q.evaluate("async i=>{choose(i,'list');await guess()}", i); q.wait_for_timeout(60)
    shot = lambda q, n: SHOTS and q.screenshot(path=str(SHOTS / f"{n}.png"))
    q = page()
    days = q.evaluate("TEXTS")
    # The days
    check("every country is on the map", q.evaluate("TEXTS.every(d=>PLACE[d.at]&&OK.has(d.at))"))
    check("days keep their places", [d["at"] for d in days][:17] == "FRA ITA JPN ETH MEX KOR GEO THA MAR NLD NZL PER FIN PHL ARG ISL ZAF".split())
    check("every day has five texts with an explanation and a source", all(len(d["t"]) == 5 and all(len(x) == 3 and x[1] and x[2].startswith("https://") for x in d["t"]) for d in days))
    check("texts fit on a phone", all(len(x[0]) <= 125 for d in days for x in d["t"]), max(len(x[0]) for d in days for x in d["t"]))
    check("he types in lower case, with no long dashes", not [x[0] for d in days for x in d["t"] if "\u2014" in x[0] or x[0][0].isupper() or x[0].endswith(".")])
    leaks = q.evaluate("TEXTS.flatMap(d=>d.t.filter(x=>x[0].includes(plain(nameOf(d.at)))).map(x=>x[0]))")
    check("no text names the country", not leaks, leaks)
    check("he is a person now", not [x[0] for d in days for x in d["t"] if any(w in x[0] for w in ("claw", "crawfish", "threw me"))])
    check("no country repeats within a week", all(days[i]["at"] != days[j]["at"] for i in range(len(days)) for j in range(i + 1, min(len(days), i + 7))))
    # Playing
    check("a new player sees the first clue at once", days[0]["t"][0][0] in q.inner_text("#thread")); shot(q, "1-first")
    check("later clues are hidden", days[0]["t"][1][0] not in q.inner_text("#thread"))
    q.touchscreen.tap(212, 565); q.wait_for_timeout(200)
    check("tapping the map fills in a country", q.input_value("#who") != "" and q.is_enabled("#send"), q.input_value("#who"))
    q.fill("#who", "united st"); check("typing suggests countries", "United States" in q.inner_text("#hint"))
    q.fill("#who", "america"); check("nicknames work", q.evaluate("sel") == "USA")
    q.fill("#who", "zzz"); check("nonsense can't be sent", q.is_disabled("#send"))
    guess(q, "JPN"); check("a wrong guess gets the next clue", days[0]["t"][1][0] in q.inner_text("#thread")); shot(q, "2-wrong")
    check("you can see how many guesses are left", "4 guesses left" in q.inner_text("#status"))
    guess(q, "JPN"); check("the same guess twice isn't charged", q.evaluate("rec().g.length") == 1)
    guess(q, "ESP"); check("a neighbor is yellow, not green", q.evaluate("heat(rec().k[1])") == "y")
    q.reload(); q.wait_for_timeout(120); q.evaluate("today=()=>1;open()"); q.wait_for_timeout(80)
    check("closing the page keeps your guesses", q.evaluate("rec().g.length") == 2 and days[0]["t"][2][0] in q.inner_text("#thread"))
    guess(q, "FRA"); q.wait_for_timeout(500); shot(q, "3-found")
    check("the top line stops counting once he's found", "You found him" in q.inner_text("#status"), q.inner_text("#status"))
    check("he gets kicked out again for that day's reason", days[0]["out"] in q.inner_text("#card") and all(d["out"].startswith("im out again") for d in days) and len({d["out"] for d in days}) == len(days))
    check("finding him ends the day", q.evaluate("state") == "end" and "3/5" in q.inner_text("#card") and "France" in q.inner_text("#card"))
    check("the result gives nothing away", q.evaluate("text()").split("\n")[:2] == ["Kicked Out #1", "3/5 \U0001F7E5\U0001F7E8\U0001F7E9"], q.evaluate("text()"))
    check("the result has a source for every text", q.locator("#card a").count() == 5)
    check("streak counts today", q.evaluate("streak()") == 1)
    q.evaluate("today=()=>2;open()"); q.wait_for_timeout(80)
    check("tomorrow is a new country", days[1]["t"][0][0] in q.inner_text("#thread"))
    q.evaluate("window.seen=[];window.goatcounter={count:o=>seen.push(o.path)}")
    guess(q, "USA", "CAN", "BRA", "IND", "CHN"); q.wait_for_timeout(500); shot(q, "4-lost")
    check("five wrong guesses ends the day", q.evaluate("state") == "end" and "X/5" in q.inner_text("#card") and "Italy" in q.inner_text("#card"))
    check("someone who played yesterday is counted as back, once", q.evaluate("seen").count("back-next-day") == 1, q.evaluate("seen"))
    check("losing ends the streak", q.evaluate("today=()=>3,streak()") == 0)
    # Friends
    code = q.evaluate("['USA','ESP','FRA'].map(x=>hide(x,1)).join('')")
    check("every country survives the trip through a link", q.evaluate("LIST.every(l=>[1,9,400].every(d=>seek(hide(l.id,d),d)===l.id&&hide(l.id,d).length===2))"))
    q = page(360, 640, f"#f1-{code}-1"); check("a friend's link shows their score", "got 3/5" in q.inner_text("#thread"))
    check("a friend's link doesn't give it away", "France" not in q.inner_text("#game") and "Spain" not in q.inner_text("#game")); shot(q, "5-friend")
    guess(q, "FRA"); q.wait_for_timeout(500)
    check("you see their guesses once you finish", "You beat them" in q.inner_text("#card") and "Spain" in q.inner_text("#card")); shot(q, "6-versus")
    check("nothing is cut off on a small phone", q.evaluate("[...document.querySelectorAll('#big *,#share')].every(e=>{const r=e.getBoundingClientRect(),g=$('card').getBoundingClientRect();return r.left>=g.left&&r.right<=g.right})&&$('big').children[0].getBoundingClientRect().right<=$('big').children[1].getBoundingClientRect().left"))
    q = page(hash="#d1-62"); check("links from the old quiz still open the game", q.evaluate("state") == "find")
    q = page(hash="#f1-zzzz-1"); check("a broken link still opens the game", q.evaluate("state") == "find" and "got " not in q.inner_text(".when").replace("got kicked", ""))
    # Old saves
    q = page(saved='{"days":{"1":{"s":[20,10,0,7,3]}},"got":{"JPN":1},"mute":1}')
    check("progress from the old quiz still loads", q.evaluate("save.days[1].s.length===5&&save.got.JPN===1&&save.mute===1&&state==='find'"))
    # The move from the old address
    import urllib.parse
    q = page(hash="#moved=" + urllib.parse.quote('{"days":{},"got":{},"t":{"1":{"g":["JPN"],"k":[5000]}}}') + f"|f1-{code}-1")
    check("progress and a friend's link survive the move", q.evaluate("rec().g[0]==='JPN'&&!!friend&&!location.hash.includes('moved')"))
    q = page(hash="#moved=%7Bbroken|"); check("a broken move link still opens the game", q.evaluate("state==='find'"))
    # Missed days
    q = page(day=3); guess(q, "JPN"); q.wait_for_timeout(500); check("a missed day can be played", q.locator("#old").is_visible()); q.click("#old"); q.wait_for_timeout(100)
    check("a missed day opens that day", q.evaluate("DAY") == 2); guess(q, "ITA"); q.wait_for_timeout(500); check("a late find doesn't join the streak", q.evaluate("save.t[2].late") == 1 and q.evaluate("streak()") == 1)
    # Every day can be won
    bad = []
    for n, d in enumerate(days, 1):
        q = page(day=n); guess(q, d["at"]); q.wait_for_function("state==='end'", timeout=8000)
        if "1/5" not in q.inner_text("#card"): bad.append(n)
        q.context.close()
    check("every day can be won", not bad, bad)
    check("no page errors", not errors, errors)
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED: " + ", ".join(fails))
sys.exit(bool(fails))
