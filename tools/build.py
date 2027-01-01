#!/usr/bin/env python3
"""Build everything the site serves from data/screenshots.json.

  python3 tools/build.py            check the data, then write days.js, api/, calendar.ics and the feeds
  python3 tools/build.py --daily    only today's feeds and api/today.json (what the GitHub Action runs)
  python3 tools/build.py --cards    also draw missing thumbnails and captioned wallpapers (needs Pillow)
  python3 tools/build.py --cards 05-04 12-25   redraw just those days

Site address: data/site.json, or the SITE_URL environment variable.
"""
import datetime as dt, html, json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MONTHS = "January February March April May June July August September October November December".split()
KINDS = {"said", "canon", "holiday", "aired", "born", "real"}
STILLS = {None, "episode", "film", "show", "series"}
THEMES = {"simpsons", "futurama", "starwars", "twinpeaks", "trek", "zone", "seventies"}
SITE = json.loads((ROOT / "data/site.json").read_text("utf-8"))
URL = (os.environ.get("SITE_URL") or SITE["url"]).rstrip("/") + "/"

pretty = lambda md: f"{MONTHS[int(md[:2]) - 1]} {int(md[3:])}"
ident = lambda md, n: md if n == 0 else f"{md}-{n + 1}"
dump = lambda o, **k: json.dumps(o, ensure_ascii=False, **k)

def all_days():
    d, out = dt.date(2024, 1, 1), []
    while d.year == 2024: out.append(d.strftime("%m-%d")); d += dt.timedelta(1)
    return out

def webp_size(path):
    """Width and height from a WebP header, so the normal build needs no extra packages."""
    b = path.read_bytes()[:40]
    if b[12:16] == b"VP8 ": return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    if b[12:16] == b"VP8L": v = int.from_bytes(b[21:25], "little"); return (v & 0x3FFF) + 1, (v >> 14 & 0x3FFF) + 1
    return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1

def load():
    data = json.loads((ROOT / "data/screenshots.json").read_text("utf-8")); bad = []
    if sorted(data) != all_days(): bad.append(f"days wrong: missing {set(all_days()) - set(data)}, unknown {set(data) - set(all_days())}")
    for md, options in data.items():
        if not options: bad.append(f"{md}: no screenshots")
        for n, o in enumerate(options):
            i = o["id"] = ident(md, n)
            for f in ("title", "show", "where", "why", "credit"):
                if not o.get(f): bad.append(f"{i}: '{f}' is empty")
            if o["kind"] not in KINDS: bad.append(f"{i}: unknown kind {o['kind']}")
            if o["theme"] not in THEMES: bad.append(f"{i}: unknown theme {o['theme']}")
            if o.get("still") not in STILLS: bad.append(f"{i}: unknown still {o['still']}")
            o["main"] = o["kind"] == "said" and not o.get("spare")
            img = ROOT / f"img/{i}.webp"
            if not img.exists(): bad.append(f"{i}: img/{i}.webp is missing"); continue
            o["w"], o["h"] = webp_size(img)
        mains = [bool(o.get("main")) for o in options]
        if not any(mains) or mains != sorted(mains, reverse=True): bad.append(f"{md}: the screenshots that say the date must come first, and there must be at least one")
    if bad: sys.exit("Problems found:\n  " + "\n  ".join(bad))
    return dict(sorted(data.items()))

def public(o):
    i = o["id"]
    return {"id": i, "title": o["title"], "quote": o["quote"], "show": o["show"], "where": o["where"], "why": o["why"], "kind": o["kind"], "main": o["main"], "still": o.get("still", ""),
            "image": f"{URL}img/{i}.webp", "width": o["w"], "height": o["h"], "thumb": f"{URL}thumb/{i}.webp",
            "wallpaper": f"{URL}cards/{i}.jpg", "phoneWallpaper": f"{URL}phone/{i}.jpg", "link": f"{URL}#{i}", "credit": o["credit"], "creditUrl": o["creditUrl"]}

def day(md, options): return {"date": md, "day": pretty(md), "channel": all_days().index(md) + 1, "options": [public(o) for o in options]}

def write(path, text):
    p = ROOT / path; p.parent.mkdir(exist_ok=True); p.write_text(text, "utf-8")

def build_static(data):
    keys = ("id", "title", "show", "where", "quote", "why", "kind", "theme", "credit", "creditUrl")
    slim = {md: [{**{k: o[k] for k in keys}, "ar": round(o["w"] / o["h"], 3), **({"still": o["still"]} if o.get("still") else {}), **{k: 1 for k in ("main", "baked", "clear", "backward") if o.get(k)}} for o in v] for md, v in data.items()}
    write("days.js", "// Made by tools/build.py from data/screenshots.json. Edit that file instead.\nwindow.SITE=" + dump(URL) + ";\nwindow.DAYS={\n" + ",\n".join(f'"{md}":{dump(v, separators=(",", ":"))}' for md, v in slim.items()) + "\n};\n")
    days = {md: day(md, v) for md, v in data.items()}
    for md, d in days.items(): write(f"api/{md}.json", dump(d, indent=1) + "\n")
    write("api/days.json", "[\n" + ",\n".join(dump(d) for d in days.values()) + "\n]\n")
    calendar(data)

def calendar(data):
    def esc(s): return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    def fold(line):  # RFC 5545: at most 75 bytes a line
        out, cur = [], ""
        for ch in line:
            if len((cur + ch).encode()) > 73: out.append(cur); cur = " "
            cur += ch
        return "\r\n".join(out + [cur])
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Zeitgeist365//EN", "CALSCALE:GREGORIAN", "X-WR-CALNAME:Zeitgeist365", "REFRESH-INTERVAL;VALUE=DURATION:P7D"]
    for md, v in data.items():
        o = v[0]; start = dt.date(2024, int(md[:2]), int(md[3:])); body = (f"“{o['quote']}”\n" if o["quote"] else "") + f"{o['show']}, {o['where']}\n{o['why']}\n\nPicture: {URL}cards/{md}.jpg"
        L += ["BEGIN:VEVENT", f"UID:{md}@zeitgeist365", "DTSTAMP:20240101T000000Z", f"DTSTART;VALUE=DATE:{start:%Y%m%d}", f"DTEND;VALUE=DATE:{start + dt.timedelta(1):%Y%m%d}", "RRULE:FREQ=YEARLY", "TRANSP:TRANSPARENT",
              f"SUMMARY:{esc(o['show'] + ': ' + o['title'])}", f"DESCRIPTION:{esc(body)}", f"URL:{URL}#{md}", "END:VEVENT"]
    with open(ROOT / "calendar.ics", "w", encoding="utf-8", newline="") as f: f.write("\r\n".join(fold(l) for l in L + ["END:VCALENDAR"]) + "\r\n")

def build_daily(data, today=None):
    """Feeds hold the last 14 days. When several screenshots say the date, they take turns by year."""
    today = today or dt.datetime.now(dt.timezone.utc).date(); items = []
    for back in range(14):
        d = today - dt.timedelta(back); md = d.strftime("%m-%d"); mains = [o for o in data[md] if o["main"]]; items.append((d, public(mains[d.year % len(mains)])))
    e = lambda s: html.escape(s, quote=True)
    body = lambda p: f'<p><img src="{e(p["wallpaper"])}" alt="{e(p["show"] + ": " + (p["quote"] or p["title"]))}"></p>' + (f'<p><b>“{e(p["quote"])}”</b></p>' if p["quote"] else "") + f'<p>{e(p["why"])}</p><p>{e(p["show"])}, {e(p["where"])}. Image: {e(p["credit"])}.</p>'
    name = lambda d, p: f"{pretty(d.strftime('%m-%d'))}: {p['title']} ({p['show']})"
    def size(p):  # 0 means "unknown" when the wallpapers have not been drawn yet
        f = ROOT / f"cards/{p['id']}.jpg"; return f.stat().st_size if f.exists() else 0
    rss = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">', "<channel>", f"<title>{e(SITE['title'])}</title>", f"<link>{e(URL)}</link>",
           f"<description>{e(SITE['description'])}</description>", "<language>en</language>", f'<atom:link href="{e(URL)}feed.xml" rel="self" type="application/rss+xml"/>', "<ttl>360</ttl>"]
    for d, p in items:
        rss.append(f"<item><title>{e(name(d, p))}</title><link>{e(p['link'])}</link><guid isPermaLink=\"false\">zeitgeist365-{d}</guid><pubDate>{d.strftime('%a, %d %b %Y')} 00:00:00 +0000</pubDate>"
                   f"<description>{e(body(p))}</description><enclosure url=\"{e(p['wallpaper'])}\" length=\"{size(p)}\" type=\"image/jpeg\"/><media:content url=\"{e(p['wallpaper'])}\" medium=\"image\"/></item>")
    write("feed.xml", "\n".join(rss + ["</channel>", "</rss>"]) + "\n")
    write("feed.json", dump({"version": "https://jsonfeed.org/version/1.1", "title": SITE["title"], "description": SITE["description"], "home_page_url": URL, "feed_url": URL + "feed.json",
        "items": [{"id": f"zeitgeist365-{d}", "url": p["link"], "title": name(d, p), "content_html": body(p), "image": p["wallpaper"], "date_published": f"{d}T00:00:00Z"} for d, p in items]}, indent=1) + "\n")
    d, p = items[0]; write("api/today.json", dump({"date": str(d), "day": pretty(d.strftime("%m-%d")), **p}, indent=1) + "\n")

if __name__ == "__main__":
    args = sys.argv[1:]; data = load()
    if "--cards" in args:
        sys.path.insert(0, str(ROOT / "tools")); import cards
        cards.make(data, only=[a for a in args if a[0].isdigit()])
    if "--daily" not in args: build_static(data)
    build_daily(data)
    undrawn = sum(not (ROOT / f"{d}/{o['id']}.jpg").exists() for v in data.values() for o in v for d in ("cards", "phone"))
    if undrawn: print(f"Note: {undrawn} wallpapers are not drawn yet. Run with --cards to draw them.")
    print(f"{len(data)} days, {sum(map(len, data.values()))} screenshots. Address: {URL}")
