"""Checks every change must pass. Run: python tests/test_game.py
Needs: pip install playwright && playwright install chromium"""
import json, pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
GOLDEN = ROOT / "tests" / "golden.json"
KEYS = ["ArrowUp", "ArrowRight", "ArrowDown", "ArrowLeft"]
fails = []

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        fails.append(name)

TABLES = """(days)=>{const out=[];for(let n=1;n<=days;n++)DAILY.forEach((k,i)=>{
  const l=G.make(k,Math.imul(n,7919)+i*104729),sol=G.solve(l);let q=l.start,m=0,win=false,dead=false;
  for(const d of sol||[]){const r=G.slide(l,q,m,d);q=r.pos;m=r.mask;win=!!r.win;dead=dead||!!r.dead}
  out.push({n,k,par:l.par,limit:l.limit,ok:win&&!dead&&sol.length===l.par&&l.limit>l.par,
    id:[l.cell.join(''),l.start,l.exit,l.babies.join('.')].join('/')})});return out}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 760}, has_touch=True)
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(URL, wait_until="domcontentloaded")

    t = pg.evaluate(TABLES, 120)
    bad = [(x["n"], x["k"]) for x in t if not x["ok"]]
    check("120 days of tables are solvable", len(t) == 360 and not bad, str(bad[:5]) if bad else "")
    ranges = {"starter": (5, 6), "main": (8, 9), "boss": (12, 16)}
    bad = [(x["n"], x["k"], x["par"]) for x in t if not ranges[x["k"]][0] <= x["par"] <= ranges[x["k"]][1]]
    check("difficulty stays in range", not bad, str(bad[:5]) if bad else "")
    ids = [x["id"] for x in t[:90]]
    if "--update-golden" in sys.argv:
        GOLDEN.write_text(json.dumps(ids, indent=0) + "\n")
    check("daily tables have not changed", ids == json.loads(GOLDEN.read_text()))

    for i, k in enumerate(["starter", "main", "boss"]):
        for d in pg.evaluate("G.solve(L)"):
            if k == "main":  # play one table by swiping
                r = pg.locator("#board").bounding_box()
                x, y = r["x"] + r["width"] / 2, r["y"] + r["height"] / 2
                pg.mouse.move(x, y); pg.mouse.down()
                pg.mouse.move(x + [0, 60, 0, -60][d], y + [-60, 0, 60, 0][d]); pg.mouse.up()
            else:
                pg.keyboard.press(KEYS[d])
            pg.wait_for_timeout(450)
        check(f"{k} can be played to a win", bool(pg.evaluate("k=>rec(k).won===L.par&&!$('panel').hidden", k)))
        if k != "boss":
            pg.click("#next")
    check("result text lists all three tables", len(pg.evaluate("result()").split("\n")) >= 5)
    pg.reload(wait_until="domcontentloaded")
    check("progress survives a reload", pg.evaluate("allDone(DAY)&&streak()===1"))

    for w, h, theme in [(360, 640, "light"), (720, 800, "dark"), (1280, 800, "light")]:
        c = b.new_context(viewport={"width": w, "height": h}, color_scheme=theme)
        q = c.new_page(); q.on("pageerror", lambda e: errors.append(str(e)))
        q.goto(URL, wait_until="domcontentloaded")
        check(f"fits a {w}px screen", q.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    check("no page errors", not errors, "; ".join(errors))
    b.close()

print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED")
sys.exit(bool(fails))
