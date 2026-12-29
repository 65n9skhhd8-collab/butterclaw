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
    def page(w=390, h=760, url=URL, day=1):
        q = b.new_context(viewport={"width": w, "height": h}, has_touch=True).new_page()
        q.on("pageerror", lambda e: errors.append(str(e)))
        q.goto(url, wait_until="domcontentloaded"); q.wait_for_timeout(80); q.evaluate("d=>{window.CLIP=1;today=()=>d}".replace("today=()=>d", "DAY=d;save.days={};save.pass={};home()"), day); q.wait_for_timeout(60)
        return q
    adv = lambda q, s: q.evaluate("s=>{for(let i=0;i<s*60;i++)tick(1/60);render()}", s)
    shot = lambda q, n: SHOTS and q.screenshot(path=str(SHOTS / f"{n}.png"))
    idx = lambda q, score: q.evaluate("s=>D.m[n].a.findIndex(a=>a[1]===s)", score)
    def put(q, score):
        q.click(f".spot[data-i='{idx(q, score)}']"); q.wait_for_timeout(300); adv(q, .5)

    pg = page()
    bad = pg.evaluate("""()=>{const bad=[],ids=new Set;for(const d of DINNERS){if(ids.has(d.id))bad.push('twice: '+d.id);ids.add(d.id);if(!HOST[d.host])bad.push(d.id+': no host');if(!FOOD[d.food])bad.push(d.id+': no food');if(d.m.length!==4)bad.push(d.id+': needs four moments');
      for(const m of d.m){const s=m.a.map(a=>a[1]);if(!ICON[m.item])bad.push(d.id+': no drawing for '+m.item);if(m.a.length!==3||s.filter(x=>x===2).length!==1||!s.includes(0))bad.push(d.id+': '+m.q);if(!/^https:/.test(m.src||''))bad.push(d.id+': no source for '+m.q);if(m.q.length>66)bad.push(d.id+': too long: '+m.q);for(const a of m.a)if(a[0].length>30||a[2].length>90)bad.push(d.id+': too long: '+a[0])}
      if(new Set(d.m.map(m=>m.a.findIndex(a=>a[1]===2))).size<2)bad.push(d.id+': the right answer is always in the same place')}return bad}""")
    check("every dinner is complete and has sources", not bad, " | ".join(bad))
    adv(pg, .5); shot(pg, "1-start"); pg.click("#go"); adv(pg, .5); shot(pg, "2-moment")
    check("dinner starts", pg.locator(".spot").count() == 3)
    it = pg.locator("#item").bounding_box(); sp = pg.locator(f".spot[data-i='{idx(pg, 2)}']").bounding_box()
    pg.mouse.move(it["x"] + 50, it["y"] + 50); pg.mouse.down(); pg.mouse.move(it["x"] + 60, it["y"] - 10, steps=3); pg.mouse.move(sp["x"] + sp["width"] / 2, sp["y"] + sp["height"] / 2, steps=5); shot(pg, "3-drag"); pg.mouse.up(); pg.wait_for_timeout(320); adv(pg, .5); shot(pg, "4-lovely")
    check("dragging it to the right place is lovely", pg.inner_text("#stamp") == "LOVELY" and pg.evaluate("rec().r[0]") == 2)
    pg.click("#next"); it = pg.locator("#item").bounding_box(); pg.mouse.move(it["x"] + 50, it["y"] + 50); pg.mouse.down(); pg.mouse.move(it["x"] + 60, it["y"] + 40, steps=3); pg.mouse.up()
    check("letting go nowhere does nothing", pg.evaluate("rec().r.length===1&&state==='pick'"))
    put(pg, 0); shot(pg, "5-rude"); check("rude is a strike", pg.inner_text("#stamp") == "RUDE" and pg.inner_text("#strikes").count("X") == 1)
    pg.reload(wait_until="domcontentloaded"); pg.evaluate("window.CLIP=1;DAY=1;home()"); pg.click("#go"); check("a half-finished dinner picks up where it was", pg.evaluate("n") == 2)
    put(pg, 0); pg.click("#next"); adv(pg, .35); shot(pg, "6-flying"); pg.wait_for_timeout(900); adv(pg, .1); shot(pg, "7-window"); pg.wait_for_timeout(1500); adv(pg, .2); shot(pg, "8-out")
    t = pg.inner_text("#card"); check("two strikes and you're thrown out", "Thrown out" in t and "Tomorrow: Italy" in t)
    s = pg.evaluate("text()"); check("the shared text says so", "thrown out of dinner in Japan" in s and s.count("\U0001F7E5") == 2, s.replace("\n", " / "))
    pg.click("#again"); put(pg, 2); check("going back to apologize doesn't change the result", pg.evaluate("rec().r.length") == 3)
    firsts = pg.evaluate("DINNERS.slice(0,9).map(d=>d.id).join(' ')")
    check("countries keep their places, so nobody's day changes", firsts == "japan italy ethiopia georgia france korea thailand mexico morocco", firsts)
    check("every country has its own host", pg.evaluate("new Set(DINNERS.map(d=>d.host)).size===DINNERS.length"))
    for d in range(1, pg.evaluate("DINNERS.length") + 1):
        q = page(day=d); q.click("#go"); adv(q, .3); shot(q, f"c{d}")
        for i in range(4): put(q, 2); q.click("#next"); adv(q, .1)
        q.wait_for_timeout(60); ok = "Adopted" in q.inner_text("#card"); adv(q, .3)
        if d in (2, 7, 8, 9): shot(q, f"d{d}")
        check(f"day {d} can be done perfectly", ok, q.evaluate("D.name"))
    q = page(); q.click("#go"); adv(q, 21); check("freezing up is not a strike", q.evaluate("rec().r[0]") == 1)
    d = page(url=URL + "#out-italy"); shot(d, "9-dare"); check("dare link works", "thrown out of Italy" in d.inner_text("#card"))
    k = page(); k.click("#go"); k.keyboard.press("Tab"); k.evaluate("document.querySelector('.spot').focus()"); k.keyboard.press("Enter"); k.wait_for_timeout(320); check("keyboard works", k.evaluate("rec().r.length") == 1)
    for w, h in [(360, 560), (390, 664), (720, 800), (1280, 800)]:
        q = page(w, h, day=3); q.click("#go"); adv(q, .2); shot(q, f"s-{w}x{h}")
        check(f"fits {w}x{h}", q.evaluate("document.documentElement.scrollWidth<=innerWidth&&$('play').getBoundingClientRect().bottom<=innerHeight+1&&$('play').getBoundingClientRect().top>110"))
    check("no page errors", not errors, "; ".join(errors)); b.close()

print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED")
sys.exit(bool(fails))
