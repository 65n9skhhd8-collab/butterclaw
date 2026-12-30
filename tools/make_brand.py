"""Draw the logos, link picture and channel banner: python tools/make_brand.py"""
import pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
# file: width, height, color, boot [left, top, height, tilt], words [text, x, y, size, width]
B = {
    "icon-512": (512, 512, "#ffd23f", [118, 34, 440, 14], []),
    "icon-180": (180, 180, "#ffd23f", [41, 12, 155, 14], []),
    "profile": (800, 800, "#ffd23f", [225, 115, 560, 14], []),
    "link": (1200, 630, "#ffd23f", [800, 50, 530, 14], [["Kicked Out", 60, 70, 168, 760], ["Your friend got kicked out of dinner and doesn't know what country he's in. You get five guesses.", 66, 430, 36, 640]]),
    "youtube-banner": (2560, 1440, "#ffd23f", [1560, 540, 360, 14], [["Kicked Out", 640, 575, 170, 900], ["He doesn't know what country he's in. Do you?", 648, 785, 44, 900]]),
}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (w, h, wall, boot, words) in B.items():
        pg = b.new_page(viewport={"width": w, "height": h}); pg.goto((ROOT / "index.html").as_uri(), wait_until="load")
        pg.evaluate("""async([wall,f,words])=>{await document.fonts.load('900 40px Besley');window.CLIP=1;document.body.innerHTML='';document.documentElement.style.background=document.body.style.background=wall;
          const i=new Image();i.src='art/boot.webp';await i.decode();i.style.cssText=`position:absolute;left:${f[0]}px;top:${f[1]}px;height:${f[2]}px;transform:rotate(${f[3]}deg)`;document.body.append(i);
          for(const[t,x,y,s,m]of words){const e=document.createElement('div');e.textContent=t;e.style.cssText=`position:absolute;left:${x}px;top:${y}px;width:${m}px;font:900 ${s}px/.9 Besley;letter-spacing:-.05em;color:#17130f`;if(s<60){e.style.font=`600 ${s}px/1.3 Besley`;e.style.letterSpacing='-.01em'}document.body.append(e)}}""", [wall, boot, words])
        pg.wait_for_timeout(150); pg.screenshot(path=str(ROOT / "brand" / f"{name}.png")); pg.close()
