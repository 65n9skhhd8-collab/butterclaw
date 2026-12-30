"""Draw the logos, link picture and channel banner from the game's own crawfish: python tools/make_brand.py"""
import pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
# file: width, height, wall color, crawfish [x, y, pixels per unit, tilt], words [text, x, y, size, width]
B = {
    "icon-512": (512, 512, "#ffcf3a", [262, 292, 178, .09], []),
    "icon-180": (180, 180, "#ffcf3a", [92, 103, 62.5, .09], []),
    "profile": (800, 800, "#ffcf3a", [408, 440, 232, .09], []),
    "link": (1200, 630, "#8fd0ee", [975, 345, 208, .1], [["Where's Butterclaw?", 60, 80, 104, 760], ["He got thrown out of dinner again and he doesn't know what country he's in.", 66, 420, 36, 620]]),
    "youtube-banner": (2560, 1440, "#ffcf3a", [1770, 735, 118, .1], [["Butterclaw", 640, 570, 150, 1100], ["He got thrown out of dinner again. Where is he?", 648, 765, 46, 900]]),
}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (w, h, wall, fish, words) in B.items():
        pg = b.new_page(viewport={"width": w, "height": h}); pg.goto((ROOT / "index.html").as_uri(), wait_until="load")
        pg.evaluate("""async([w,h,wall,f,words])=>{await document.fonts.load('900 40px Besley');img('crawfish');await PIC.crawfish.decode();$('game').remove();document.documentElement.style.background=document.body.style.background=wall;const d=document.createElement('canvas');d.width=w;d.height=h;d.style.cssText='position:absolute;left:0;top:0;width:auto;height:auto';document.body.append(d);
          c=d.getContext('2d');clock=0;window.CLIP=1;c.fillStyle=wall;c.fillRect(0,0,w,h);c.translate(f[0],f[1]);c.scale(f[2],f[2]);crawfish(0,0,f[3]);
          for(const[t,x,y,s,m]of words){const e=document.createElement('div');e.textContent=t;e.style.cssText=`position:absolute;left:${x}px;top:${y}px;width:${m}px;font:900 ${s}px/.98 Besley;letter-spacing:${s>60?-.045:-.01}em;color:#17130f`;if(s<60)e.style.font=`600 ${s}px/1.3 Besley`;document.body.append(e)}}""", [w, h, wall, fish, words])
        pg.wait_for_timeout(150); pg.screenshot(path=str(ROOT / "brand" / f"{name}.png")); pg.close()
