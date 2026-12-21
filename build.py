#!/usr/bin/env python3
"""Build the Research Notes site.

Reads the JSON files in content/ and writes a complete static website to _site/.
Only uses the Python standard library, so it runs anywhere (locally or in GitHub Actions).

    python3 build.py            # build into _site/
    python3 -m http.server -d _site 8000   # preview at http://localhost:8000
"""
from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import math
import re
import shutil
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def asset_version(name: str) -> str:
    """Short content hash, added as ?v=... so browsers fetch a changed file straight away."""
    return hashlib.sha1((ROOT / "assets" / name).read_bytes()).hexdigest()[:8]


CSS_V = asset_version("style.css")
JS_V = asset_version("site.js")
CONTENT = ROOT / "content"
OUT = ROOT / "_site"
STATIC_DIRS = ["assets", "images", "media"]

esc = lambda s: html.escape(str(s or ""), quote=True)


def load(name):
    return json.loads((CONTENT / name).read_text(encoding="utf-8"))


SITE = load("site.json")
BASE = SITE["url"].rstrip("/")


def abs_url(path: str) -> str:
    return BASE + "/" + path.lstrip("/")


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", " ", s or "")).replace("  ", " ").strip()


def fmt_date(d: str) -> str:
    x = dt.date.fromisoformat(d)
    return f"{x.strftime('%b')} {x.day}, {x.year}"


def image_size(path: Path):
    """Return (width, height) for a PNG or JPEG, or None."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
            i += 2 + seg_len
    return None


def img_tag(src: str, alt: str, cls: str = "", lazy: bool = True) -> str:
    size = image_size(ROOT / src)
    dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
    c = f' class="{cls}"' if cls else ""
    loading = ' loading="lazy" decoding="async"' if lazy else ""
    return f'<img{c} src="/{esc(src)}" alt="{esc(alt)}"{dims}{loading}>'


# ---------------------------------------------------------------- icons
ICONS = {
    "email": '<path d="M2 4h20v16H2V4zm2 2v.01L12 13l8-6.99V6H4zm16 3.24l-7.4 6.48a1 1 0 0 1-1.2 0L4 9.24V18h16V9.24z"/>',
    "google scholar": '<path d="M12 3L1 9l4 2.18v6L12 21l7-3.82v-6L21 9l-11-6zm0 2.24L18.11 9 12 12.76 5.89 9 12 5.24zM7 12.36l5 2.73 5-2.73v3.9L12 19l-5-2.74v-3.9z"/>',
    "linkedin": '<path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3V9zm7 0h3.8v1.64h.05c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.78 2.65 4.78 6.1V21h-4v-5.3c0-1.26-.02-2.88-1.75-2.88-1.76 0-2.03 1.37-2.03 2.79V21h-4V9z"/>',
    "researchgate": '<path d="M19.6 5.2c-1-1.2-2.5-1.9-4.4-1.9-2.5 0-4.3 1.2-5 3.1L9 4.8H4.5v.4c1 0 1.6.1 1.6 1.3v11.9c0 1.2-.6 1.3-1.6 1.3v.4H10v-.4c-1 0-1.6-.1-1.6-1.3v-4.9h1.4c.4 1 1 1.9 1.7 2.7 1.1 1.2 2.5 2 4.4 2 1.9 0 3.4-.6 4.4-1.9 1-1.2 1.5-2.9 1.5-4.9 0-2-.5-3.7-1.5-4.9zM14.7 15c-1.9 0-3.1-1.6-3.1-4.5s1.2-4.5 3.1-4.5 3.1 1.6 3.1 4.5-1.2 4.5-3.1 4.5z"/>',
    "twitter / x": '<path d="M18.9 2H22l-7.6 8.7L23 22h-7l-5.5-6.6L4 22H1l8.1-9.3L1 2h7.2l5 6L18.9 2zm-1.2 18h1.7L7.4 4H5.6l12.1 16z"/>',
    "medium": '<path d="M13.5 12a6.75 6.75 0 1 1-13.5 0 6.75 6.75 0 0 1 13.5 0zm7.4 0c0 3.5-1.5 6.4-3.4 6.4s-3.4-2.9-3.4-6.4 1.5-6.4 3.4-6.4 3.4 2.9 3.4 6.4zM24 12c0 3.2-.5 5.7-1.2 5.7s-1.2-2.6-1.2-5.7.5-5.7 1.2-5.7S24 8.8 24 12z"/>',
    "orcid": '<path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10 10-4.5 10-10S17.5 2 12 2zM7.4 6.5c.7 0 1.2.5 1.2 1.2s-.5 1.2-1.2 1.2-1.2-.5-1.2-1.2.5-1.2 1.2-1.2zM6.6 9.9h1.6v8H6.6v-8zm3.6 0h3.1c3 0 4.3 2.1 4.3 4s-1.4 4-4.3 4h-3.1v-8zm1.6 1.4v5.2h1.4c2.1 0 2.9-1.5 2.9-2.6s-.8-2.6-2.9-2.6h-1.4z"/>',
    "rss": '<path d="M5 3a16 16 0 0 1 16 16h-3A13 13 0 0 0 5 6V3zm0 6a10 10 0 0 1 10 10h-3a7 7 0 0 0-7-7V9zm1.5 6.5a2 2 0 1 1 0 4 2 2 0 0 1 0-4z"/>',
    "link": '<path d="M3.9 12a4.1 4.1 0 0 1 4.1-4.1h4v1.6H8a2.5 2.5 0 1 0 0 5h4V16H8a4.1 4.1 0 0 1-4.1-4zm7.1-.8h6v1.6h-6v-1.6zM16 7.9h4a4.1 4.1 0 1 1 0 8.2h-4v-1.6h4a2.5 2.5 0 1 0 0-5h-4V7.9z"/>',
}


def icon(name: str) -> str:
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS.get(name.strip().lower(), ICONS["link"])}</svg>'


def contact_links(contacts, cls="contact-icons") -> str:
    items = "".join(
        f'<a href="{esc(c["href"])}"{"" if c["href"].startswith("mailto:") else " target=\"_blank\" rel=\"noopener\""} '
        f'aria-label="{esc(c["label"])}" title="{esc(c["label"])}">{icon(c["label"])}</a>'
        for c in contacts or []
    )
    return f'<div class="{cls}">{items}</div>'


# ---------------------------------------------------------------- page shell
THEME_BOOT = """<script>(function(){var d=document.documentElement;d.classList.add('js');try{var t=localStorage.getItem('theme');if(t==='light'||t==='dark')d.setAttribute('data-theme',t);}catch(e){}})();</script>"""



def page(*, path: str, title: str, description: str, body: str, active: str = "", image: str | None = None,
         og_type: str = "website", jsonld: dict | None = None, body_class: str = "", post_count: int = 0,
         noindex: bool = False) -> str:
    full_title = title if title == SITE["title"] else f"{title} · {SITE['title']}"
    canonical = abs_url(path)
    img = abs_url(image or SITE["default_image"])
    verify = SITE.get("google_site_verification")
    nav = "".join(
        f'<a href="{href}"{" class=\"active\" aria-current=\"page\"" if key == active else ""}><span class="nav-label">{label}</span></a>'
        for key, label, href in (("home", "Home", "/"), ("archive", "Archive", "/archive/"), ("about", "About", "/about/"))
    )
    about = load("about.json")
    contacts = about.get("contacts", [])
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="{esc(SITE['author'])}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{canonical}">'}
{f'<meta name="google-site-verification" content="{esc(verify)}">' if verify else ''}
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#F5F1E8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#14160F" media="(prefers-color-scheme: dark)">
<meta property="og:site_name" content="{esc(SITE['title'])}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="{esc(SITE.get('twitter', ''))}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE['title'])}" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={CSS_V}">
{THEME_BOOT}
{ld}
</head>
<body class="{body_class}">
<a class="skip-link" href="#main">Skip to content</a>
<header class="masthead" id="masthead">
  <div class="wrap">
    <div class="masthead-row">
      <a class="site-title" id="site-title" href="/" aria-label="{esc(SITE['title'])}, home">
        <span class="title-text">{esc(SITE['title'])}</span><span class="title-initials" aria-hidden="true">RN</span><span class="dot" aria-hidden="true">.</span>
      </a>
      <div class="masthead-actions">
        <nav class="primary-nav" id="primary-nav" aria-label="Main"><span class="nav-pill" id="nav-pill" aria-hidden="true"></span>{nav}</nav>
        <button class="theme-toggle" id="theme-toggle" type="button" role="switch" aria-checked="false" aria-label="Dark mode" title="Dark mode"><span class="knob" aria-hidden="true"></span></button>
      </div>
    </div>
    <div class="masthead-meta"><span>{post_count} {'story' if post_count == 1 else 'stories'}</span></div>
  </div>
  {'<div class="read-progress" aria-hidden="true"><span id="read-progress-bar"></span></div>' if 'is-post' in body_class else ''}
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-inner">
    <span>© {dt.date.today().year} {esc(SITE['author'])} · {esc(SITE['title'])}</span>
    {contact_links(contacts, "footer-icons")}
  </div>
</footer>
<script src="/assets/site.js?v={JS_V}" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- blocks
def render_body(blocks) -> str:
    out = []
    for b in blocks:
        t = b.get("type", "p")
        text = b.get("text", "")
        if t == "h2":
            out.append(f"<h2>{text}</h2>")
        elif t == "quote":
            out.append(f"<blockquote>{text}</blockquote>")
        elif t == "image":
            cap = f"<figcaption>{b['caption']}</figcaption>" if b.get("caption") else ""
            href = "/" + b["src"]
            out.append(f'<figure class="post-figure"><a href="{esc(href)}" target="_blank" rel="noopener" title="Open full size">'
                       f'{img_tag(b["src"], b.get("alt", ""))}</a>{cap}</figure>')
        elif text.lstrip().startswith("•"):
            items = [re.sub(r"^\s*•\s*", "", x) for x in re.split(r"<br\s*/?>", text) if x.strip()]
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>")
        else:
            out.append(f"<p>{text}</p>")
    return "\n".join(out)


def reading_minutes(blocks) -> int:
    words = sum(len(strip_tags(b.get("text", "")).split()) for b in blocks)
    return max(1, round(words / 220))


# ---------------------------------------------------------------- data
def load_posts():
    manifest = load("posts.json")
    posts = []
    for m in manifest:
        data = load(m["file"])
        first_img = next((b["src"] for b in data["body"] if b.get("type") == "image"), None)
        summary = m.get("summary") or strip_tags(next((b["text"] for b in data["body"] if b.get("type", "p") == "p"), ""))[:180]
        posts.append({
            **m,
            "title": data["title"],
            "date": data.get("date") or m["date"],
            "body": data["body"],
            "summary": summary,
            "image": first_img,
            "minutes": reading_minutes(data["body"]),
            "url": f"/posts/{m['id']}/",
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower().replace("'", "")).strip("-")


def entry_html(p, i) -> str:
    journal = f'<span class="entry-journal">{esc(p["journal"])}</span>' if p.get("journal") else ""
    topics = p.get("topics", [])
    tags = "".join(f'<span class="entry-tag">{esc(t)}</span>' for t in topics)
    tags = f'<div class="entry-tags">{tags}</div>' if tags else ""
    data = " ".join(slugify(t) for t in topics)
    thumb = ""
    if p.get("image"):
        t = "images/thumbs/" + Path(p["image"]).stem + ".jpg"
        src = t if (ROOT / t).exists() else p["image"]
        thumb = f'<div class="entry-thumb" aria-hidden="true">{img_tag(src, "", "")}</div>'
    return f"""
    <article class="entry{' has-thumb' if thumb else ''}" data-topics="{data}">
      <div class="entry-num" aria-hidden="true">{i + 1:02d}</div>
      <div class="entry-main">
        <h3 class="entry-title"><a href="{p['url']}">{esc(p['title'])}</a></h3>
        <p class="entry-summary">{esc(p['summary'])}</p>
        <div class="entry-meta"><time datetime="{p['date']}">{fmt_date(p['date'])}</time><span>{p['minutes']} min read</span>{journal}</div>
        {tags}
      </div>
      {thumb}
    </article>"""


def list_html(posts) -> str:
    return "".join(entry_html(p, i) for i, p in enumerate(posts)) or '<p class="empty-note">No posts yet.</p>'


# ---------------------------------------------------------------- pages
def build_home(posts):
    body = f"""
<section class="hero-heading wrap">
  <h1>Every paper has a <span class="story-word">story</span>.</h1>
</section>
<section class="video-hero" id="video-hero" aria-label="Introduction">
  <div class="video-hero-inner" id="video-hero-inner">
    <video id="hero-video" src="/media/hero.mp4" poster="/media/hero-poster.jpg" muted playsinline preload="none" aria-hidden="true"></video>
  </div>
  <div class="post-video-cta" id="post-video-cta">
    <p class="lede">{esc(SITE['lede'])}</p>
    <a class="cta" href="/archive/">Read the archive →</a>
  </div>
</section>
<section class="wrap list-section">
  <div class="list-header"><h2>Recent posts</h2><span>{len(posts)} total</span></div>
  <div class="entries">{list_html(posts)}</div>
</section>"""
    about = load("about.json")
    jsonld = {
        "@context": "https://schema.org", "@type": "WebSite", "name": SITE["title"], "url": abs_url("/"),
        "description": SITE["description"], "author": {"@type": "Person", "name": about["name"], "url": abs_url("/about/")},
    }
    return page(path="/", title=SITE["title"], description=SITE["description"], body=body, active="home",
                jsonld=jsonld, body_class="is-home", post_count=len(posts))


def build_archive(posts):
    # topic chips: "All" first, then each topic, most papers first
    counts = {}
    for p in posts:
        for t in p.get("topics", []):
            counts[t] = counts.get(t, 0) + 1
    order = sorted(counts, key=lambda t: (-counts[t], t))
    chips = [f'<button type="button" class="chip active" data-topic="all" aria-pressed="true">All</button>']
    chips += [f'<button type="button" class="chip" data-topic="{slugify(t)}" aria-pressed="false">{esc(t)}</button>'
              for t in order]
    paper_word = "story" if len(posts) == 1 else "stories"
    body = f"""
<section class="wrap list-section page-top">
  <header class="archive-head">
    <h1 class="kicker">Archive · {len(posts)} {paper_word}</h1>
    <div class="chips" role="group" aria-label="Filter by topic">{''.join(chips)}</div>
  </header>
  <p class="sr-only" id="filter-status" aria-live="polite"></p>
  <div class="entries" id="entries">{list_html(posts)}</div>
</section>"""
    return page(path="/archive/", title="Archive", description=f"All posts on {SITE['title']}: the stories behind {SITE['author']}'s papers.",
                body=body, active="archive", post_count=len(posts))


def build_post(p, older, newer, count):
    doi_url = f"https://doi.org/{p['doi']}" if p.get("doi") else None
    paper = ""
    if p.get("paper_title"):
        link = f'<a href="{doi_url}" target="_blank" rel="noopener">{esc(p["paper_title"])}</a>' if doi_url else esc(p["paper_title"])
        jr = f'<span class="paper-journal">{esc(p.get("journal", ""))} · {p["date"][:4]}</span>' if p.get("journal") else ""
        paper = f'<aside class="paper-card"><span class="paper-label">The paper</span>{link}{jr}</aside>'
    share_url = abs_url(p["url"])
    from urllib.parse import quote
    share = f"""
      <div class="post-actions">
        <button type="button" class="chip" data-copy="{share_url}">{icon('link')}<span>Copy link</span></button>
        <a class="chip" href="https://www.linkedin.com/sharing/share-offsite/?url={quote(share_url, safe='')}" target="_blank" rel="noopener">{icon('linkedin')}<span>Share</span></a>
        <a class="chip" href="https://twitter.com/intent/tweet?url={quote(share_url, safe='')}&amp;text={quote(p['title'], safe='')}" target="_blank" rel="noopener">{icon('twitter / x')}<span>Post</span></a>
        {f'<a class="chip chip-strong" href="{doi_url}" target="_blank" rel="noopener">Read the paper →</a>' if doi_url else ''}
      </div>"""
    nav_items = []
    if newer:
        nav_items.append(f'<a class="post-nav-item" href="{newer["url"]}"><span>← Newer post</span>{esc(newer["title"])}</a>')
    if older:
        nav_items.append(f'<a class="post-nav-item older" href="{older["url"]}"><span>Older post →</span>{esc(older["title"])}</a>')
    body = f"""
<article class="wrap post page-top">
  <a class="back-link" href="/archive/">← All posts</a>
  <header class="post-head">
    <div class="post-meta-row"><time datetime="{p['date']}">{fmt_date(p['date'])}</time><span>{p['minutes']} min read</span></div>
    <h1>{esc(p['title'])}</h1>
    <p class="post-dek">{esc(p['summary'])}</p>
    {paper}
  </header>
  <div class="post-body">
{render_body(p['body'])}
  </div>
  <footer class="post-foot">
    {share}
    <nav class="post-nav" aria-label="More posts">{''.join(nav_items)}</nav>
  </footer>
</article>"""
    about = load("about.json")
    jsonld = {
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["summary"],
        "datePublished": p["date"], "dateModified": p["date"], "url": share_url, "mainEntityOfPage": share_url,
        "image": abs_url(p["image"] or SITE["default_image"]),
        "author": {"@type": "Person", "name": about["name"], "url": abs_url("/about/")},
        "publisher": {"@type": "Person", "name": about["name"]},
    }
    if doi_url:
        jsonld["citation"] = {"@type": "ScholarlyArticle", "name": p.get("paper_title"), "url": doi_url,
                              "isPartOf": {"@type": "Periodical", "name": p.get("journal")}}
    return page(path=p["url"], title=p["title"], description=p["summary"], body=body, active="archive",
                image=p["image"], og_type="article", jsonld=jsonld, body_class="is-post", post_count=count)


def cv_item(period, title, place, note, image, url=None):
    logo = f'<span class="cv-logo">{img_tag(image, "", "")}</span>' if image else "<span></span>"
    head = f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(title)}</a>' if url else esc(title)
    return (f'<li>{logo}<div><h3>{head}</h3><p>{esc(place)}</p><time>{esc(period)}</time>'
            + (f'<p class="cv-note">{esc(note)}</p>' if note else "") + "</div></li>")


def cv_group(label, rows):
    return f'<section class="cv-group"><h2>{esc(label)}</h2><ul>{"".join(rows)}</ul></section>' if rows else ""


def lab_item(r):
    """Research entry: the lab name leads, then role and institution."""
    lab = r.get("lab")
    if not lab:
        return cv_item(r["period"], r["role"], r["place"], r.get("note"), r.get("image"), r.get("link"))
    place = r["place"].removeprefix(lab).lstrip(", ")
    return cv_item(r["period"], lab, f'{r["role"]}, {place}', r.get("note"), r.get("image"), r.get("link"))


# ---------------------------------------------------------------- research map (About page)
AREA_SHORT = {"epilepsy": "Epilepsy", "sleep": "Sleep", "dementia": "Dementia", "movement": "Movement",
              "stroke": "Stroke", "headache": "Headache", "neuroimmunology": "Neuroimmunology", "beyond": "Beyond neurology"}


def item_link(it):
    if it.get("doi"):
        return f"https://doi.org/{it['doi']}"
    return it.get("url")


def flow_svg(areas, methods, items, cls, W, H, x0, x1, gap, short, wrap):
    """One flow drawing: topics on the left, methods on the right, bands as thick as the amount of work."""
    n = len(items)
    unit = (H - gap * (len(areas) - 1)) / n
    gap_r = (H - unit * n) / max(len(methods) - 1, 1)
    BAR = 10
    count = lambda a, m: sum(1 for it in items if it["area"] == a and it["method"] == m)

    def label(x, y, text, anchor):
        words = text.split(" ")
        lines = [text]
        if wrap and len(text) > 14 and len(words) > 1:      # split near the middle on phones
            k = min(range(1, len(words)), key=lambda c: abs(len(" ".join(words[:c])) - len(" ".join(words[c:]))))
            lines = [" ".join(words[:k]), " ".join(words[k:])]
        y -= (len(lines) - 1) * 0.6 * wrap
        spans = "".join(f'<tspan x="{x}" dy="{"0.35em" if q == 0 else f"{wrap * 1.2:.1f}"}">{esc(t)}</tspan>' for q, t in enumerate(lines))
        return f'<text x="{x}" y="{y:.1f}" text-anchor="{anchor}">{spans}</text>'

    nodes, bands, start = [], [], {}
    y = 0.0
    for m in methods:
        h = unit * sum(count(a["id"], m["id"]) for a in areas)
        start[m["id"]] = y
        nodes.append(f'<g class="flow-node flow-method" data-method="{m["id"]}" role="button" tabindex="0" aria-pressed="false" aria-label="{esc(m["name"])}">'
                     f'<rect class="flow-hit" x="{x1}" y="{y - gap_r / 2:.1f}" width="{W - x1}" height="{h + gap_r:.1f}"/>'
                     f'<rect class="flow-bar" x="{x1}" y="{y:.1f}" width="{BAR}" height="{h:.1f}"/>{label(x1 + BAR + 10, y + h / 2, m["name"], "start")}</g>')
        y += h + gap_r
    y = 0.0
    for a in areas:
        top = y
        for m in methods:
            t = unit * count(a["id"], m["id"])
            if not t:
                continue
            q, r = top, start[m["id"]]
            c, e, f = (x0 + x1) / 2, x0 + 1.5, x1 - 1.5
            bands.append(f'<path class="flow-band a-{a["id"]}" data-area="{a["id"]}" data-method="{m["id"]}" '
                         f'd="M{e} {q + .6:.1f}C{c} {q + .6:.1f} {c} {r + .6:.1f} {f} {r + .6:.1f}V{r + t - .6:.1f}C{c} {r + t - .6:.1f} {c} {q + t - .6:.1f} {e} {q + t - .6:.1f}Z"/>')
            top += t
            start[m["id"]] += t
        h = top - y
        name = AREA_SHORT.get(a["id"], a["name"]) if short else a["name"]
        nodes.append(f'<g class="flow-node flow-area a-{a["id"]}" data-area="{a["id"]}" role="button" tabindex="0" aria-pressed="false" aria-label="{esc(a["name"])}">'
                     f'<rect class="flow-hit" x="0" y="{y - gap / 2:.1f}" width="{x0}" height="{h + gap:.1f}"/>'
                     f'<rect class="flow-bar" x="{x0 - BAR}" y="{y:.1f}" width="{BAR}" height="{h:.1f}"/>{label(x0 - BAR - 10, y + h / 2, name, "end")}</g>')
        y += h + gap
    return (f'<svg class="flow-svg {cls}" viewBox="0 -8 {W} {H + 16}" role="group" aria-label="Flow from research topics to the methods used">'
            f'<g class="flow-bands">{"".join(bands)}</g>{"".join(nodes)}</svg>')


def research_map_html():
    """'What I study, and how': topics flowing into methods, drawn from content/research.json."""
    path = CONTENT / "research.json"
    if not path.exists():
        return ""
    data = json.loads(path.read_text(encoding="utf-8"))
    items = [it for it in data["items"] if it.get("show", True)]
    known = {m["id"] for m in data["methods"]}
    for it in items:
        if it.get("method") not in known:
            raise SystemExit(f'research.json: add a "method" ({", ".join(sorted(known))}) to: {it["title"]}')
    methods = [m for m in data["methods"] if any(it["method"] == m["id"] for it in items)]
    # A–Z by name; "Beyond neurology" always last
    areas = sorted((a for a in data["areas"] if any(it["area"] == a["id"] for it in items)),
                   key=lambda a: (a["id"] == "beyond", a["name"].lower()))
    posts_by_id = {p["id"]: p for p in load_posts()}

    lis = []
    for a in areas:
        for it in sorted((x for x in items if x["area"] == a["id"]), key=lambda x: (x["kind"] != "paper", -x["year"])):
            href = item_link(it)
            title = f'<a href="{esc(href)}" target="_blank" rel="noopener">{esc(it["title"])}</a>' if href else esc(it["title"])
            post = posts_by_id.get(it.get("story"))
            story = f' <a class="area-story" href="{post["url"]}">Read the story →</a>' if post else ""
            kind = "Journal" if it["kind"] == "paper" else "Abstract"
            lis.append(f'<li class="a-{a["id"]} k-{it["kind"]}" data-area="{a["id"]}" data-method="{it["method"]}"><span class="area-li-mark" aria-hidden="true"></span>'
                       f'<div>{title}<span class="area-li-meta">{kind} · {esc(it["venue"])} · {it["year"]}</span>{story}</div></li>')
    wide = flow_svg(areas, methods, items, "flow-wide", 1100, 600, 320, 866, 16, False, 0)
    small = flow_svg(areas, methods, items, "flow-small", 360, 560, 124, 270, 14, True, 12)
    return f"""
  <section class="work-map" id="research-areas" aria-labelledby="wm-h">
    <h2 id="wm-h">What I study, and how</h2>
    <div class="flow-hint"><p>Choose a topic, a method or a band to see the papers.</p><button type="button" class="flow-all" id="flow-all" aria-controls="flow-panel">See all papers</button></div>
    <div class="flow" id="flow">{wide}{small}</div>
    <div class="flow-panel" id="flow-panel" role="region" aria-labelledby="flow-title">
      <div class="flow-head"><h3 id="flow-title" aria-live="polite">All papers and abstracts</h3><button type="button" class="flow-close" id="flow-close" aria-label="Close the list of papers"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
      <ul class="flow-list">{"".join(lis)}</ul>
    </div>
  </section>"""


def build_about(count):
    a = load("about.json")
    photo = img_tag(a["photo"], f"Portrait of {a['name']}", "profile-photo", lazy=False) if a.get("photo") else ""
    bio = f'<p class="profile-bio">{esc(a.get("bio", ""))}</p>{contact_links(a.get("contacts"))}'
    # One tab per section, in this order; a section with no entries gets no tab.
    sections = [
        ("me", "About", bio),
        ("experience", "Experience", cv_group("Research experience", [lab_item(r) for r in a.get("research", [])])),
        ("work", "My Work", research_map_html()),
        ("education", "Education", cv_group("Education", [cv_item(r["period"], r["degree"], r["place"], r.get("note"), r.get("image")) for r in a.get("education", [])])),
        ("awards", "Awards", cv_group("Awards", [cv_item(r["period"], r["title"], r["place"], r.get("note"), r.get("image")) for r in a.get("awards", [])])),
        ("news", "News", cv_group("News & media", [cv_item(r["period"], r["title"], r["place"], r.get("note"), r.get("image"), r.get("url")) for r in a.get("media", [])])),
    ]
    sections = [x for x in sections if x[2]]
    tabs = "".join(f'<button type="button" role="tab" class="side-tab{" active" if n == 0 else ""}" id="tab-{k}" aria-controls="panel-{k}" '
                   f'aria-selected="{"true" if n == 0 else "false"}" tabindex="{0 if n == 0 else -1}">{esc(label)}</button>'
                   for n, (k, label, _) in enumerate(sections))
    panels = "".join(f'<div class="side-panel{" active" if n == 0 else ""}" id="panel-{k}" role="tabpanel" aria-labelledby="tab-{k}">{html}</div>'
                     for n, (k, _, html) in enumerate(sections))
    body = f"""
<section class="wrap page-top about">
  <div class="about-side">
    {photo}
    <div class="side-tabs" role="tablist" aria-orientation="vertical" aria-label="About sections">{tabs}</div>
  </div>
  <div class="about-main">
    <header class="profile-head">
      <h1>{esc(a['name'])}</h1>
      {f'<p class="profile-title">{esc(a["title"])}</p>' if a.get('title') else ''}
    </header>
    {panels}
  </div>
</section>"""
    same_as = [c["href"] for c in a.get("contacts", []) if c["href"].startswith("http")]
    jsonld = {
        "@context": "https://schema.org", "@type": "ProfilePage",
        "mainEntity": {
            "@type": "Person", "name": a["name"], "url": abs_url("/about/"), "image": abs_url(a.get("photo", "")),
            "jobTitle": a.get("title"), "description": a.get("bio"), "sameAs": same_as,
            "affiliation": [{"@type": "Organization", "name": r["place"]} for r in a.get("research", [])],
            "alumniOf": [{"@type": "Organization", "name": e["place"]} for e in a.get("education", [])],
        },
    }
    desc = f"{a['name']}: {a.get('title', '')}. " + strip_tags(a.get("bio", ""))[:110].rsplit(" ", 1)[0] + "…"
    return page(path="/about/", title=f"About {a['name']}", description=desc, body=body, active="about",
                image=a.get("photo"), og_type="profile", jsonld=jsonld, post_count=count)


def build_404(count):
    body = """
<section class="wrap page-top not-found">
  <p class="eyebrow">404</p>
  <h1>This page isn't here.</h1>
  <p>The link may be old or mistyped. Try the <a href="/">home page</a> or the <a href="/archive/">full archive</a>.</p>
</section>"""
    return page(path="/404.html", title="Page not found", description="Page not found.", body=body, noindex=True, post_count=count)


# ---------------------------------------------------------------- feeds
def build_sitemap(posts) -> str:
    latest = max(p["date"] for p in posts) if posts else dt.date.today().isoformat()
    urls = [("/", latest), ("/archive/", latest), ("/about/", latest)] + [(p["url"], p["date"]) for p in posts]
    rows = "".join(f"  <url><loc>{abs_url(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n'


def build_feed(posts) -> str:
    def rfc822(d):
        return dt.datetime.fromisoformat(d).strftime("%a, %d %b %Y 00:00:00 +0000")
    items = "".join(f"""  <item>
    <title>{esc(p['title'])}</title>
    <link>{abs_url(p['url'])}</link>
    <guid isPermaLink="true">{abs_url(p['url'])}</guid>
    <pubDate>{rfc822(p['date'])}</pubDate>
    <description>{esc(p['summary'])}</description>
  </item>
""" for p in posts)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{esc(SITE['title'])}</title>
  <link>{abs_url('/')}</link>
  <description>{esc(SITE['description'])}</description>
  <language>en</language>
  <atom:link href="{abs_url('/feed.xml')}" rel="self" type="application/rss+xml"/>
{items}</channel>
</rss>
"""


# ---------------------------------------------------------------- main
def write(rel: str, text: str):
    f = OUT / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for d in STATIC_DIRS:
        if (ROOT / d).exists():
            shutil.copytree(ROOT / d, OUT / d)

    posts = load_posts()
    n = len(posts)
    write("index.html", build_home(posts))
    write("archive/index.html", build_archive(posts))
    write("about/index.html", build_about(n))
    for i, p in enumerate(posts):
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < n else None
        write(f"posts/{p['id']}/index.html", build_post(p, older, newer, n))
    write("404.html", build_404(n))
    write("sitemap.xml", build_sitemap(posts))
    write("feed.xml", build_feed(posts))
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {abs_url('/sitemap.xml')}\n")
    write(".nojekyll", "")
    print(f"Built {n} posts + home, archive, about, 404 into {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
