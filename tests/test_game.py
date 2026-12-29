"""Checks every change must pass. Run: python tests/test_game.py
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

# Pretend players are programs, not people. This one always goes to the nearest snack it can reach.
BOT = """(days)=>{const out=[];for(let d=1;d<=days;d++)for(let t=0;t<3;t++){const s=G.start(G.table(d,t)),p=s.T.p;
 while(s.state==='play'){let b=null;const a=p[s.o.at(-1)];p.forEach((q,i)=>{if(!G.no(s,i)&&(b===null||G.dist(a,q)<G.dist(a,p[b])))b=i});if(b===null){if(!G.undo(s)){s.state='stuck'}else{s.state='stuck'}break}G.move(s,b)}
 out.push([t,s.state,G.points(s)])}return out}"""

with sync_playwright() as p:
    b = p.chromium.launch(); errors = []
    def page(w=390, h=760, url=URL):
        q = b.new_context(viewport={"width": w, "height": h}, has_touch=True).new_page()
        q.on("pageerror", lambda e: errors.append(str(e)))
        q.goto(url, wait_until="domcontentloaded"); q.evaluate("window.CLIP=1"); q.wait_for_timeout(60)
        return q
    adv = lambda q, s: q.evaluate("s=>{for(let i=0;i<s*60;i++)tick(1/60);render()}", s)
    shot = lambda q, n: SHOTS and q.screenshot(path=str(SHOTS / f"{n}.png"))
    def tap(q, i):
        x, y = q.evaluate("i=>[ox+S.T.p[i].x*u,oy+S.T.p[i].y*u]", i); q.mouse.click(x, y)

    pg = page(); adv(pg, .2); shot(pg, "1-start")
    ok = pg.evaluate("""()=>{const perm=(a)=>a.length<2?[a]:a.flatMap((x,i)=>perm([...a.slice(0,i),...a.slice(i+1)]).map(r=>[x,...r]));
      for(let d=1;d<=12;d++)for(const t of[0,1]){const T=G.table(d,t),n=T.p.length-1,m=Math.min(...perm(T.p.map((_,i)=>i).slice(1,-1)).map(o=>G.length(T.p,[0,...o,n])));if(Math.abs(m-T.best.len)>1e-6)return[d,t]}return true}""")
    check("the best trail really is the shortest, tried every order", ok is True, ok if ok is not True else "")
    ok = pg.evaluate("""()=>{for(let d=1;d<=120;d++)for(let t=0;t<3;t++){const s=G.start(G.table(d,t));for(const i of s.T.best.order.slice(1)){const w=G.move(s,i);if(w)return[d,t,w]}if(s.state!=='out'||G.points(s)!==100)return[d,t,s.state]}return true}""")
    check("120 days of tables can be done perfectly", ok is True, ok if ok is not True else "")
    check("everyone gets the same table", pg.evaluate("JSON.stringify(G.table(5,2))===JSON.stringify(G.table(5,2))&&JSON.stringify(G.table(5,2))!==JSON.stringify(G.table(6,2))"))
    out = pg.evaluate(BOT, 60)
    for t in range(3):
        r = [x for x in out if x[0] == t]; won = [x[2] for x in r if x[1] == "out"]
        print(f"     nearest-first player, table {t+1}: gets out {len(won)*100//len(r)}%, average {sum(won)//max(1,len(won))} points when out")
    third = [x for x in out if x[0] == 2]
    check("the obvious way is not good enough on table 3", sum(x[2] for x in third) / len(third) < 65)
    check("the obvious way usually works on table 1", sum(x[1] == "out" for x in out if x[0] == 0) >= 36)

    order = pg.evaluate("S.T.best.order"); D = order[-1]
    tap(pg, D); check("the door waits for every snack", "Snacks first" in pg.inner_text("#say"))
    tap(pg, order[1]); check("tapping a snack butters to it", pg.evaluate("S.o.length") == 2)
    pg.click("#undo"); check("one scrape back", pg.evaluate("S.o.length===1&&S.undo===0") and pg.is_disabled("#undo"))
    for i in order[1:-1]: tap(pg, i)
    adv(pg, .6); shot(pg, "2-trail"); tap(pg, D); adv(pg, .7); shot(pg, "3-slide"); adv(pg, 5); shot(pg, "4-check")
    check("a perfect trail scores 100", pg.evaluate("save.days[DAY].r[0].p") == 100 and "PERFECT" in pg.inner_text("#panel"))
    pg.click("#next"); adv(pg, .2); check("on to table 2", pg.evaluate("n") == 1)
    pg.evaluate("()=>{S.used=S.T.butter-.01;pick(S.T.best.order[1])}"); adv(pg, 1.2); shot(pg, "5-dry"); adv(pg, 5)
    check("running out of butter boils him", "BOILED" in pg.inner_text("#panel") and pg.evaluate("save.days[DAY].r[1].p") == 0); shot(pg, "6-boiled")
    pg.click("#next"); adv(pg, .2); shot(pg, "7-table3")
    pg.evaluate("()=>{for(const i of G.nearest(S.T.p).slice(1))if(S.state==='play')pick(i);if(S.state==='play'){S.state='stuck';slide()}}"); adv(pg, 9)
    pg.click("#next"); pg.wait_for_timeout(80); t = pg.inner_text("#panel"); shot(pg, "8-day")
    check("the day adds up", "of 300" in t and "Dare a friend" in t and pg.evaluate("sum(rec())===rec().r.reduce((a,x)=>a+x.p,0)&&rec().r.length===3"))
    check("the shared text gives no answers away", "wasted" in pg.evaluate("text()") or "boiled" in pg.evaluate("text()"))
    pg.click("#more"); adv(pg, .2); check("practice doesn't change the score", pg.evaluate("!real&&rec().r.length===3"))
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_timeout(200); check("a finished day is still finished after a reload", "of 300" in pg.inner_text("#panel"))
    d = page(url=URL + "#beat-137"); d.evaluate("()=>{rec().r=[{p:60,w:12},{p:60,w:12},{p:60,w:12}];day()}")
    check("dare link works", "137, beaten" in d.inner_text("#panel"))
    k = page(); k.keyboard.press("ArrowRight"); k.keyboard.press("Enter"); check("keyboard works", k.evaluate("S.o.length") == 2)
    for w, h in [(360, 560), (720, 800), (1280, 800)]:
        q = page(w, h); adv(q, .2); shot(q, f"9-{w}")
        check(f"fits {w}x{h}", q.evaluate("document.documentElement.scrollWidth<=innerWidth&&oy+u*(G.H)<ch-50"))
    check("no page errors", not errors, "; ".join(errors))
    b.close()

print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED")
sys.exit(bool(fails))
