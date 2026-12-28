"""Make a vertical gameplay clip (1080x1920, with sound) from the real game.

    python tools/make_clip.py SEED OUT.mp4 ["Opening caption"]
    python tools/make_clip.py SEED OUT.mp4 --stills   (check frames only)

SEED picks a Boss-level table that is not one of the daily ones, so clips never spoil a day.
Use a new SEED for each clip. Needs playwright, numpy and ffmpeg."""
import pathlib, subprocess, sys, wave
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith("--")]
seed, out = int(args[0]), pathlib.Path(args[1])
hook = args[2] if len(args) > 2 else "You're a buttered crawfish.\nDon't get boiled."
FPS, SR = 30, 44100

CSS = """
html,body{margin:0;width:540px;height:960px;overflow:hidden;background:#ffc629!important}
main{display:block;padding:0;max-width:none}.top,#tabs,.how,.acts,#say,#panel{display:none!important}
.play{position:absolute;left:36px;top:262px;width:468px!important}
.butter{font-size:20px;color:#34100c}#sticks i{background:#fffbe6;border-color:#34100c}
#cap{position:absolute;left:24px;right:24px;top:96px;height:150px;display:grid;place-content:center;text-align:center;font:400 43px/1.12 Anton,Impact,sans-serif;color:#34100c;white-space:pre-line}
#card{position:absolute;left:46px;top:272px;width:448px;height:448px;display:none;place-content:center;text-align:center;border-radius:9px;background:#34100cee;color:#ffc629;font:400 84px/1.05 Anton,Impact,sans-serif;white-space:pre-line}
#card small{display:block;font-size:34px;line-height:1.3;color:#fff1cf;margin-top:14px}.bub{animation:none!important}"""

SETUP = """([seed,hook])=>{
  L=G.make('boss',seed);R={won:1,path:[],tries:0,hints:0};
  // shortest way to rescue someone and then get boiled
  let q=[[L.start,0,[]]],seen=new Set(),bad=null;
  while(q.length&&!bad){const[p,m,ds]=q.shift();for(let d=0;d<4;d++){const r=G.slide(L,p,m,d);if(!r.n||r.win)continue;
    if(r.dead){if(m&&ds.length>1){bad=[...ds,d];break}continue}
    const k=r.pos*8+r.mask;if(!seen.has(k)){seen.add(k);q.push([r.pos,r.mask,[...ds,d]])}}}
  bad=bad||[];
  const good=G.solve(L),one=Math.round(1/L.luck),sounds=[],segs=[];let t=0;
  const run=(ds,step,gap)=>{let p=L.start,m=0;const a=[];for(const d of ds){const r=G.slide(L,p,m,d),len=.07+r.n*step;
      a.push({t0:t,t1:t+len,p,r,d});sounds.push(['slide',t,len]);r.got.forEach(([,n])=>sounds.push(['got',t+len*n/r.n]));
      p=r.pos;m=r.mask;t+=len+gap}return a};
  const A0=t;t+=1.0;const A=run(bad,.06,.24);const boil=t-.24;sounds.push(['boil',boil]);t=boil+1.3;
  const B0=t;t+=.6;const B=run(good,.036,.11);const win=t-.11;sounds.push(['win',win]);t=win+2.6;
  document.body.insertAdjacentHTML('beforeend','<div id="cap"></div><div id="card"></div>');
  const cap=$('cap'),card=$('card');let shown=null;
  window.frame=T=>{
    const second=T>=B0,S=second?B:A,key=second?'b':'a';if(shown!==key){shown=key;draw()}
    let p=L.start,x=xy(p),d=0,used=0,got=new Set(),line=[p],scale=1;
    for(const s of S){if(T<s.t0)break;used++;d=s.d;const f=Math.min(1,(T-s.t0)/(s.t1-s.t0)),e=1-(1-f)**1.6,a=xy(s.p),b=xy(s.r.pos);
      x=[a[0]+(b[0]-a[0])*e,a[1]+(b[1]-a[1])*e];s.r.got.forEach(([i,n])=>{if(e>=n/s.r.n-.05)got.add(i)});if(f>=1)line.push(s.r.pos)}
    const end=second?win:boil;if(T>end)scale=Math.max(0,1-(T-end)/.25);
    hero.style.transform=`translate(${x[0]}px,${x[1]}px)`;face.setAttribute('transform',`rotate(${d*90} 50 50) translate(${50-50*scale} ${50-50*scale}) scale(${scale})`);
    L.babies.forEach((_,i)=>$('baby'+i).style.display=got.has(i)?'none':'');
    $('trail').setAttribute('points',[...line.map(q=>xy(q).map(v=>v+50)),[x[0]+50,x[1]+50]].join(' '));
    path=Array(used);meter();
    cap.textContent=second?`Random swiping beats this\\nonce in ${one.toLocaleString("en-US")} tries`:hook;
    const over=T>end+.25;card.style.display=over?'grid':'none';
    if(over)card.innerHTML=second?'Butterclaw<small>New tables every day.<br>Free. Link in bio.</small>':'Boiled.';
  };
  return{length:t,boil,win,sounds,luck:one,moves:good.length};
}"""

def sound(events, length, path):
    a, rng = np.zeros(int(length * SR) + SR), np.random.default_rng(1)
    def add(t, w):
        i = int(t * SR); a[i:i + len(w)] += w[:max(0, len(a) - i)]
    def tone(f, sec, vol, decay=8.0):
        t = np.arange(int(sec * SR)) / SR
        return vol * np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR) * np.exp(-decay * t) * np.minimum(1, t * 200)
    for e in events:
        if e[0] == "slide":
            n = int(e[2] * SR); w = np.convolve(rng.normal(0, 1, n), np.ones(24) / 24, "same")
            add(e[1], .30 * w * np.sin(np.pi * np.arange(n) / n)); add(e[1] + e[2], tone(120, .09, .35, 35))
        elif e[0] == "got":
            add(e[1], tone(784, .15, .22, 18)); add(e[1] + .07, tone(1175, .22, .22, 14))
        elif e[0] == "boil":
            n = int(.8 * SR); add(e[1], tone(np.linspace(420, 90, n), .8, .4, 3))
            for k in range(9): add(e[1] + .1 + k * .1, tone(rng.uniform(180, 420), .08, .25, 30))
        elif e[0] == "win":
            for k, f in enumerate([523, 659, 784, 1047]): add(e[1] + k * .1, tone(f, .6, .22, 5))
    a = np.clip(a[:int(length * SR)], -1, 1)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((a * 32000).astype("<i2").tobytes())

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 540, "height": 960}, device_scale_factor=2, color_scheme="light")
    pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    pg.add_style_tag(content=CSS)
    info = pg.evaluate(SETUP, [seed, hook])
    n = round(info["length"] * FPS)
    print(f"{info['length']:.1f}s, {info['moves']} moves, 1 in {info['luck']:,}")
    shot = lambda t: (pg.evaluate("t=>frame(t)", t), pg.screenshot(type="jpeg", quality=92))[1]
    if "--stills" in sys.argv:
        for i, t in enumerate([.5, info["boil"] + .8, info["win"] - 1.5, info["win"] + 1.5]):
            out.with_name(f"{out.stem}-{i}.jpg").write_bytes(shot(t))
        sys.exit()
    wav, tmp = out.with_suffix(".wav"), out.with_name(out.stem + ".part.mp4")
    sound(info["sounds"], n / FPS, wav)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
        "-i", str(wav), "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-vf", "scale=out_range=tv,format=yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", str(tmp)], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(shot(i / FPS))
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    wav.unlink(); tmp.rename(out); print(out)
