"""Import articles from the Lendd blog (lendd.com.au, Wix) for the Resources section.

Afkar has Lendd's permission to republish these articles. Each one is saved as
includes/articles/<slug>.json with its cover image in assets/articles/<slug>.jpg,
and article.php renders it with a canonical link back to the Lendd original.

Usage (from the repo root):
    python3 tools/import_lendd.py tools/lendd-articles.txt

The list file has one "Category | slug" line per article; blank lines and # comments
are ignored. Re-running overwrites existing articles, so it's safe to add to the list.
Needs Pillow (pip install pillow) for resizing the cover images.
"""
import html
import io
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "includes" / "articles"
IMAGES = ROOT / "assets" / "articles"
UA = {"User-Agent": "Mozilla/5.0 (compatible; MyLendingPartner article import)"}

# Inline tags kept inside paragraphs; everything else is unwrapped
INLINE = {"strong", "b", "em", "i", "a", "br"}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=30).read()


def meta(page, prop):
    m = re.search(rf'<meta property="{prop}" content="([^"]*)"', page)
    return html.unescape(m.group(1)) if m else ""


def clean_inline(fragment):
    """Keep only simple inline formatting and safe links."""
    def tag(m):
        closing, name, attrs = m.group(1), m.group(2).lower(), m.group(3)
        if name not in INLINE:
            return ""
        if name == "b":
            name = "strong"
        if name == "i":
            name = "em"
        if name == "br":
            return "<br>"
        if closing:
            return f"</{name}>"
        if name == "a":
            href = re.search(r'href="([^"]+)"', attrs)
            # Author profile links point into Lendd's site chrome, so drop them
            if not href or "/profile/" in href.group(1):
                return "<a>"
            return f'<a href="{href.group(1)}" target="_blank" rel="noopener nofollow">'
        return f"<{name}>"

    out = re.sub(r"<(/?)(\w+)([^>]*)>", tag, fragment)
    out = re.sub(r"<a>(.*?)</a>", r"\1", out, flags=re.S)
    out = re.sub(r"\s+", " ", out).strip()
    # Dash lists ("– slab;– frame") lose their line breaks in Wix markup; put them back
    out = re.sub(r"([;:,.])\s*(–|-)\s", r"\1<br>\2 ", out)
    return re.sub(r"^(<br>)+|(<br>)+$", "", out)


def body_html(page, title):
    """Article blocks in order: paragraphs, subheadings and lists."""
    start = page.find('data-hook="post-title"')
    end = page.find('data-hook="post-footer"', start)
    region = page[start:end]
    first = region.find('id="viewer-')
    region = region[first:] if first > 0 else region

    blocks = []
    for m in re.finditer(r"<(h[1-6]|p|ul|ol)\b[^>]*>(.*?)</\1>", region, re.S):
        name, inner = m.group(1), m.group(2)
        if name in ("ul", "ol"):
            items = [clean_inline(li) for li in re.findall(r"<li\b[^>]*>(.*?)</li>", inner, re.S)]
            items = [i for i in items if re.sub(r"<[^>]+>", "", i).strip()]
            if items:
                blocks.append(f"<{name}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{name}>")
            continue
        text = clean_inline(inner)
        plain = html.unescape(re.sub(r"<[^>]+>", "", text)).strip()
        if not plain or plain == title or re.match(r"^Updated:", plain):
            continue
        if name.startswith("h"):
            blocks.append(f"<h2>{plain}</h2>" if name in ("h1", "h2") else f"<h3>{plain}</h3>")
        else:
            blocks.append(f"<p>{text}</p>")
    return "\n".join(blocks)


def save_cover(url, slug):
    """Download the full-size Wix original, resize to max 1200px wide, save as JPEG."""
    m = re.match(r"(https://static\.wixstatic\.com/media/[^/]+)", url)
    if not m:
        return ""
    # Some originals are refused (403); fall back to the sized copy Wix serves on the page
    for candidate in (m.group(1), url):
        try:
            data = fetch(candidate)
            break
        except urllib.error.HTTPError:
            data = None
    if not data:
        return ""
    img = Image.open(io.BytesIO(data)).convert("RGB")
    img.thumbnail((1200, 1200))
    path = IMAGES / f"{slug}.jpg"
    img.save(path, quality=82, optimize=True, progressive=True)
    return f"assets/articles/{slug}.jpg"


def import_article(category, slug, order):
    url = f"https://www.lendd.com.au/post/{slug}"
    page = fetch(url).decode("utf-8", "ignore")
    title = meta(page, "og:title")
    date = re.search(r'"datePublished":"([0-9-]{10})', page)
    body = body_html(page, title)
    first_p = re.search(r"<p>(.*?)</p>", body, re.S)
    excerpt = html.unescape(re.sub(r"<[^>]+>", "", first_p.group(1))) if first_p else meta(page, "og:description")
    if len(excerpt) > 180:
        excerpt = excerpt[:180].rsplit(" ", 1)[0] + "…"
    article = {
        "slug": slug,
        "order": order,
        "category": category,
        "title": title,
        "date": date.group(1) if date else "",
        "source": url,
        "image": save_cover(meta(page, "og:image"), slug),
        "excerpt": excerpt,
        "html": body,
    }
    (DATA / f"{slug}.json").write_text(json.dumps(article, ensure_ascii=False, indent=1))
    return article


def main(list_file):
    DATA.mkdir(parents=True, exist_ok=True)
    IMAGES.mkdir(parents=True, exist_ok=True)
    lines = [l.split("#", 1)[0].strip() for l in Path(list_file).read_text().splitlines()]
    entries = [tuple(p.strip() for p in l.split("|", 1)) for l in lines if l]
    for order, (category, slug) in enumerate(entries, 1):
        a = import_article(category, slug, order)
        words = len(re.sub(r"<[^>]+>", " ", a["html"]).split())
        print(f'{order:2}. {a["date"]}  {words:5}w  img={"yes" if a["image"] else "NO "}  {a["title"]}')
        time.sleep(0.5)


if __name__ == "__main__":
    main(sys.argv[1])
