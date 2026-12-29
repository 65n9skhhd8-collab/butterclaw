"""Film the real game as a vertical clip with its own sound.

    python tools/make_clip.py COUNTRY OUT.mp4 [--stills DIR]

Edit CLIPS below: the line at the top, then which moments to play (by number, 0 to 3) and how each goes
(2 lovely, 1 fine, 0 rude). Two rude ones end at the window. Needs playwright, numpy and ffmpeg."""
import pathlib, subprocess, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright

CLIPS = {
    "japan": ("Dinner in Japan.<br>Don't get thrown out.", [(1, 0), (0, 2), (3, 0)]),
    "italy": ("Dinner in Italy.<br>Don't get thrown out.", [(0, 0), (2, 2), (3, 0)]),
    "france": ("Dinner in France.<br>Don't get thrown out.", [(0, 0), (3, 0)]),
}
FPS, W, H, SCALE = 30, 540, 960, 2
ROOT = pathlib.Path(__file__).resolve().parent.parent

# Timers, animations and sounds all run on the clip's own clock, so a slow computer films the same thing.
SETUP = """window.CLIP=1;window.T=0;window.Q=[];window.LOG=[];let id=1;window.setTimeout=(f,ms=0)=>{Q.push([T+ms/1000,f,id]);return id++};window.clearTimeout=i=>{Q=Q.filter(q=>q[2]!==i)};window.requestAnimationFrame=()=>0;"""
STAGE = """([id,top,list])=>{
  const s=document.createElement('style');s.textContent=`html,body{background:#1c1411}#game{position:absolute;top:128px;height:690px;left:0;right:0;max-width:none}#sound{display:none}*:focus,*:focus-visible{outline:none!important}#q{font-size:27px;padding:13px 14px 14px}.spot{font-size:23px;min-height:124px;line-height:1.12}#after p{font-size:26px;line-height:1.2}#hold{height:140px}#item{width:128px;height:128px;margin-left:-64px}#where{font-size:46px}#stamp{top:17%;font-size:92px}#strikes i{width:44px;height:44px;font-size:32px}#hook{position:absolute;left:22px;right:22px;top:46px;height:76px;display:grid;place-items:center;text-align:center;font:400 37px/1.04 Anton,Impact,sans-serif;color:#ffd53d;text-wrap:balance}#finger{position:absolute;width:54px;height:54px;margin:-27px;border-radius:50%;background:#ffffff66;border:4px solid #fff;box-shadow:0 0 0 3px #1c1411;opacity:0;z-index:9}#foot{position:absolute;left:0;right:0;top:838px;text-align:center;font:700 23px/1.3 "Fira Sans",sans-serif;color:#fbf6e6}#end{position:absolute;inset:0;display:none;place-content:center;gap:16px;padding:0 44px 130px;text-align:center;background:#1c1411;color:#fbf6e6;font:700 29px/1.25 "Fira Sans",sans-serif;z-index:20}#end b{font:400 92px/1 Anton,Impact,sans-serif;color:#ffd53d}`;document.head.append(s);
  document.body.insertAdjacentHTML('beforeend',`<div id="hook">${top}</div><div id="foot">Would you make it to dessert?</div><div id="finger"></div><div id="end"><b>Worst Guest</b><span>A new country every day.<br>Free, in your browser.</span></div>`);
  tone=(f0,f1,sec,vol,type='sine',at=0)=>LOG.push([T+at,f0,f1,sec,vol,type]);
  const d=DINNERS.find(x=>x.id===id);D={...d,m:list.map(([i])=>d.m[i]).concat(d.m.slice(0,1))};G.dinner=()=>D;save.days={};real=false;runR=[];day=()=>{};reset();moment();size()}"""
STEP = """dt=>{T+=dt;const due=Q.filter(q=>q[0]<=T);Q=Q.filter(q=>q[0]>T);due.forEach(q=>q[1]());tick(dt);for(const a of document.getAnimations()){a.pause();a.__t=(a.__t??-dt*1000)+dt*1000;const e=a.effect.getComputedTiming().endTime;if(a.__t>=e&&e<1e7)a.finish();else a.currentTime=a.__t}render()}"""

def sound(events, length, path):
    sr = 44100; out = np.zeros(int(sr * (length + 1)))
    for at, f0, f1, sec, vol, kind in events:
        n = int(sr * sec); t = np.arange(n) / sr; f = f0 * (max(f1, 1) / f0) ** (t / sec); ph = 2 * np.pi * np.cumsum(f) / sr
        w = {"sine": np.sin(ph), "square": np.sign(np.sin(ph)) * .55, "triangle": 2 / np.pi * np.arcsin(np.sin(ph)), "sawtooth": (ph / np.pi % 2 - 1) * .55}[kind]
        env = np.minimum(1, t / .012) * (.0008 ** (t / sec)); i = int(at * sr); out[i:i + n] += (w * env * vol)[:max(0, len(out) - i)]
    out = out[:int(sr * length)]; out = np.tanh(out / max(.01, np.abs(out).max()) * 1.25) * .8
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes((out * 32767).astype("<i2").tobytes())

def main(country, out, stills=None):
    top, moments = CLIPS[country]; out = pathlib.Path(out); frames = 0
    with sync_playwright() as p:
        pg = p.chromium.launch().new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE); pg.add_init_script(SETUP)
        errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded"); pg.evaluate("document.fonts.ready.then(()=>1)"); pg.evaluate(STAGE, [country, top, moments])
        ff = None if stills else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(out) + ".silent.mp4"], stdin=subprocess.PIPE)
        def film(sec, name=None):
            nonlocal frames
            for i in range(round(sec * FPS)):
                pg.evaluate(STEP, 1 / FPS); frames += 1
                if ff: ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            if stills and name: pg.screenshot(path=str(pathlib.Path(stills) / f"{country}-{name}.png"))
        def finger(x, y, on=1): pg.evaluate("([x,y,o])=>{const f=$('finger').style;f.left=x+'px';f.top=y+'px';f.opacity=o}", [x, y, on])
        for k, (_, score) in enumerate(moments):
            film(1.9 if k == 0 else 1.7, f"{k}a")
            it = pg.locator("#item").bounding_box(); x0, y0 = it["x"] + it["width"] / 2, it["y"] + it["height"] / 2
            sp = pg.locator(f".spot >> nth={pg.evaluate('s=>D.m[n].a.findIndex(a=>a[1]===s)', score)}").bounding_box(); x1, y1 = sp["x"] + sp["width"] / 2, sp["y"] + sp["height"] / 2
            pg.mouse.move(x0, y0); pg.mouse.down(); steps = 20
            for i in range(1, steps + 1):
                e = i / steps; e = e * e * (3 - 2 * e); x, y = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e - np.sin(e * np.pi) * 18
                pg.mouse.move(x, y); finger(x, y); film(1 / FPS)
            film(.25, f"{k}b"); pg.mouse.up(); finger(0, 0, 0); film(.3); film(2.4 if score != 2 else 1.7, f"{k}c"); pg.evaluate("$('next').click()")
        film(.45, "fly"); film(1.55, "out"); pg.evaluate("()=>{$('end').style.display='grid';LOG.push([T,523,523,.25,.13,'triangle'],[T+.09,784,784,.35,.13,'triangle'])}"); film(2.0, "end")
        log = pg.evaluate("LOG")
    if errors: sys.exit("page errors: " + "; ".join(errors))
    print(f"{country}: {frames / FPS:.1f} s, {len(log)} sounds")
    if not ff: return
    ff.stdin.close()
    if ff.wait(): sys.exit("ffmpeg failed")
    wav = pathlib.Path(str(out) + ".wav"); sound(log, frames / FPS, wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out) + ".silent.mp4", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    wav.unlink(); pathlib.Path(str(out) + ".silent.mp4").unlink()

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[a.index("--stills") + 1] if "--stills" in a else None)
