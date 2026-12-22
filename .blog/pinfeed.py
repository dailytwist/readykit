"""Daily Pinterest agent: makes a few new vertical Pin images from the site's own products and guides,
and adds them to pins.xml (an RSS feed Pinterest auto-publishes from, up to 24-48h later).
State is kept in .blog/pins_state.json so the same image+headline is never pinned twice."""
import json, re, html, random, datetime as dt
from email.utils import format_datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent; ROOT = HERE.parent; URL = "https://readykitshop.com"
OUT = ROOT / "pins" / "feed"; OUT.mkdir(parents=True, exist_ok=True)
STATE = HERE / "pins_state.json"; FEED = ROOT / "pins.xml"
PER_DAY = 5; KEEP = 60
F = lambda n, s: ImageFont.truetype(str(HERE / "fonts" / n), s)
strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def catalog():
    items = []
    idx = (ROOT / "index.html").read_text()
    for m in re.finditer(r'<article class="card"[^>]*>(.*?)</article>', idx, re.S):
        c = m.group(1)
        a = re.search(r'href="([a-z0-9-]+\.html)"', c); img = re.search(r'<img src="([^"]+)"', c)
        h3 = re.search(r"<h3>(.*?)</h3>", c, re.S); p = re.search(r"<p>(.*?)</p>", c, re.S)
        price = re.search(r'price-tag">([^<]+)<', c)
        if a and img and h3:
            items.append(dict(kind="printable", url=f"{URL}/{a.group(1)}", img=img.group(1), title=strip(h3.group(1)),
                              desc=strip(p.group(1)) if p else "", tag=(price.group(1) + " · Instant download") if price else "Instant download"))
    gs = (ROOT / "gift-shop.html").read_text()
    for m in re.finditer(r'<section id="([a-z0-9-]+)">.*?</section>', gs, re.S):
        sid = m.group(1)
        for c in re.findall(r'<article class="card">(.*?)</article>', m.group(0), re.S):
            img = re.search(r'<img src="([^"]+)"', c); h3 = re.search(r"<h3>(.*?)</h3>", c, re.S); p = re.search(r"<p>(.*?)</p>", c, re.S)
            kind = re.search(r'class="kind">([^<]+)<', c)
            if img and h3:
                book = sid == "amazon"
                items.append(dict(kind="book" if book else "gift", url=f"{URL}/gift-shop.html#{sid}", img=img.group(1), title=strip(h3.group(1)),
                                  desc=strip(p.group(1)) if p else "", tag=strip(kind.group(1)) if kind else "Gift idea"))
    gm = (ROOT / "games.html").read_text()
    for m in re.finditer(r'href="(https://playgama\.ai/play/[a-z0-9]+)"[^>]*><img src="([^"]+)"(.*?)(?=href="https://playgama\.ai/play/[a-z0-9]+"[^>]*><img|</main>|$)', gm, re.S):
        c = m.group(3); h = re.search(r"<h[23]>(.*?)</h[23]>", c, re.S); p = re.search(r"<p>(.*?)</p>", c, re.S)
        if h: items.append(dict(kind="game", url=m.group(1), img=m.group(2), title=strip(h.group(1)), desc=strip(p.group(1)) if p else "", tag="Play free · No download"))
    for f in sorted((HERE / "posts").glob("*.json")):
        p = json.loads(f.read_text())
        pr = ROOT / f"{p['product']}.html"
        im = re.search(r'id="mainimg" src="([^"]+)"', pr.read_text()) if pr.exists() else None
        items.append(dict(kind="guide", url=f"{URL}/{p['slug']}.html", img=im.group(1) if im else "img/bundle.jpg",
                          title=p["title"], desc=p["description"], tag="Free guide"))
    return items

HEAD = {"printable": ["Print it tonight", "Instant download", "Printable you can use today", "Save for later"],
        "gift": ["Gift idea she'll love", "Original design", "Gift guide pick", "Cute gift idea"],
        "book": ["Gift book idea", "Screen-free fun", "Large print puzzles", "Stocking stuffer idea"],
        "guide": ["Free guide", "Read this first", "Step-by-step guide", "Save this guide"],
        "game": ["Free game, play now", "No download needed", "Play on your phone", "Can you beat it?"]}
THEMES = [("#FDE8EE", "#1B2559", "#D9406E"), ("#EEF2FF", "#1B2559", "#3B5BDB"), ("#FFF4E0", "#1B2559", "#C2410C"),
          ("#E9F7EF", "#16352A", "#15803D"), ("#1B2559", "#FFFFFF", "#FFE14D")]

def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def render(it, head, theme, path):
    bg, ink, acc = theme; W, H = 1000, 1500
    c = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(c)
    d.text((W / 2, 92), head.upper(), font=F("Inter-Bold.otf", 30), fill=acc, anchor="mm")
    size = 84
    while True:
        f = F("InterDisplay-Black.otf", size); lines = wrap(d, it["title"], f, 860)
        if len(lines) <= 3 or size <= 56: break
        size -= 6
    y = 150
    for ln in lines[:3]:
        d.text((W / 2, y + size / 2), ln, font=f, fill=ink, anchor="mm"); y += int(size * 1.12)
    im = Image.open(ROOT / it["img"]).convert("RGB")
    box_w, box_h = 880, H - y - 260
    im.thumbnail((box_w, box_h), Image.LANCZOS)
    x0 = (W - im.width) // 2; y0 = y + 30 + (box_h - im.height) // 2
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *im.size), 28, fill=255)
    c.paste(im, (x0, y0), m)
    by = H - 200
    d.rounded_rectangle((180, by, 820, by + 92), 46, fill=ink if bg != ink else acc)
    d.text((W / 2, by + 46), it["tag"][:34], font=F("Inter-Bold.otf", 34), fill=bg if bg != ink else ink, anchor="mm")
    d.text((W / 2, H - 58), "readykitshop.com", font=F("Inter-Bold.otf", 30), fill=ink, anchor="mm")
    c.save(path, quality=86, optimize=True)

def main():
    state = json.loads(STATE.read_text()) if STATE.exists() else {"done": [], "items": []}
    cat = catalog(); random.seed(dt.date.today().toordinal())
    import os
    only = os.environ.get("PIN_ONLY")
    if only: cat = [it for it in cat if re.search(only, it["url"] + " " + it["title"], re.I) and it["kind"] != "gift"]
    cand = [(it, h) for it in cat for h in HEAD[it["kind"]] if f'{it["url"]}|{it["img"]}|{h}' not in state["done"]]
    # never two pins for the same page on one day; mix kinds
    random.shuffle(cand); picked, seen = [], set()
    for it, h in sorted(cand, key=lambda x: sum(1 for k in state["done"] if k.startswith(x[0]["url"]))):
        if it["url"] in seen: continue
        picked.append((it, h)); seen.add(it["url"])
        if len(picked) >= PER_DAY: break
    now = dt.datetime.now(dt.timezone.utc)
    for n, (it, h) in enumerate(picked):
        key = f'{it["url"]}|{it["img"]}|{h}'
        name = f'{now:%Y%m%d}-{n}-{re.sub(r"[^a-z0-9]+", "-", it["title"].lower())[:40].strip("-")}.jpg'
        render(it, h, THEMES[(len(state["done"]) + n) % len(THEMES)], OUT / name)
        desc = (it["desc"] or it["title"]) + " " + {"printable": "Instant download, print at home in US Letter or A4.",
                "gift": "Original design, printed on demand and shipped worldwide.", "book": "Paperback shipped by Amazon.",
                "guide": "Free step-by-step guide from ReadyKit.", "game": "Free browser game: play instantly on phone or PC, no download, no sign-up."}[it["kind"]]
        state["items"].insert(0, {"title": it["title"][:100], "link": it["url"], "img": f"{URL}/pins/feed/{name}",
                                  "desc": desc[:480], "date": format_datetime(now - dt.timedelta(minutes=n))})
        state["done"].append(key)
    old = state["items"][KEEP:]; state["items"] = state["items"][:KEEP]
    for o in old:
        p = OUT / o["img"].rsplit("/", 1)[-1]
        if p.exists(): p.unlink()
    e = lambda s: html.escape(s, quote=True)
    body = "".join(f'<item><title>{e(i["title"])}</title><link>{e(i["link"])}</link><guid isPermaLink="false">{e(i["img"])}</guid>'
                   f'<pubDate>{i["date"]}</pubDate><description>{e(i["desc"])}</description>'
                   f'<enclosure url="{e(i["img"])}" length="{(OUT / i["img"].rsplit("/", 1)[-1]).stat().st_size if (OUT / i["img"].rsplit("/", 1)[-1]).exists() else 0}" type="image/jpeg"/><media:content url="{e(i["img"])}" medium="image" type="image/jpeg"/></item>'
                   for i in state["items"])
    FEED.write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>'
                    f'<title>ReadyKit pins</title><link>{URL}/</link><description>Printables, gift ideas and guides from ReadyKit</description>'
                    f'<lastBuildDate>{format_datetime(now)}</lastBuildDate>{body}</channel></rss>')
    STATE.write_text(json.dumps(state, indent=1))
    print(f"added {len(picked)} pins, feed has {len(state['items'])}")

if __name__ == "__main__":
    main()
