"""Film the real game as a vertical clip with its own sound.

    python tools/make_clip.py NAME OUT.mp4 [--stills DIR]

Edit CLIPS below: the day in texts.js and the wrong country to guess. It opens on his text with no title, because people swipe
within a second. He gets one wrong guess, texts again, and the boot kicks the name at the end. The clip never says where he is, so post it on that day.
Needs playwright, numpy and ffmpeg."""
import pathlib, subprocess, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright

CLIPS = {"italy": (2, "ESP"), "japan": (3, "NPL"), "ethiopia": (4, "GRC")}
FPS, W, H, SCALE = 30, 540, 960, 2
ROOT = pathlib.Path(__file__).resolve().parent.parent

# Timers, animations and sounds all run on the clip's own clock, so a slow computer films the same thing.
SETUP = """window.CLIP=1;window.T_=0;window.Q=[];window.LOG=[];let id=1;window.setTimeout=(f,ms=0)=>{Q.push([T_+ms/1000,f,id]);return id++};window.clearTimeout=i=>{Q=Q.filter(q=>q[2]!==i)};window.requestAnimationFrame=()=>0;"""
STAGE = """day=>{
  const s=document.createElement('style');s.textContent=`html,body{background:#ffd23f}#game{position:absolute;top:150px;height:810px;left:0;right:0;max-width:none}#top{display:none}#chat{grid-template-rows:minmax(0,1fr) auto}#sound,#title,.when,#out,.old{display:none!important}*:focus,*:focus-visible{outline:none!important}#thread{padding:18px 20px 16px;gap:12px}.him,.you{font-size:29px;padding:13px 20px 15px;border-radius:28px;max-width:88%}.dots{padding:20px 22px}.dots i{width:12px;height:12px}#mapbox,.find #cv{height:270px}#ask{padding:14px 16px 16px;gap:12px}#who{height:66px;font-size:27px;border-radius:33px;padding:0 24px}#send{min-height:66px;font-size:27px;border-radius:33px;padding:0 28px}.find #cv{bottom:96px}#stamp{font-size:86px}#hook{position:absolute;left:26px;right:20px;top:20px;height:118px;display:grid;align-items:center;font:900 43px/1.06 Besley,serif;letter-spacing:-.035em;color:#17130f}#end{position:absolute;inset:0;display:none;background:#ffd23f;color:#17130f;font:700 30px/1.3 Besley,serif;z-index:20}#end b{position:absolute;left:34px;right:20px;top:70px;font:900 116px/.92 Besley,serif;letter-spacing:-.05em}#end span{position:absolute;left:36px;bottom:140px;width:280px}#end img{position:absolute;right:4px;bottom:96px;height:400px;transform:rotate(14deg)}#open{position:absolute;inset:0;background:#ffd23f;z-index:30;overflow:hidden;font:900 136px/.86 Besley,serif;letter-spacing:-.055em;color:#17130f}#open div{position:absolute;left:28px;top:250px;transform-origin:0 100%}#open img{position:absolute;height:620px;left:560px;top:330px;transform-origin:85% 0}#open span{position:absolute;left:32px;top:60px;font:700 40px/1.12 Besley;letter-spacing:-.02em}#thread.big .him{font-size:42px;line-height:1.18;padding:22px 28px 25px;border-radius:34px;max-width:96%}#open em{position:absolute;left:32px;bottom:34px;white-space:nowrap;font:900 34px/1.1 Besley;letter-spacing:-.02em}`;document.head.append(s);
  document.body.insertAdjacentHTML('beforeend',`<div id="hook"><span>He got kicked out.<br>What country?</span></div><div id="open" style="display:none"><span>You get five guesses.</span><div id="ko">Kicked<br>Out</div><img src="art/boot.webp"><em>kickedoutgame.github.io</em></div>`);
  tone=(f0,f1,sec,vol,type='sine',at=0)=>LOG.push([T_+at,f0,f1,sec,vol,type]);today=()=>day;save.t={};save.got={};DAY=day;T=pick(day);window.KICK=t=>{const b=document.querySelector('#open img'),k=document.getElementById('ko'),q=Math.min(1,t/.34),e=q*q;b.style.left=560-e*330+'px';b.style.transform=`rotate(${-48+e*70}deg)`;const w=Math.max(0,t-.34);if(w>0&&!window.HIT){window.HIT=1;sfx('kick')}const z=Math.min(1,w*7);k.style.transform=`translate(${-z*10}px,${-z*70+Math.sin(w*40)*14*Math.exp(-w*6)}px) rotate(${-z*9+Math.sin(w*46)*4*Math.exp(-w*6)}deg)`}}"""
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
    day, wrong = CLIPS[name]; out = pathlib.Path(out); frames = 0
    with sync_playwright() as p:
        pg = p.chromium.launch().new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE); pg.add_init_script(SETUP)
        errors = []; pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded"); pg.evaluate("Promise.all([document.fonts.load('900 40px Besley'),]).then(()=>1)"); pg.evaluate(STAGE, day)
        ff = None if stills else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(out) + ".silent.mp4"], stdin=subprocess.PIPE)
        def film(sec, still=None):
            nonlocal frames
            for i in range(round(sec * FPS)):
                pg.evaluate(STEP, 1 / FPS); frames += 1
                if ff: ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            if stills and still: pg.screenshot(path=str(pathlib.Path(stills) / f"{name}-{still}.png"))
        pg.wait_for_timeout(300)
        # Skip ahead to the moment his first clue has landed, so the very first frame is the joke.
        pg.evaluate("chat()")
        for _ in range(400):
            pg.evaluate(STEP, 1 / FPS)
            if pg.evaluate("[...document.querySelectorAll('.him')].some(x=>x.textContent===T.t[0][0])"): break
        for _ in range(12): pg.evaluate(STEP, 1 / FPS)
        pg.evaluate("document.querySelectorAll('.him').forEach(x=>{if(x.textContent!==T.t[0][0]&&!x.matches('.dots'))x.classList.add('old')});$('thread').classList.add('big');T0=T_;LOG=[];sfx(1)")
        film(1 / FPS, "1first"); film(2.9)
        pg.evaluate("id=>choose(id,'list')", wrong); film(.5, "2pick")
        pg.evaluate("$('thread').classList.remove('big');void guess()"); film(1.5, "3no"); film(3.0, "4second")
        pg.evaluate("document.getElementById('open').style.display='block'")
        for i in range(75):
            pg.evaluate('t=>KICK(t)', i / FPS); film(1 / FPS, {8: '5swing', 40: '6end'}.get(i))
        log = pg.evaluate("LOG.map(x=>[x[0]-T0,...x.slice(1)])")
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
