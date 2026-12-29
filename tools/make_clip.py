"""Film the real game as a vertical clip with its own sound.

    python tools/make_clip.py NAME OUT.mp4 [--stills DIR]

Edit CLIPS below: the line at the top, the day in days.js, then the two stops to play and how.
map takes the wrong place he taps, as [longitude, latitude]. say takes 1 for right. table takes 2 lovely, 1 fine, 0 rude.
Needs playwright, numpy and ffmpeg."""
import pathlib, subprocess, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright

CLIPS = {
    "pizza": ("Bet you miss<br>the first one.", 6, [("map", [-155.6, 19.7]), ("say", 1)]),
    "panama": ("Panama hats are<br>from Panama, right?", 1, [("map", [-80.1, 8.6]), ("table", 0)]),
    "kiwi": ("Bet you'd tap<br>New Zealand.", 5, [("map", [175.6, -38.6]), ("say", 1)]),
}
FPS, W, H, SCALE = 30, 540, 960, 2
ROOT = pathlib.Path(__file__).resolve().parent.parent

# Timers, animations and sounds all run on the clip's own clock, so a slow computer films the same thing.
SETUP = """window.CLIP=1;window.T_=0;window.Q=[];window.LOG=[];let id=1;window.setTimeout=(f,ms=0)=>{Q.push([T_+ms/1000,f,id]);return id++};window.clearTimeout=i=>{Q=Q.filter(q=>q[2]!==i)};window.requestAnimationFrame=()=>0;"""
STAGE = """([top,day,kinds])=>{
  const s=document.createElement('style');s.textContent=`html,body{background:#ffcf3a}#game{position:absolute;top:150px;height:700px;left:0;right:0;max-width:none}#sound,#pips{display:none!important}*:focus,*:focus-visible{outline:none!important}#where{font-size:36px}#q{font-size:25px;padding:13px 18px 15px}.pic{width:104px;height:100px}.pic img{max-height:100px}.opt,.spot{font-size:24px;min-height:62px;padding-left:58px}.opt:before,.spot:before{left:20px}#after p{font-size:24px;line-height:1.3}#hold{height:112px}#item{width:130px;height:112px;margin-left:-65px}.slip{font-size:26px}#stamp{font-size:72px}#stamp.hi2{font-size:52px}button{font-size:25px;min-height:60px;border-radius:32px}.spot,.opt{border-radius:5px}#hook{position:absolute;left:24px;right:20px;top:26px;height:112px;display:grid;align-items:center;font:900 47px/1.02 Besley,serif;letter-spacing:-.035em;color:#17130f}#finger{pointer-events:none;position:absolute;width:54px;height:54px;margin:-27px;border-radius:50%;background:#ffffff88;border:3px solid #17130f;opacity:0;z-index:9}#end{position:absolute;inset:0;display:none;background:#ffcf3a;color:#17130f;font:700 27px/1.3 Besley,serif;z-index:20}#end b{position:absolute;left:34px;right:20px;top:70px;font:900 88px/.95 Besley,serif;letter-spacing:-.045em}#end span{position:absolute;left:36px;bottom:150px;width:270px}#end canvas{position:absolute;left:auto;top:auto;right:-6px;bottom:110px;width:300px;height:460px}`;document.head.append(s);
  document.body.insertAdjacentHTML('beforeend',`<div id="hook">${top}</div><div id="finger"></div><div id="end"><b>How worldly are you?</b><span>Five new stops every day. It's free.<br><br>butterclawgame .github.io</span><canvas width="900" height="1380"></canvas></div>`);
  {const k=c;c=document.querySelector('#end canvas').getContext('2d');clock=0;c.translate(450,690);c.scale(390,390);crawfish(0,0,.09);c=k}
  tone=(f0,f1,sec,vol,type='sine',at=0)=>LOG.push([T_+at,f0,f1,sec,vol,type]);today=()=>day;save.days={};save.got={};STOPS.splice(0,5,...kinds,...['map','say','table','hello','number'].filter(k=>!kinds.includes(k)));open();stop();size()}"""
STEP = """dt=>{T_+=dt;const due=Q.filter(q=>q[0]<=T_);Q=Q.filter(q=>q[0]>T_);due.forEach(q=>q[1]());tick(dt);for(const a of document.getAnimations()){a.pause();a.__t=(a.__t??-dt*1000)+dt*1000;const e=a.effect.getComputedTiming().endTime;if(a.__t>=e&&e<1e7)a.finish();else a.currentTime=a.__t}render()}"""

def sound(events, length, path):
    sr = 44100; out = np.zeros(int(sr * (length + 1)))
    for at, f0, f1, sec, vol, kind in events:
        n = int(sr * sec); t = np.arange(n) / sr; f = f0 * (max(f1, 1) / f0) ** (t / sec); ph = 2 * np.pi * np.cumsum(f) / sr
        w = {"sine": np.sin(ph), "square": np.sign(np.sin(ph)) * .55, "triangle": 2 / np.pi * np.arcsin(np.sin(ph)), "sawtooth": (ph / np.pi % 2 - 1) * .55}[kind]
        env = np.minimum(1, t / .012) * (.0008 ** (t / sec)); i = int(at * sr); out[i:i + n] += (w * env * vol)[:max(0, len(out) - i)]
    out = out[:int(sr * length)]; out = np.tanh(out / max(.01, np.abs(out).max()) * 1.25) * .8
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())

def main(name, out, stills=None):
    top, day, stops = CLIPS[name]; out = pathlib.Path(out); frames = 0
    with sync_playwright() as p:
        pg = p.chromium.launch().new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE); pg.add_init_script(SETUP)
        errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded"); pg.evaluate("Promise.all([document.fonts.load('900 40px Besley'),...['crawfish',...Object.keys(HOST),...FILES].map(k=>(img(k),PIC[k].decode().catch(()=>0)))]).then(()=>1)"); pg.evaluate(STAGE, [top, day, [s[0] for s in stops]])
        ff = None if stills else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(out) + ".silent.mp4"], stdin=subprocess.PIPE)
        where = [W * .8, H * .75]
        def film(sec, still=None):
            nonlocal frames
            for i in range(round(sec * FPS)):
                pg.evaluate(STEP, 1 / FPS); frames += 1
                if ff: ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            if stills and still: pg.screenshot(path=str(pathlib.Path(stills) / f"{name}-{still}.png"))
        def finger(x, y, on=1): pg.evaluate("([x,y,o])=>{const f=$('finger').style;f.left=x+'px';f.top=y+'px';f.opacity=o}", [x, y, on])
        def go(x, y, sec=.6, drag=False):
            x0, y0 = where; k = max(1, round(sec * FPS))
            for i in range(1, k + 1):
                e = i / k; e = e * e * (3 - 2 * e); a, b = x0 + (x - x0) * e, y0 + (y - y0) * e; finger(a, b)
                if drag: pg.mouse.move(a, b)
                film(1 / FPS)
            where[:] = [x, y]
        def tap(sel=None, at=None, sec=.6):
            if sel: r = pg.locator(sel).bounding_box(); at = [r["x"] + r["width"] / 2, r["y"] + r["height"] / 2]
            go(*at, sec); pg.mouse.click(*at); film(.2)
        for k, (kind, how) in enumerate(stops):
            film(1.5, f"{k}a")
            if kind == "map":
                for _ in range(2):
                    x, y = pg.evaluate("p=>toScreen(p)", how); r = pg.locator("#cv").bounding_box(); tap(at=[r["x"] + max(20, min(W - 20, x)), r["y"] + y], sec=.7); film(.75)
                film(.1, f"{k}b"); tap("#lock", sec=.45)
            if kind == "say": tap(f".opt >> nth={pg.evaluate('T.say.a.findIndex(a=>a[1])')}")
            if kind == "table":
                r = pg.locator("#item").bounding_box(); go(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2, .35); pg.mouse.move(*where); pg.mouse.down()
                r = pg.locator(f".spot >> nth={pg.evaluate('s=>D.m[T.table[1]].a.findIndex(a=>a[1]===s)', how)}").bounding_box(); go(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2, .7, True); pg.mouse.up(); film(.3)
            finger(0, 0, 0); film(3.0, f"{k}c"); r = pg.locator("#next").bounding_box(); where[:] = [r["x"] + r["width"] / 2, r["y"] + 20]
            if k == 0 or kind == "table": pg.evaluate("$('next').click()")
            if kind == "table" and how == 0: film(.4, "fly"); film(1.2, "out")
        pg.evaluate("()=>{$('end').style.display='grid';LOG.push([T_,523,523,.25,.13,'triangle'],[T_+.09,784,784,.35,.13,'triangle'])}"); film(2.0, "end")
        log = pg.evaluate("LOG")
    if errors: sys.exit("page errors: " + "; ".join(errors))
    print(f"{name}: {frames / FPS:.1f} s, {len(log)} sounds")
    if not ff: return
    ff.stdin.close()
    if ff.wait(): sys.exit("ffmpeg failed")
    wav = pathlib.Path(str(out) + ".wav"); sound(log, frames / FPS, wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out) + ".silent.mp4", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    wav.unlink(); pathlib.Path(str(out) + ".silent.mp4").unlink()

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[a.index("--stills") + 1] if "--stills" in a else None)
