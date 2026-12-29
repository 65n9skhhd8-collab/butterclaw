"""Cuts public-domain engravings out of their white page, lays one flat color under the ink, and saves art/NAME.webp.
Usage: python tools/cut_art.py RAW_DIR
Every drawing is by the artists of Pearson Scott Foresman, who gave them to the public domain:
https://commons.wikimedia.org/wiki/Commons:Pearson_Scott_Foresman"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFilter, ImageChops
# game name: (file, color under the ink, longest side in pixels, optional crop as fractions)
A = {
 "crawfish": ("crawfish", "#f0452f", 700, (120, .47, .13, .3, .72)), "crane": ("crane-1", "#ffffff", 700), "wolf": ("wolf", "#c9d3dc", 760), "lion": ("lion", "#f5b83d", 760),
 "dog": ("hound-fox-hound", "#ffffff", 760), "rooster": ("game-cock", "#ff8a5c", 700), "tiger": ("tiger-3", "#ff9d3c", 760), "elephant": ("indian-elephant", "#c3c9da", 760),
 "axolotl": ("axolotle", "#ffb3c7", 760, "body"), "horse": ("horse", "#c98a5a", 760), "hat": ("derby", "#ffffff", 480), "cow": ("holstein-cow", "#ffffff", 560),
 "bell": ("bell", "#f5c542", 420), "chair": ("curule-chair", "#e0a868", 480), "cathead": ("bobcat", "#f3c98f", 560), "undies": ("breeches", "#ff8c7a", 520),
 "xmas": ("balsam-fir", "#7fc08a", 520), "talk": ("parrot", "#6fcf86", 520), "payduck": ("muscovy-duck", "#ffffff", 560), "kiwi": ("kiwi", "#d8b48c", 520),
 "ducklings": ("elder-duck-1", "#ffe08a", 560), "tomatoeyes": ("eye", "#ffd9c2", 560), "shrimpwich": ("shrimp", "#ffab91", 560), "door": ("dutch-door", "#ffffff", 520),
 "appleegg": ("apple", "#f0604d", 480), "fruits": ("coconut", "#ffffff", 480), "carrots": ("carrot", "#ff9440", 560), "ear": ("ear-4", "#ffd9c2", 560),
 "coincake": ("candle", "#ffd0dc", 480), "clock": ("clock", "#e0a868", 480), "calendar": ("sundial", "#ffe9a8", 480), "letters": ("quill", "#ffffff", 520),
 "spoon": ("spoon", "#dfe5ec", 480), "cup": ("cup", "#ffffff", 420), "grapes": ("grapevine-964", "#a98be0", 520), "kettle": ("carafe", "#9fc3e6", 480), "tea": ("teapot", "#5fae7d", 480),
 "chopsticks": ("chopsticks", "#ffffff", 520), "glass": ("tankard", "#dfe5ec", 480), "bottle": ("demijohn", "#d8b26a", 480), "fork": ("fork", "#dfe5ec", 480), "ricebowl": ("bowl", "#ffffff", 480),
 "salsa": ("mortar", "#ff8c7a", 480), "claws": ("claw", "#f0452f", 480), "feet": ("clog", "#ffd9c2", 480), "knife": ("bowie-knife", "#dfe5ec", 480), "shoes": ("sandal-3", "#ffd9c2", 480),
 "gift": ("basket-493", "#efd0a0", 480),
}
def gaps(wall, body, sides):
    """Open the white areas trapped between legs and feelers: big enclosed patches out at the sides."""
    import numpy as np
    from scipy import ndimage as nd
    b = np.array(body); w = np.array(wall); lab, n = nd.label(w == 0); H, W = w.shape
    for i, (sy, sx) in enumerate(nd.find_objects(lab), 1):
        m = lab[sy, sx] == i; cx = (sx.start + sx.stop) / 2 / W; cy = (sy.start + sy.stop) / 2 / H
        if m.sum() > sides[0] and abs(cx - sides[1]) > sides[2] and sides[3] < cy < sides[4]: b[sy, sx][nd.binary_dilation(m, iterations=2) if False else m] = 0
    return Image.fromarray(b)
# the water around the axolotl, as fractions of the picture: left, top, right, bottom
WATER = [(.5, 0, .7, .252), (.05, .36, .2, .412), (.26, .865, .76, 1), (.505, .57, .655, 1), (.65, .72, .78, 1), (.483, .73, .51, 1), (.27, .8, .33, 1)]
def alone(ink, body):
    """Keep only the animal: thin lines that aren't part of it, like water, are rubbed out."""
    from scipy import ndimage as nd
    import numpy as np
    solid = body.filter(ImageFilter.MinFilter(13)); lab, n = nd.label(np.array(solid) > 0); big = lab == 1 + np.argmax(nd.sum(lab > 0, lab, range(1, n + 1)))
    keep = Image.fromarray((nd.binary_dilation(big, iterations=9) * 255).astype("uint8")); ink, body = ImageChops.darker(ink, keep), ImageChops.darker(body, keep); W, H = ink.size
    for x0, y0, x1, y1 in WATER:
        for m in (ink, body): ImageDraw.Draw(m).rectangle((x0 * W, y0 * H, x1 * W, y1 * H), fill=0)
    return ink, body
def cut(path, tint, side, open_=None):
    a = Image.open(path).convert("RGBA"); page = Image.new("RGBA", a.size, "white"); page.alpha_composite(a); g = page.convert("L")
    k = side * 1.0 / max(g.size)
    if k < 1: g = g.resize((round(g.width * k), round(g.height * k)), Image.LANCZOS)
    g = ImageChops.invert(g).point(lambda v: 0 if v < 26 else min(255, int((v - 26) * 1.25)))
    box = g.getbbox(); g = g.crop(box); pad = 10; ink = Image.new("L", (g.width + 2 * pad, g.height + 2 * pad), 0); ink.paste(g, (pad, pad))
    # the body is whatever the outside white can't leak into, with small gaps in the outline closed first
    wall = ink.point(lambda v: 255 if v > 70 else 0).filter(ImageFilter.MaxFilter(7)); ImageDraw.floodfill(wall, (0, 0), 128)
    body = wall.point(lambda v: 0 if v == 128 else 255)
    if open_ == 'body': ink, body = alone(ink, body)
    elif open_: body = gaps(wall, body, open_)
    body = body.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.8))
    out = Image.new("RGBA", ink.size, tint); out.putalpha(body); dark = Image.new("RGBA", ink.size, "#17130f"); dark.putalpha(ink); out.alpha_composite(dark); return out
if __name__ == "__main__":
    raw = sys.argv[1]; os.makedirs("art", exist_ok=True); missing = []
    for name, (f, tint, side, *more) in A.items():
        p = glob.glob(f"{raw}/{f}.*")
        if not p: missing.append(f); continue
        cut(p[0], tint, side, *more).save(f"art/{name}.webp", quality=82, method=6)
    print("missing:", " ".join(missing) or "none", "| total KB:", sum(os.path.getsize(x) for x in glob.glob("art/*.webp")) // 1024)
