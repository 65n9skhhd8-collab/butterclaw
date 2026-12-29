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
    def page(w=390, h=760, url=URL, day=1, **k):
        q = b.new_context(viewport={"width": w, "height": h}, has_touch=True, reduced_motion="reduce", **k).new_page()
        q.on("pageerror", lambda e: errors.append(str(e)))
        q.goto(url, wait_until="domcontentloaded"); q.wait_for_timeout(120)
        q.evaluate("d=>{window.CLIP=1;today=()=>d;save.days={};save.got={};open()}", day); q.wait_for_timeout(40)
        return q
    go = lambda q: q.locator("#go").count() and q.locator("#go").is_visible() and q.click("#go")
    adv = lambda q, s=.6: q.evaluate("s=>{for(let i=0;i<s*60;i++)tick(1/60);render()}", s)
    shot = lambda q, n: SHOTS and q.screenshot(path=str(SHOTS / f"{n}.png"))
    pts = lambda q: q.evaluate("rec().s")
    fits = lambda q: q.evaluate("[...document.querySelectorAll('#play>*,#top>*:not([hidden])')].every(e=>{const r=e.getBoundingClientRect(),g=$('game').getBoundingClientRect();return r.left>=g.left-1&&r.right<=g.right+1&&r.bottom<=g.bottom+1&&r.top>=0})")
    def play(q, stop, good=True):
        """Do one stop the way a person would. Good means full marks."""
        if stop == "map":
            q.evaluate("g=>{const l=PLACE[T.map.at[0]];VT=null;V=clampV({x:l.mid[0],y:l.mid[1],z:fitZ()*4})}", good); adv(q, .1)
            at = q.evaluate("g=>g?toScreen(PLACE[T.map.at[0]].mid):[Math.min(cw-30,cw/2+170),90]", good); bx = q.locator("#cv").bounding_box()
            q.mouse.click(bx["x"] + at[0], bx["y"] + at[1]); q.click("#lock")
        if stop == "say":
            i = q.evaluate("T.say.a.findIndex(a=>a[1])"); o = q.locator(".opt")
            if good: o.nth(i).click()
            else: o.nth((i + 1) % 3).click(); o.nth((i + 2) % 3).click()
        if stop == "table": q.click(f".spot[data-i='{q.evaluate('s=>D.m[T.table[1]].a.findIndex(a=>a[1]===s)', 2 if good else 0)}']"); q.wait_for_timeout(60)
        if stop == "hello":
            for i in range(3): q.click(f".chip[data-l='{q.evaluate('i=>T.hello[i][1]', i if good else (i + 1) % 3)}']"); q.locator(".hi div").nth(i).click()
            q.click("#lock")
        if stop == "number": q.evaluate("g=>{const s=$('slide');s.value=g?T.number.n:(T.number.n-T.number.min>T.number.max-T.number.n?T.number.min:T.number.max);s.oninput()}", good); q.click("#lock")
        adv(q)

    pg = page()
    bad = pg.evaluate("""()=>{const bad=[],https=u=>/^https:/.test(u||'');DINNERS.forEach(d=>{if(!HOST[d.host])bad.push(d.id+': no host');if(!FOOD[d.food])bad.push(d.id+': no food');if(!ISO[d.id])bad.push(d.id+': no country code');for(const m of d.m){const s=m.a.map(a=>a[1]);if(!ICON[m.item])bad.push(d.id+': no drawing for '+m.item);if(m.a.length!==3||s.filter(x=>x===2).length!==1||!s.includes(0))bad.push(d.id+': '+m.q);if(!https(m.src))bad.push(d.id+': no source for '+m.q);if(m.q.length>84)bad.push('too long: '+m.q)}});
      DAYS.forEach((d,i)=>{const n='day '+(i+1)+': ',t=DINNERS.find(x=>x.id===d.table[0]);if(!t||!t.m[d.table[1]])bad.push(n+'no such dinner');for(const k of['map','say','number']){const q=d[k];if(!ICON[q.pic])bad.push(n+'no drawing '+q.pic);if(!https(q.src))bad.push(n+'no source for '+k);if(!q.fact||q.fact.length>95)bad.push(n+k+' fact too long');if(q.q.length>96)bad.push(n+k+' question too long')}
      for(const c of[...d.map.at,d.say.at,d.number.at,...d.hello.map(h=>h[2])])if(!PLACE[c])bad.push(n+'not on the map: '+c);if(d.say.a.filter(a=>a[1]).length!==1||new Set(d.say.a.map(a=>a[0])).size!==3)bad.push(n+'saying answers');if(new Set(d.hello.map(h=>h[1])).size!==3||[...d.chips].sort().join()!==d.hello.map(h=>h[1]).sort().join())bad.push(n+'hello');
      const u=d.number;if(!(u.n>=u.min&&u.n<=u.max))bad.push(n+'number out of range');if(G.number(Math.round((u.min+u.max)/2),u)>=12)bad.push(n+'leaving the slider alone scores too well');if(d.chips.every((x,j)=>x===d.hello[j][1]))bad.push(n+'hello is already in order')});
      if(new Set(DAYS.map(d=>d.say.q)).size!==DAYS.length||new Set(DAYS.map(d=>d.map.q)).size!==DAYS.length||new Set(DAYS.map(d=>d.table.join())).size!==DAYS.length)bad.push('a question is used twice');return bad}""")
    check("every question is complete and has a source", not bad, " | ".join(bad))
    lost = pg.evaluate("Promise.all(['crawfish',...Object.keys(HOST),...FILES].map(k=>(img(k),PIC[k].decode().then(()=>'',()=>k)))).then(a=>a.filter(Boolean))"); check("every drawing is there", not lost, lost)
    adv(pg); shot(pg, "0-start"); go(pg)
    for i, s in enumerate(["map", "say", "table", "hello", "number"]):
        check(f"{s} stop opens and fits", pg.evaluate("state") == s and fits(pg)); shot(pg, f"{i+1}-{s}")
        play(pg, s); check(f"{s} can be aced", pts(pg)[-1] == 20 and len(pts(pg)) == i + 1, pts(pg)); shot(pg, f"{i+1}-{s}-done"); pg.click("#next"); pg.wait_for_timeout(40)
    check("a perfect day is 100", pg.inner_text("#total").startswith("100") and "Citizen of the world" in pg.inner_text("#card")); shot(pg, "6-end")
    check("countries get colored in", pg.evaluate("Object.keys(save.got).length") >= 5, pg.evaluate("Object.keys(save.got).length"))
    t = pg.evaluate("text()"); check("shared text gives nothing away", "100 out of 100" in t and t.count("\U0001F7E9") == 5 and not any(w in t for w in ["Ecuador", "cow", "Greek", "108"]), t.replace("\n", " / "))
    check("the share picture draws", pg.evaluate("(()=>{const o=picture(),d=o.getContext('2d').getImageData(0,0,1080,1350).data,s=new Set;for(let i=0;i<d.length;i+=40004)s.add(d[i]+','+d[i+1]+','+d[i+2]);return o.width===1080&&s.size>4&&c===cv.getContext('2d')})()"))
    if SHOTS: pg.evaluate("()=>{const o=picture();o.style.cssText='position:fixed;inset:0;width:390px;z-index:99';document.body.append(o)}"); shot(pg, "7-picture")

    pg = page(); go(pg)
    for s in ["map", "say", "table", "hello", "number"]:
        play(pg, s, False)
        if s == "table": check("rude gets the red stamp", pg.inner_text("#stamp") == "Rude!")
        pg.click("#next")
        if s == "table": pg.wait_for_timeout(30); check("and out the window he goes", pg.evaluate("me.fly===true||hole===1")); pg.wait_for_timeout(150); check("then the trip goes on", pg.evaluate("state") == "hello")
    check("a terrible day still ends", pg.evaluate("state") == "end" and sum(pts(pg)) < 25, pts(pg)); shot(pg, "8-bad")
    pg.evaluate("open()"); check("a finished day stays finished", pg.evaluate("state") == "end" and len(pts(pg)) == 5)

    pg = page(); pg.evaluate("window.seen=[];window.goatcounter={count:o=>seen.push(o.path)}"); go(pg)
    for s in ["map", "say", "table", "hello", "number"]: play(pg, s); pg.click("#next"); pg.wait_for_timeout(30)
    pg.click("#share"); check("the visitor counter hears each step once", pg.evaluate("seen") == ["start", "stop-1", "stop-2", "stop-3", "stop-4", "stop-5", "score-90s", "share"], pg.evaluate("seen"))
    check("and stays quiet off the real site", pg.evaluate("!document.querySelector('script[src*=\"zgo.at\"]')&&!hits.length"))
    pg = page(); check("someone new lands in the first question", pg.evaluate("state") == "map" and pg.locator("#intro").is_visible() and pg.locator("#q").is_visible()); shot(pg, "0-new")
    box = pg.evaluate("[$('intro').getBoundingClientRect().bottom,mapH/2-55*V.z*TALL]"); check("the title stays clear of the land", box[0] < box[1] + 40, box)
    pg.mouse.click(100, 300); check("the first tap clears the title", pg.locator("#intro").is_hidden())
    pg = page(day=3); pg.evaluate("save.days[1]={s:[20,20,20,20,20]};save.days[2]={s:[]};save.days[3]={s:[20,20,20,20,20]};open()")
    check("a missed day can be played", "Play day 2" in pg.inner_text("#card") and pg.evaluate("streak()") == 1); shot(pg, "9-missed"); pg.click("#old")
    for s in ["map", "say", "table", "hello", "number"]: play(pg, s); pg.click("#next"); pg.wait_for_timeout(30)
    check("it counts for that day, not for the streak", pg.evaluate("[DAY,streak(),rec().late]") == [2, 1, 1] and "#2" in pg.evaluate("text()")); pg.click("#now"); check("and leads back to today", pg.evaluate("DAY") == 3 and pg.evaluate("state") == "end" and pg.locator("#old").count() == 0)
    pg = page(day=2); go(pg); play(pg, "map"); pg.evaluate("n=0;home()"); check("leaving halfway picks up where you were", "stop 2 of 5" in pg.inner_text("#card")); go(pg); check("at the next stop", pg.evaluate("state") == "say")
    i = pg.evaluate("T.say.a.findIndex(a=>a[1])"); pg.locator(".opt").nth((i + 1) % 3).click(); pg.locator(".opt").nth(i).click(); check("second try is worth half", pts(pg)[-1] == 10); pg.click("#next")
    it = pg.locator("#item").bounding_box(); sp = pg.locator(f".spot[data-i='{pg.evaluate('D.m[T.table[1]].a.findIndex(a=>a[1]===2)')}']").bounding_box()
    pg.mouse.move(it["x"] + 50, it["y"] + 50); pg.mouse.down(); pg.mouse.move(it["x"] + 60, it["y"] + 60, steps=3); pg.mouse.up(); check("letting go nowhere does nothing", len(pts(pg)) == 2)
    pg.mouse.move(it["x"] + 50, it["y"] + 50); pg.mouse.down(); pg.mouse.move(sp["x"] + 40, sp["y"] + 40, steps=6); pg.mouse.up(); pg.wait_for_timeout(60); check("dragging to the table works", pts(pg)[-1] == 20); pg.click("#next")
    for i in range(3):
        a = pg.locator(f".chip[data-l='{pg.evaluate('i=>T.hello[i][1]', i)}']").bounding_box(); z = pg.locator(".hi div").nth(i).bounding_box()
        pg.mouse.move(a["x"] + 20, a["y"] + 20); pg.mouse.down(); pg.mouse.move(z["x"] + z["width"] - 40, z["y"] + 25, steps=6); pg.mouse.up(); pg.wait_for_timeout(80)
    pg.click("#lock"); check("dragging names to hellos works", pts(pg)[-1] == 20, pts(pg))

    pg = page(); go(pg); pg.locator("#cv").focus()
    for k in ["ArrowLeft"] * 3 + ["Enter"]: pg.keyboard.press(k)
    check("the map works by keyboard", len(pts(pg)) == 1)
    pg = page(); go(pg); z0 = pg.evaluate("V.z"); pg.mouse.click(100, 230); adv(pg, 2); check("first tap moves closer", pg.evaluate("V.z") > z0 * 3)
    x0 = pg.evaluate("V.x"); keep = pg.evaluate("pin.join()"); pg.mouse.move(200, 250); pg.mouse.down(); pg.mouse.move(120, 250, steps=5); pg.mouse.up(); check("dragging moves the map, not the pin", pg.evaluate("V.x") > x0 and pg.evaluate("pin.join()") == keep)
    check("distances are right", pg.evaluate("(()=>{const a=distance([2.35,48.85],['FRA']).km,b=distance([-0.1,51.5],['FRA']).km,c=distance([-90,30],['JPN']).km;return a===0&&b>90&&b<220&&c>9500&&c<11800})()"))
    check("one trip a day from December 29", pg.evaluate("(()=>G.day(1)===DAYS[0]&&G.day(DAYS.length+1)===DAYS[0])()"))
    pg = page(); pg.evaluate("save.days[1]={s:[1,1,1,1]};stop()"); pg.wait_for_timeout(120); same = pg.evaluate("pile.n===+$('slide').value"); pg.evaluate("()=>{$('slide').value=5;$('slide').oninput()}")
    check("the pile matches the guess", same and pg.evaluate("pile.n") == 5 and pg.evaluate("pile.img.naturalWidth>0"))
    d = page(url=URL + "#d1-74"); check("a friend's link sets the score to beat", "got 74" in d.inner_text("#intro")); d = page(url=URL + "#d1-999"); check("a silly link is ignored", "999" not in d.inner_text("#intro"))

    for w, h in [(360, 560), (375, 667), (414, 896), (768, 1024), (1280, 800)]:
        worst = []
        for day in range(1, pg.evaluate("DAYS.length") + 1):
            q = page(w, h, day=day); go(q)
            for s in ["map", "say", "table", "hello", "number"]:
                if not fits(q) or q.evaluate("tableY") < 100: worst.append(f"{day} {s}")
                play(q, s)
                if not fits(q): worst.append(f"{day} {s} answer")
                if pts(q)[-1] != 20: worst.append(f"{day} {s} scored {pts(q)[-1]}")
                if w == 360 and day == 1: shot(q, f"small-{s}")
                q.click("#next")
            q.context.close()
        check(f"every day fits and can be aced at {w}x{h}", not worst, " | ".join(worst))
    check("no page errors", not errors, " | ".join(errors[:3])); b.close()

print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED: " + ", ".join(fails)); sys.exit(bool(fails))
