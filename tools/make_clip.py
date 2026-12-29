"""Make a vertical play-along clip (1080x1920, with sound) from the real game.

    python tools/make_clip.py NUMBER OUT.mp4
    python tools/make_clip.py NUMBER OUT.mp4 --stills   (check frames only)

NUMBER picks a pair from tools/clip_questions.json, starting at 1. Those questions are never used in
the daily game, so clips don't spoil a day. Each entry is [question, answer, guess]. Add pairs at the
end, with facts you have checked. Needs playwright, numpy and ffmpeg."""
import json, pathlib, subprocess, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
number, out = int(sys.argv[1]), pathlib.Path(sys.argv[2])
pair = json.loads((ROOT / "tools/clip_questions.json").read_text())[number - 1]
FPS, SR = 30, 44100
CSS = """
html,body{background:#ffc629!important}main{max-width:none;display:block}
header,#hud,#ask,#panel{display:none!important}#stage{position:absolute!important;left:30px!important;top:300px!important;width:480px!important;height:500px!important;overflow:hidden;border-radius:14px}
#cap{position:absolute;left:26px;right:26px;top:84px;height:136px;display:grid;place-content:center;text-align:center;font:400 38px/1.14 Anton,Impact,sans-serif;color:#34100c;text-wrap:balance}
#sub{position:absolute;left:26px;right:26px;top:228px;height:56px;display:grid;place-content:center;text-align:center;font:400 34px/1 Anton,Impact,sans-serif;color:#c4200f}
#card{position:absolute;left:30px;top:470px;width:480px;height:330px;display:none;place-content:center;text-align:center;border-radius:14px;background:#34100cf2;color:#ffc629;font:400 72px/1.05 Anton,Impact,sans-serif}
#card small{display:block;font-size:33px;line-height:1.3;color:#fff1cf;margin-top:12px}"""

def sound(events, length, path):
    a, rng = np.zeros(int(length * SR) + 3 * SR), np.random.default_rng(1)
    def tone(at, f0, f1, sec, vol, decay=5.0, harm=0.0):
        t = np.arange(int(sec * SR)) / SR; ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / sec)) / SR
        w = vol * (np.sin(ph) + harm * np.sin(2 * ph) + harm * .6 * np.sin(3 * ph)) * np.exp(-decay * t) * np.minimum(1, t * 150) * np.minimum(1, (sec - t) * 60)
        i = int(at * SR); a[i:i + len(w)] += w
    for at, k in events:
        if k == "tick": tone(at, 880, 860, .06, .18, 30)
        if k == "go": tone(at, 180, 520, .2, .3)
        if k == "scream": tone(at, 500, 1150, 1.2, .14, .8, .5)
        if k == "boil":
            tone(at, 700, 70, .5, .45, 3)
            for i in range(9): tone(at + .1 + i * .09, rng.uniform(180, 420), 90, .09, .3, 20)
        for i, f in enumerate({"good": [523, 659, 784], "wow": [523, 659, 784, 1047, 1319], "meh": [300, 230]}.get(k, [])):
            tone(at + i * .08, f, f, .4, .22)
    a = np.clip(a[:int(length * SR)], -1, 1)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((a * 32000).astype("<i2").tobytes())

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 540, "height": 960}, device_scale_factor=2, color_scheme="light")
    pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    pg.add_style_tag(content=CSS)
    pg.evaluate("""()=>{window.CLIP=1;result=()=>{};document.body.insertAdjacentHTML('beforeend','<div id="cap"></div><div id="sub"></div><div id="card"></div>')}""")
    pg.wait_for_timeout(200)
    pg.evaluate("()=>{size();clock=0;sounds.length=0}")
    stills, frames, ff = "--stills" in sys.argv, 0, None
    wav, silent = out.with_suffix(".wav"), out.with_name(out.stem + ".silent.mp4")
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
            "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-vf", "scale=out_range=tv,format=yuv420p", str(silent)], stdin=subprocess.PIPE)
    def step(n):
        global frames
        for _ in range(n):
            pg.evaluate("f=>{tick(1/f);render()}", FPS); frames += 1
            if ff: ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
    def still(name):
        if stills: pg.screenshot(path=out.with_name(f"{out.stem}-{name}.jpg"), type="jpeg", quality=92)
    for i, (q, a, g) in enumerate(pair):
        pg.evaluate("([q,a,g])=>{reset();Q={q,a};guess=g;phase='idle';$('card').style.display='none';$('cap').textContent=q}", [q, a, g])
        for left in (3, 2, 1):
            pg.evaluate("n=>{$('sub').textContent='Closest without going over: '+n;sfx('tick')}", left); step(26)
        still(f"{i}a")
        pg.evaluate("g=>{$('sub').textContent='My guess: '+num(g)}", g); step(18)
        pg.evaluate("()=>{run=G.slide(guess,Q.a);at=0;screamed=false;phase='fly';sfx('go')}")
        while pg.evaluate("phase==='fly'"):
            step(1)
            if pg.evaluate("zoom>.93&&!window.seen"): pg.evaluate("window.seen=1"); still(f"{i}b")
        step(12)
        pg.evaluate("()=>{const p=G.score(guess,Q.a),o=guess>Q.a;$('card').style.display='grid';$('card').innerHTML=(o?'Boiled.':p===100?'Bullseye.':p+' points')+`<small>It's ${num(Q.a)}.</small>`}")
        step(48); still(f"{i}c"); pg.evaluate("window.seen=0")
    pg.evaluate("()=>{$('cap').textContent='Think you can do better?';$('sub').textContent='';$('card').innerHTML='Butterclaw<small>Five questions a day.<br>Free. Link in bio.</small>'}")
    step(66); still("end")
    if stills: sys.exit()
    ff.stdin.close()
    if ff.wait(): sys.exit("ffmpeg failed")
    sound([(e[0], e[1]) for e in pg.evaluate("sounds")], frames / FPS, wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "-shortest", str(out)], check=True)
    wav.unlink(); silent.unlink(); print(f"{out}  {frames / FPS:.1f}s")
