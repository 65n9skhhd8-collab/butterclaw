"""Checks every change must pass. Run: python tests/test_game.py
Needs: pip install playwright && playwright install chromium"""
import math, pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
fails = []

def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail != "" else ""))
    if not ok: fails.append(name)

# A pretend player: aims at the best hold in reach, with shaky hands (noise) and slow reactions (react).
# Its randomness is seeded, so the same code always gives the same result.
BOT = """([noise,react,days,per])=>{let z=7;const R=()=>{z=z*16807%2147483647;return z/2147483647},out=[],N=()=>Math.sqrt(-2*Math.log(R()+1e-9))*Math.cos(6.283*R());
 for(let d=1;d<=days;d++)for(let k=0;k<per;k++){const s=G.start(seedOf(d));let w=react;
  while(s.mode!=='dead'&&s.time<300){if(s.mode==='hang'){w-=G.DT;if(w<=0){let best=null;for(const h of s.t.holds){if(h.gone||h.k==='jelly'||h.y<s.y+.8||h.y>s.y+4.6)continue;const y=h.y+(h.main?.6:0),q=G.shot(s,{x:G.hx(h,s.time+.45),y:h.y},.5);if(q&&(!best||y>best.y))best={...q,y}}
   if(best)G.fling(s,best.p*(1+N()*noise),best.a+N()*noise*1.1);else G.fling(s,2.8,(R()-.5)*.8);w=react*(.7+R()*.6)}}G.step(s)}
  out.push(s.max)}
 out.sort((a,b)=>a-b);return [.1,.5,.9].map(p=>Math.round(out[Math.floor((out.length-1)*p)]))}"""

with sync_playwright() as p:
    b = p.chromium.launch(); errors = []
    def page(w=390, h=760, url=URL):
        q = b.new_context(viewport={"width": w, "height": h}, has_touch=True).new_page()
        q.on("pageerror", lambda e: errors.append(str(e)))
        q.goto(url, wait_until="domcontentloaded"); q.evaluate("window.CLIP=1"); q.wait_for_timeout(60)
        return q
    adv = lambda q, s: q.evaluate("s=>{for(let i=0;i<s*60;i++)tick(1/60);render()}", s)

    pg = page()
    bad = pg.evaluate("""()=>{const bad=[];for(let d=1;d<=60;d++){const t=G.tower(seedOf(d));G.extend(t,300);const m=t.holds.filter(h=>h.main);
      for(let i=1;i<m.length;i++)if(!G.shot(m[i-1],m[i],.75))bad.push([d,Math.round(m[i].y)])}return bad}""")
    check("60 days of towers can be climbed to 300 ft", not bad, str(bad[:4]) if bad else "")
    check("everyone gets the same tower each day", pg.evaluate("()=>{const f=()=>{const t=G.tower(seedOf(9));G.extend(t,200);return JSON.stringify(t.holds)};return f()===f()}"))
    new, good = pg.evaluate(BOT, [.16, 1.3, 10, 5]), pg.evaluate(BOT, [.035, .6, 10, 3])
    check("a shaky beginner still gets somewhere", new[1] >= 10, f"10%/50%/90%: {new} ft")
    check("skill matters", good[1] >= 6 * new[1] and new[2] < 90, f"skilled: {good} ft")
    check("early falls land in the basket", pg.evaluate("()=>{const s=G.start(1);G.fling(s,1,2);for(let i=0;i<240;i++)G.step(s);return s.mode==='hang'&&s.hold.k==='basket'}"))
    check("doing nothing after the start gets you boiled", pg.evaluate("()=>{const s=G.start(1);G.fling(s,1,2);for(let i=0;i<9000;i++)G.step(s);return s.mode==='dead'}"))

    q = pg.evaluate("G.shot(hero,hero.t.holds.find(h=>h.main&&h.y>1))"); u = pg.evaluate("u")
    pg.mouse.move(200, 450); pg.mouse.down()
    pg.mouse.move(200 - math.sin(q["a"]) * q["p"] / .95 * u, 450 + math.cos(q["a"]) * q["p"] / .95 * u, steps=4); pg.mouse.up(); adv(pg, 1.2)
    check("pulling back and letting go climbs", pg.evaluate("hero.y>1.5"), pg.evaluate("Math.round(hero.y*10)/10"))
    pg.evaluate("hero.boil=hero.y-1"); adv(pg, 6)
    t = pg.inner_text("#panel")
    check("getting boiled shows the check", "ft" in t and "Again" in t and "BOILED" in t)
    check("the best height is saved", pg.evaluate("save.days[DAY].tries===1&&save.days[DAY].best>=1"))
    pg.click("#again"); adv(pg, .1)
    check("again restarts at once", pg.evaluate("!over&&hero.max===0&&$('panel').hidden"))
    d = page(url=URL + "#beat-137"); d.evaluate("over=true;finish();wait=.01"); adv(d, .2)
    check("dare link works", "137 ft" in d.inner_text("#panel"))
    for w, h in [(360, 560), (720, 800), (1280, 800)]:
        q2 = page(w, h); adv(q2, .2)
        check(f"fits {w}x{h}", q2.evaluate("document.documentElement.scrollWidth<=innerWidth"))
    check("no page errors", not errors, "; ".join(errors))
    b.close()

print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED")
sys.exit(bool(fails))
