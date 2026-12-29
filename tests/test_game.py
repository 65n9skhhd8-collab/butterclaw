"""Checks every change must pass. Run: python tests/test_game.py
Needs: pip install playwright && playwright install chromium"""
import datetime, json, pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
GOLDEN = ROOT / "tests" / "golden.json"
SHOTS = pathlib.Path(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else None
fails = []

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        fails.append(name)

with sync_playwright() as p:
    b = p.chromium.launch()
    errors = []
    def page(w=390, h=760, theme="light", url=URL):
        q = b.new_context(viewport={"width": w, "height": h}, color_scheme=theme, device_scale_factor=2).new_page()
        q.on("pageerror", lambda e: errors.append(str(e)))
        q.goto(url, wait_until="domcontentloaded")
        q.evaluate("window.CLIP=1"); q.wait_for_timeout(60)   # stop real time; adv() drives the game
        return q
    adv = lambda q, s: q.evaluate("s=>{for(let i=0;i<s*60;i++)tick(1/60);render()}", s)
    def snap(q, n):
        if SHOTS: q.evaluate("render()"); q.screenshot(path=SHOTS / f"{n}.png")

    pg = page()
    qs = pg.evaluate("QUESTIONS")
    check("whole days of questions", len(qs) >= 5 and len(qs) % 5 == 0, f"{len(qs)//5} days")
    bad = [x["q"] for x in qs if not (isinstance(x["a"], int) and 10 <= x["a"] < 10**12 and x["f"] and x["q"].endswith("?") and len(x["q"]) <= 95 and 0 < len(x.get("k", "")) <= 22)]
    bad += [n + 1 for n in range(len(qs) // 5) if [bool(x.get('real')) for x in qs[n*5:n*5+5]] != [False] * 4 + [True]]
    check("every question is well formed", not bad, str(bad[:3]) if bad else "")
    check("no question repeats", len({x["q"].lower() for x in qs}) == len(qs))
    ids = [f"{x['q']}|{x['a']}" for x in qs]
    if "--update-golden" in sys.argv:
        GOLDEN.write_text(json.dumps(ids, indent=0, ensure_ascii=False) + "\n")
    old = json.loads(GOLDEN.read_text())
    check("published questions have not changed", ids[:len(old)] == old)
    left = len(qs) // 5 - ((datetime.date.today() - datetime.date(2026, 12, 28)).days + 1)
    print(f"NOTE {left} days of new questions left after today" + ("  <-- WRITE MORE" if left < 10 else ""))
    check("scoring", pg.evaluate("[G.score(0,200),G.score(100,200),G.score(199,200),G.score(200,200),G.score(201,200)]") == [0, 50, 99, 100, 0])
    check("crawfish falls only when over", pg.evaluate("""[[1,200],[150,200],[199,200],[200,200],[201,200],[9999,200]].every(([g,a])=>{const r=G.slide(g,a);return (r.f.at(-1)[2]===1)===(g>a)})"""))

    snap(pg, "1-home"); pg.click("#next")
    a = [x["a"] for x in pg.evaluate("G.day(QUESTIONS,DAY)")]
    plan = [int(a[0] * .9), a[1] + 1, a[2], a[3] * 5, None]       # close, just over, exact, way over, out of time
    for i, g in enumerate(plan):
        if g is None:
            pg.keyboard.type("9"); adv(pg, pg.evaluate('SECONDS') + 1)
        else:
            pg.keyboard.type(str(g)); snap(pg, f"2-ask{i}"); pg.keyboard.press("Enter")
            for _ in range(400):
                pg.evaluate("tick(1/60)")
                if pg.evaluate("zoom>.9||phase!=='fly'"): break
            snap(pg, f"3-slide{i}")
        adv(pg, 9); snap(pg, f"4-result{i}")
        pg.click("#no" if i == 1 else "#next")
    pg.wait_for_timeout(50); snap(pg, "5-score")
    s = pg.evaluate("shots()")
    check("a whole day plays correctly", [x["pts"] for x in s] == [plan[0] * 100 // a[0], 0, 100, 0, 9 * 100 // a[4]] and [x["over"] for x in s] == [False, True, False, True, False])
    check("result text", pg.evaluate("text()").count("🍲") == 2 and "He's wrong about" in pg.evaluate("text()"))
    pic = pg.evaluate("picture().toDataURL('image/jpeg',.9)")
    check("share picture draws", len(pic) > 50000)
    if SHOTS:
        import base64; (SHOTS / "7-picture.jpg").write_bytes(base64.b64decode(pic.split(",")[1]))
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(100)
    check("a finished day stays finished", "/500" in pg.inner_text("#panel") and pg.evaluate("streak()") == 1)
    check("tomorrow is teased", "Tomorrow: " in pg.inner_text("#panel"))
    pg.evaluate("""()=>{const d=p=>Array.from({length:5},(_,i)=>({g:1,pts:p,over:false,...(i?{}:{no:1})}));
      save.days={[DAY-1]:d(80),[DAY-2]:d(60),[DAY-3]:d(90),[DAY-9]:[{g:1,pts:100,over:false}]};store()}""")
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(100)
    back = " ".join(pg.inner_text("#panel").split())
    check("returning players see their record", all(x in back for x in ["Days in a row 3", "Yesterday 400/500", "Your best 450/500", "been wrong 3"]), back)
    snap(pg, "8-back")
    d = page(url=URL + "#beat-437")
    check("dare link works", "437" in d.inner_text("#panel"))
    for w, h, theme in [(360, 560, "light"), (720, 800, "dark"), (1280, 800, "light")]:
        q = page(w, h, theme); q.click("#next"); snap(q, f"6-w{w}")
        check(f"fits {w}x{h}", q.evaluate("document.documentElement.scrollWidth<=innerWidth&&$('stage').clientHeight>150"))
    check("no page errors", not errors, "; ".join(errors))
    b.close()

print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED")
sys.exit(bool(fails))
