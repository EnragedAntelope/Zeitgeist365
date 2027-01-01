"""Draws thumbnails and the captioned wallpapers: cards/ (1600x900) and phone/ (1080x2340). Needs Pillow."""
import os
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
MONTHS = "January February March April May June July August September October November December".split()
PLUM, MUSTARD, PAPER = "#2a1533", "#f6b81a", "#fff8e6"
# theme: font, text color, outline, size factor, all caps
STYLE = {"simpsons": ("PatrickHandSC", "#ffffff", "#000000", 1.06, True), "futurama": ("Righteous", "#8ff5e0", "#06302f", .9, False), "starwars": ("ArchivoNarrow", "#ffe81f", "#000000", 1, False),
         "twinpeaks": ("Jost", "#6cf07c", "#4a1509", .96, False), "trek": ("Antonio", "#ffb13d", "#000000", 1, False), "zone": ("Jost", "#ffffff", "#000000", .96, False), "seventies": ("ArchivoNarrow", "#fff27a", "#000000", 1, False)}

@lru_cache(None)
def font(name, size): return ImageFont.truetype(str(ROOT / f"tools/fonts/{name}.ttf"), size)
@lru_cache(None)
def art(name): return Image.open(ROOT / f"tools/art/{name}.jpg").convert("RGB")

def wrap(d, text, f, width):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w in words:
            t = f"{cur} {w}".strip()
            if cur and d.textlength(t, font=f) > width: lines.append(cur); cur = w
            else: cur = t
        lines.append(cur)
    return lines

def balanced(d, text, f, width):
    """Wrap, then narrow the block while the line count stays the same, so no line is left with one word."""
    lines = wrap(d, text, f, width); w = width
    while len(lines) > 1 and w > width * .5:
        w -= width * .03; t = wrap(d, text, f, w)
        if len(t) > len(lines) or max(d.textlength(x, font=f) for x in t) > width: break
        lines = t
    return lines

def fit(d, text, face, size, width, rows):
    while True:
        f = font(face, int(size)); lines = balanced(d, text, f, width)
        if (len(lines) <= rows and max(d.textlength(x, font=f) for x in lines) <= width) or size < 22: return f, lines
        size *= .94

def rows(text, least, spare, most):
    """How many lines a quote may take: back-and-forth dialogue needs one per speaker, plus a few for wrapping."""
    n = text.count("\n") + 1
    if n >= most: return n + (max(map(len, text.split("\n"))) > 62)  # a long exchange: every speaker still gets a line
    return max(least, min(most, n + spare + (len(text) > 110)))

def caption(o):
    face, color, edge, k, caps = STYLE[o["theme"]]; text = (o["quote"] or o["title"]).replace(" / ", "\n")
    return face, color, edge, k, text.upper() if caps else text

def block(d, lines, f, cx, y, color, edge=None, stroke=0, lead=1.12):
    h = int(f.size * lead); fat = max(1, round(f.size / 46)) if "PatrickHand" in str(f.path) else 0  # thicken the thin hand lettering
    for w, c in ((stroke + fat, edge), (fat, color)):
        if c and (w or c == color):
            for i, line in enumerate(lines): d.text((cx, y + i * h), line, font=f, fill=c, anchor="ma", stroke_width=w, stroke_fill=c)
    return y + len(lines) * h

def wide(o, date, pic):
    W, H = 1600, 900; r = pic.width / pic.height
    if o.get("clear"): return banded(o, date, pic)
    im = art("wide-" + o["theme"]).resize((W, H)) if r < 1.7 else Image.new("RGB", (W, H), "#000"); d = ImageDraw.Draw(im)
    w, h = (round(H * r), H) if r < W / H else (W, round(W / r))
    if r < 1.7: d.rectangle(((W - w) // 2 - 10, 0, (W + w) // 2 + 10, H), fill="#120a16")
    im.paste(pic.resize((w, h), Image.LANCZOS), ((W - w) // 2, (H - h) // 2))
    fd = font("Caprasimo", 58)
    if o.get("baked"): d.text((W // 2, 26), date, font=fd, fill=MUSTARD, anchor="ma", stroke_width=6, stroke_fill="#000"); return im
    face, color, edge, k, text = caption(o); n = rows(text, 3, 1, 5)
    f, lines = fit(d, text, face, min(62 * k, 350 / n), min(w, 1400) * .9, n)
    top = H - 62 - len(lines) * int(f.size * 1.12)
    d.text((W // 2, top - 74), date, font=fd, fill=MUSTARD, anchor="ma", stroke_width=6, stroke_fill="#000")
    block(d, lines, f, W // 2, top, color, edge, max(4, f.size // 11)); return im

def banded(o, date, pic):
    """For pictures that already contain writing: the caption goes under the picture, not over it."""
    W, H = 1600, 900; im = art("wide-" + o["theme"]).resize((W, H)); d = ImageDraw.Draw(im); face, color, edge, k, text = caption(o)
    f, lines = fit(d, text, face, 50 * k, 1300, rows(text, 2, 0, 4)); fd = font("Caprasimo", 48); band = 62 + len(lines) * int(f.size * 1.12) + 52; h = H - band - 14; w = round(h * pic.width / pic.height)
    if w > W - 60: w = W - 60; h = round(w * pic.height / pic.width)
    d.rectangle((0, H - band, W, H), fill=PLUM); d.rectangle(((W - w) // 2 - 10, 0, (W + w) // 2 + 10, H - band), fill="#120a16"); im.paste(pic.resize((w, h), Image.LANCZOS), ((W - w) // 2, (H - band - h) // 2))
    d.text((W // 2, H - band + 6), date, font=fd, fill=MUSTARD, anchor="ma"); block(d, lines, f, W // 2, H - band + 64, color); return im

def phone(o, date, pic):
    W, H = 1080, 2340; im = art("phone-" + o["theme"]).copy(); d = ImageDraw.Draw(im); x0, x1, pad = 30, W - 30, 22
    pw = x1 - x0 - 2 * pad; ph = round(pw * pic.height / pic.width)
    if ph > 800: ph = 800; iw = round(ph * pic.width / pic.height)
    else: iw = pw
    face, color, edge, k, text = caption(o); f, lines = fit(d, text, face, 70 * k, pw - 40, rows(text, 5, 3, 8))
    fs = font("Figtree", 34); sub = f"{o['show']}" if not o["quote"] else f"{o['title']} · {o['show']}"; sl = balanced(d, sub, fs, pw - 40)
    words = 0 if o.get("baked") else len(lines) * int(f.size * 1.12) + 16
    tail = 24 + words + len(sl) * 42 + 30; box = pad + ph + tail
    y0 = max(960, min(1420 - box // 2, 2050 - box)); fd = font("Caprasimo", 84); tw = d.textlength(date, font=fd)
    d.rounded_rectangle((W / 2 - tw / 2 - 44, y0 - 118, W / 2 + tw / 2 + 44, y0 + 30), 34, fill=PLUM)
    d.rounded_rectangle((x0, y0, x1, y0 + box), 44, fill=PLUM); d.text((W // 2, y0 - 108), date, font=fd, fill=MUSTARD, anchor="ma")
    shot = pic.resize((iw, ph), Image.LANCZOS); mask = Image.new("L", (iw * 2, ph * 2)); ImageDraw.Draw(mask).rounded_rectangle((0, 0, iw * 2 - 1, ph * 2 - 1), 52, fill=255)
    im.paste(shot, ((W - iw) // 2, y0 + pad), mask.resize((iw, ph))); y = y0 + pad + ph + 24
    if words: y = block(d, lines, f, W // 2, y, color) + 16
    block(d, sl, fs, W // 2, y, PAPER, lead=42 / 34); return im

def save(im, path):
    tmp = path.with_suffix(".tmp"); im.save(tmp, "JPEG", quality=78, optimize=True, progressive=True, subsampling="4:2:0"); os.replace(tmp, path)

def one(job):
    md, o = job; i = o["id"]; date = f"{MONTHS[int(md[:2]) - 1]} {int(md[3:])}"; pic = Image.open(ROOT / f"img/{i}.webp").convert("RGB")
    t = pic.copy(); t.thumbnail((320, 240), Image.LANCZOS); t.save(ROOT / f"thumb/{i}.webp", "WEBP", quality=62, method=5)
    save(wide(o, date, pic), ROOT / f"cards/{i}.jpg"); save(phone(o, date, pic), ROOT / f"phone/{i}.jpg")

def make(data, only=()):
    for f in ("thumb", "cards", "phone"): (ROOT / f).mkdir(exist_ok=True)
    jobs = [(md, o) for md, v in data.items() for o in v if (md in only if only else not all((ROOT / p).exists() for p in (f"cards/{o['id']}.jpg", f"phone/{o['id']}.jpg", f"thumb/{o['id']}.webp")))]
    with ProcessPoolExecutor() as ex: list(ex.map(one, jobs, chunksize=4))
    print(f"Drew {len(jobs)} wallpapers in each size")
