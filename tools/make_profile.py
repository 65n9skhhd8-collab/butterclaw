"""Draw the profile picture from the game's own crawfish. python tools/make_profile.py OUT.png"""
import base64, pathlib, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    pg = p.chromium.launch().new_page(); pg.goto((ROOT / "index.html").as_uri(), wait_until="domcontentloaded")
    d = pg.evaluate("""()=>{const d=document.createElement('canvas');d.width=d.height=800;const g=d.getContext('2d');g.fillStyle='#eeae1a';g.fillRect(0,0,800,800);
      g.fillStyle='#d9960c';for(let y=0,i=0;y<800;y+=17,i++)for(let x=i%2?9:0;x<800;x+=18){g.beginPath();g.arc(x,y,3,0,7);g.fill()}
      const k=c;c=g;clock=0;g.save();g.translate(400,425);g.scale(230,230);crawfish(0,0,-.06,{});g.restore();c=k;return d.toDataURL()}""")
    pathlib.Path(sys.argv[1]).write_bytes(base64.b64decode(d.split(",")[1]))
