#!/usr/bin/env python3
"""
Builds bruceyu.net. Run:  pip install markdown  then  python _source/build.py
Reads _source/, writes the finished pages into the repository root.
Photos live in /media (smaller copies in /media/small) and are never deleted.
"""
import json, re, shutil, html, math, datetime as dt
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
DIST = ROOT.parent
SITE = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
BASE = SITE["url"].rstrip("/")
MEDIA_DIR = DIST / "media"


# ---------- helpers ----------
def esc(s):
    return html.escape(s or "", quote=True)


def media(ref, w=1600):
    """'wix:<id>' or a bare wix id -> local file if downloaded, else a resized Wix CDN URL."""
    if not ref:
        return ""
    ref = ref.replace("wix:", "")
    if ref.startswith("http") or ref.startswith("/"):
        return ref
    if w <= 1000 and (MEDIA_DIR / "small" / ref).exists():
        return f"/media/small/{ref}"
    if (MEDIA_DIR / ref).exists():
        return f"/media/{ref}"
    return f"https://static.wixstatic.com/media/{ref}/v1/fit/w_{w},h_{w},q_85/{ref}"


def parse_front(text):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    meta, body = {}, text
    if m:
        body = m.group(2)
        for line in m.group(1).splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            v = v.strip()
            try:
                v = json.loads(v)
            except Exception:
                pass
            meta[k.strip()] = v
    return meta, body


def render_md(body):
    # galleries: @@GALLERY:id1,id2@@
    def gal(m):
        ids = [i for i in m.group(1).split(",") if i]
        imgs = "".join(
            f'<a href="{media(i, 2000)}" class="g-item"><img src="{media(i, 900)}" alt="" loading="lazy"></a>'
            for i in ids)
        return f'\n\n<div class="gallery" data-count="{len(ids)}">{imgs}</div>\n\n'
    body = re.sub(r"@@GALLERY:([^@]+)@@", gal, body)
    # wix image refs inside markdown images
    body = re.sub(r"\]\(wix:([^)]+)\)", lambda m: f"]({media(m.group(1))})", body)
    # old-domain internal links -> relative
    body = re.sub(r"https?://(www\.)?(anthrolearner\.com|bruceyu\.net)/post/", "/post/", body)
    out = markdown.markdown(body, extensions=["extra", "sane_lists"])
    out = out.replace("<img ", '<img loading="lazy" ')
    # lone images become figures (with following *caption* paragraph)
    out = re.sub(r"<p>(<img [^>]+>)</p>\s*<p><em>([^<]{1,140})</em></p>",
                 r'<figure>\1<figcaption>\2</figcaption></figure>', out)
    out = re.sub(r"<p>(<img [^>]+>)</p>", r"<figure>\1</figure>", out)
    # responsive embeds
    out = re.sub(r'<iframe src="([^"]+)"></iframe>',
                 r'<div class="embed"><iframe src="\1" loading="lazy" allowfullscreen></iframe></div>', out)
    out = re.sub(r'<video src="([^"]+)"></video>', r'<video src="\1" controls preload="metadata" playsinline></video>', out)
    # external links open in new tab
    out = re.sub(r'<a href="(https?://(?!(www\.)?bruceyu\.net)[^"]+)"',
                 r'<a href="\1" target="_blank" rel="noopener"', out)
    return out


def words(htm):
    return len(re.sub(r"<[^>]+>", " ", htm).split())


def fmt_date(d):
    return f"{d.strftime('%B')} {d.day}, {d.year}" if hasattr(d, "strftime") else d


def write(path, content):
    p = DIST / path.strip("/")
    if not p.suffix:
        p = p / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


# ---------- layout ----------
NAV = [("Writing", "/"), ("Books", "/books"), ("About", "/about")]


import hashlib
CSSV = hashlib.md5((ROOT / "static/style.css").read_bytes()).hexdigest()[:8]


def page(title, body, *, noindex=False, path="/", desc=None, image=None, kind="website", extra_head=""):
    desc = desc or SITE["description"]
    full_title = f"{title} — {SITE['name']}" if title else f"{SITE['name']} — {SITE['tagline']}"
    image = image or media(SITE["og_image"], 1200)
    if image.startswith("/"):
        image = BASE + image
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if path == href else ""}>{label}</a>'
        for label, href in NAV)
    s = SITE["social"]
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="{kind}">
<meta property="og:title" content="{esc(title or SITE['name'])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{esc(image)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE['name'])}" href="/rss.xml">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css?v={CSSV}">
{'<meta name="robots" content="noindex">' if noindex else ""}{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/"><span class="brand-name">Bruce Yu</span></a>
    <nav class="nav">{nav}</nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <p class="muted">© {dt.date.today().year} Bruce Yu Lepeng</p>
    <ul class="footer-links">
      <li><a href="mailto:{s['email']}">Email</a></li>
      <li><a href="{s['linkedin']}" target="_blank" rel="noopener">LinkedIn</a></li>
      <li><a href="{s['instagram']}" target="_blank" rel="noopener">Instagram</a></li>
      <li><a href="{s['youtube']}" target="_blank" rel="noopener">YouTube</a></li>
      <li><a href="/rss.xml">RSS</a></li>
    </ul>
  </div>
</footer>
<script src="/site.js" defer></script>
</body>
</html>"""


# ---------- load posts ----------
posts = []
for f in sorted((CONTENT / "posts").glob("*.md")):
    meta, body = parse_front(f.read_text(encoding="utf-8"))
    if meta.get("draft"):
        continue
    meta["slug"] = meta.get("slug") or f.stem
    meta["date"] = dt.datetime.fromisoformat(str(meta["date"]).replace("Z", "+00:00"))
    meta["html"] = render_md(body)
    meta["minutes"] = max(1, math.ceil(words(meta["html"]) / 230))
    text = re.sub(r"<figure>.*?</figure>|<div class=\"(gallery|embed)\".*?</div>|<h[1-6]>.*?</h[1-6]>", " ", meta["html"], flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", html.unescape(text)).strip()
    if not meta.get("description"):
        meta["description"] = (text[:200].rsplit(" ", 1)[0] + "…") if len(text) > 200 else text
    meta["categories"] = meta.get("categories") or []
    posts.append(meta)
posts.sort(key=lambda p: p["date"], reverse=True)
# Older posts keep their page (old links work) but are not listed, in RSS, or in the sitemap.
hidden = [p for p in posts if p["date"].year < SITE["show_posts_from"]]
posts = [p for p in posts if p["date"].year >= SITE["show_posts_from"]]


def post_row(p):
    return f"""<li class="row"><a href="/post/{p['slug']}">
  <span class="row-date">{p['date'].strftime('%b')} {p['date'].day}</span>
  <span class="row-title">{esc(p['title'])}</span>
</a></li>"""


# ---------- build ----------
for d in ["post", "about", "books", "blog", "projects", "about-4", "about-me", "contact-8", "fonts"]:
    shutil.rmtree(DIST / d, ignore_errors=True)
shutil.copytree(ROOT / "static", DIST, dirs_exist_ok=True)

# home = intro + writing timeline
years = {}
for p in posts:
    years.setdefault(p["date"].year, []).append(p)
archive = "".join(f'<section class="year"><h2 class="year-h">{y}</h2><ul class="rows">{"".join(post_row(p) for p in ps)}</ul></section>'
                  for y, ps in years.items())
write("/", page(None, f"""
<section class="wrap page-head">
  <h1>{esc(SITE['name'])}</h1>
  <p class="lede">{SITE['intro']}</p>
</section>
<div class="wrap archive">{archive}</div>
""", path="/"))

# posts
for i, p in enumerate(posts + hidden):
    listed = i < len(posts)
    newer = posts[i - 1] if listed and i > 0 else None
    older = posts[i + 1] if i + 1 < len(posts) else None
    pn = "".join([
        f'<a class="pn pn-prev" href="/post/{older["slug"]}"><span class="meta">Older</span>{esc(older["title"])}</a>' if older else "<span></span>",
        f'<a class="pn pn-next" href="/post/{newer["slug"]}"><span class="meta">Newer</span>{esc(newer["title"])}</a>' if newer else "<span></span>",
    ])
    first_is_cover = p["html"].lstrip().startswith(("<figure>", '<div class="gallery"'))
    hero = "" if (first_is_cover or not p.get("cover") or p["cover"] in p["html"] or p.get("hide_cover")) else \
        f'<figure class="post-hero"><img src="{media(p["cover"], 2000)}" alt=""></figure>'
    ld = json.dumps({"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
                     "datePublished": p["date"].isoformat(), "author": {"@type": "Person", "name": "Bruce Yu Lepeng"},
                     "image": media(p.get("cover"), 1200), "url": f"{BASE}/post/{p['slug']}"})
    body = f"""
<article class="post">
  <header class="wrap-narrow post-head">
    <h1>{esc(p['title'])}</h1>
    <p class="meta">{fmt_date(p['date'])} · {p['minutes']} min read</p>
  </header>
  <div class="wrap-mid">{hero}</div>
  <div class="wrap-narrow prose">{p['html']}</div>
  {f'<nav class="wrap-narrow post-nav">{pn}</nav>' if listed else ""}
</article>
"""
    write(f"/post/{p['slug']}", page(p["title"], body, noindex=not listed, path=f"/post/{p['slug']}", desc=p["description"],
                                     image=media(p.get("cover"), 1200), kind="article",
                                     extra_head=f'<script type="application/ld+json">{ld}</script>'))

# about & books (hand-written HTML fragments)
for name, title, path in [("about.html", "About", "/about"), ("books.html", "Books", "/books")]:
    frag = (CONTENT / name).read_text(encoding="utf-8")
    frag = re.sub(r"\{\{media:([^}]+)\}\}", lambda m: media(m.group(1), 1400), frag)
    for k, v in SITE["social"].items():
        frag = frag.replace("{{" + k + "}}", v)
    write(path, page(title, frag, path=path))

# redirects from old Wix URLs
redirects = {"/about-4": "/books", "/about-me": "/about", "/contact-8": "/about#contact", "/blog": "/", "/projects": "/"}
redirects.update({f"/blog/categories/{c}": "/" for c in
                  ["anthropology", "essential-essays-for-busy-minds", "espero", "others", "volunteering/work"]})
redirects.update({f"/projects/{s}": "/" for s in
                  ["exploring-the-implementation-of-ai-in-a-cost-effective-device-for-predicting-sleep-quality",
                   "exploring-the-influence-of-science-fiction",
                   "optimum-battery-model-based-on-ahp-and-topsis"]})
redirects.update(SITE.get("redirects", {}))
for old, new in redirects.items():
    write(old, f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{new}">'
               f'<meta http-equiv="refresh" content="0; url={new}"><a href="{new}">Moved here</a>')

# 404
write("/404.html", page("Not found", """<section class="wrap page-head"><h1>Lost in the archive.</h1>
<p class="lede">That page doesn't exist (anymore). Go back to <a href="/">the writing</a>.</p></section>""", path="/404"))

# rss
items = "".join(f"""<item><title>{esc(p['title'])}</title><link>{BASE}/post/{p['slug']}</link>
<guid>{BASE}/post/{p['slug']}</guid><pubDate>{p['date'].strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate>
<description>{esc(p['description'])}</description></item>""" for p in posts)
(DIST / "rss.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>
<title>{esc(SITE['name'])}</title><link>{BASE}</link><description>{esc(SITE['description'])}</description>{items}</channel></rss>""", encoding="utf-8")

# sitemap
urls = ["/", "/books", "/about"] + [f"/post/{p['slug']}" for p in posts]
(DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                  + "".join(f"<url><loc>{BASE}{u}</loc></url>" for u in urls) + "</urlset>", encoding="utf-8")
(DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
(DIST / "CNAME").write_text("bruceyu.net\n", encoding="utf-8")

print(f"Built {len(posts)} listed + {len(hidden)} hidden posts -> {DIST}")
