"""Checks every change must pass. Run: python tests/test_game.py [--shots DIR]
Needs: pip install playwright && playwright install chromium"""
import pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
SHOTS = pathlib.Path(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else None
fails = []

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not ok: fails.append(name)

with sync_playwright() as p:
    b = p.chromium.launch(); errors = []
    def page(w=390, h=760, url=URL):
        q = b.new_context(viewport={"width": w, "height": h}, has_touch=True).new_page()
        q.on("pageerror", lambda e: errors.append(str(e)))
        q.goto(url, wait_until="domcontentloaded"); q.evaluate("window.CLIP=1"); q.wait_for_timeout(60)
        return q
    adv = lambda q, s: q.evaluate("s=>{for(let i=0;i<s*60;i++)tick(1/60);render()}", s)
    shot = lambda q, n: SHOTS and q.screenshot(path=str(SHOTS / f"{n}.png"))
    def say(q, t): q.fill("#a", t); q.click("#f button"); adv(q, .6)

    pg = page()
    bad = pg.evaluate("""()=>{const bad=[];if(QUESTIONS.length%5)bad.push('not a multiple of five');const seen=new Set();for(const q of QUESTIONS){if(seen.has(q.q))bad.push('twice: '+q.q);seen.add(q.q);if(q.b.split(',').length!==5)bad.push(q.k+': needs exactly five basics');if(q.q.length>60||q.k.length>18)bad.push(q.k+': too long');let n=0;const at={};
      for(const t of 'bcdr')for(const e of q[t].split(','))for(const a of e.split('/')){n++;const j=G.words(a).join(' ');if(!j)bad.push(q.k+': empty');if(at[j]&&at[j]!==t)bad.push(q.k+': "'+a+'" is in '+at[j]+' and '+t);at[j]=at[j]||t;const h=G.find(q,a);if(!h||h.t!==at[j])bad.push(q.k+': "'+a+'" not found as '+t)}
      if(n<45)bad.push(q.k+': only '+n+' answers')}return bad}""")
    check("every question and every listed answer works", not bad, " | ".join(bad[:12]))
    want = [(0, "Batteries", "b"), (0, "some old batteries", "b"), (0, "battries", "b"), (0, "a chopstick", "r"), (0, "phone chargers", "c"), (2, "PEPPERONI!!", "b"), (2, "pineaple", "b"), (3, "watching war documentaries", "d"), (0, "xylophone", None), (0, "asdfghjkl", None), (2, "ham", "c"), (2, "yam", None)]
    got = [(i, t, pg.evaluate("([i,t])=>(G.find(QUESTIONS[i],t)||{t:null}).t", [i, t])) for i, t, _ in want]
    check("spelling, plurals and extra words are forgiven", [x[2] for x in got] == [x[2] for x in want], str([g for g, w in zip(got, want) if g[2] != w[2]]))
    check("key mashing doesn't count", not pg.evaluate("G.wordy('asdfghjkl')||G.wordy('zzz')||G.wordy('k')") and pg.evaluate("G.wordy('xylophone')&&G.wordy('my uncle Dale')"))

    pg.evaluate("DAY=1;save.days={};home()"); adv(pg, .5); shot(pg, "1-start"); pg.click("#go"); adv(pg, .5); shot(pg, "2-ask")
    check("the keyboard is ready at once", pg.evaluate("document.activeElement.id") == "a")
    say(pg, "batteries"); shot(pg, "3-basic"); check("an obvious answer is stamped basic", pg.inner_text("#stamp") == "BASIC" and pg.evaluate("rec().r[0].t") == "b")
    pg.click("#next"); say(pg, "a wasp in the car"); shot(pg, "4-rare"); check("a rare one is stamped rare", pg.inner_text("#stamp") == "RARE")
    pg.click("#next"); pg.fill("#a", "smoked gouda"); pg.click("#f button"); shot(pg, "5-swear"); check("an unknown answer asks you to swear", "never heard" in pg.inner_text("#card"))
    pg.click("#no"); check("you can take it back", pg.input_value("#a") == "smoked gouda"); pg.click("#f button"); pg.click("#yes"); check("sworn answers are marked", pg.evaluate("rec().r[2].t") == "s")
    pg.click("#next"); pg.fill("#a", "qqq"); pg.click("#f button"); check("nonsense is turned away", "not a word" in pg.inner_text("#hint").lower()); pg.fill("#a", ""); adv(pg, 26)
    check("running out of time counts as nothing", pg.evaluate("rec().r[3].t") == "x")
    pg.reload(wait_until="domcontentloaded"); pg.evaluate("window.CLIP=1;DAY=1;home()"); pg.click("#go"); check("a half-finished day picks up where it was", pg.evaluate("n") == 4)
    say(pg, "santa"); pg.click("#next"); pg.wait_for_timeout(1900); adv(pg, 1); shot(pg, "6-day"); t = pg.inner_text("#panel")
    check("the day adds up", f"{pg.evaluate('G.total(rec().r)')}% basic" in t and pg.evaluate("G.total([{t:'b'},{t:'r'},{t:'s'},{t:'x'},{t:'c'}])") == 58)
    s = pg.evaluate("text()"); check("the shared text shows what you swore to, and no other answers", "smoked gouda" in s and "batteries" not in s and "wasp" not in s, s.replace("\n", " / "))
    d = page(url=URL + "#basic-62"); shot(d, "7-dare"); check("dare link works", "62% basic" in d.inner_text("#card"))
    for w, h in [(360, 560), (390, 400), (720, 800), (1280, 800)]:
        q = page(w, h); q.evaluate("DAY=1;save.days={};home()"); q.click("#go"); adv(q, .2); shot(q, f"8-{w}x{h}"); ok = q.evaluate("document.documentElement.scrollWidth<=innerWidth&&$('card').getBoundingClientRect().bottom<=innerHeight+1&&$('stage').offsetHeight>=100")
        say(q, "batteries"); ok = ok and q.evaluate("$('next').getBoundingClientRect().bottom<=innerHeight+1"); check(f"fits {w}x{h}", ok)
    check("no page errors", not errors, "; ".join(errors)); b.close()

print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED")
sys.exit(bool(fails))
