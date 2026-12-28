#!/usr/bin/env python3
"""Checks dist/: links, anchors, pictures, titles, descriptions, sitemap.

    tests/check_site.py            what is inside the site
    tests/check_site.py --web      the links to other sites too
"""
import json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import config
D, BASE = ROOT / "dist", config.BASE_URL.rstrip("/"); PATH = urlparse(BASE).path
bad = []

class Page(HTMLParser):
    VOID = set("area base br col embed hr img input link meta source track wbr path".split())
    def __init__(s, f):
        super().__init__(); s.f = f; s.ids = []; s.links = []; s.files = []; s.meta = {}; s.title = ""; s.h1 = 0; s.stack = []; s.ld = []; s.alt = {}; s.canon = ""; s.heads = []
        s.feed(f.read_text()); s.close()
        if s.stack: bad.append(f"{f}: not closed {s.stack}")
    def handle_startendtag(s, t, a): s.start(t, dict(a))
    def handle_starttag(s, t, a):
        s.start(t, dict(a))
        if t not in s.VOID: s.stack.append(t)
    def handle_endtag(s, t):
        if t in s.VOID: return
        if not s.stack or s.stack.pop() != t: bad.append(f"{s.f}: </{t}> out of place, line {s.getpos()[0]}")
    def start(s, t, a):
        if a.get("id"): s.ids.append(a["id"])
        if t == "a": s.links.append(a.get("href"))
        if t == "meta": s.meta[a.get("name") or a.get("property")] = a.get("content")
        if t == "h1": s.h1 += 1
        if re.match(r"h[1-6]$", t): s.heads.append(int(t[1]))
        if t == "link":
            if a["rel"] == "canonical": s.canon = a["href"]
            elif a["rel"] == "alternate": s.alt[a["hreflang"]] = a["href"]
            else: s.files.append(a["href"])
        if t in ("img", "script") and a.get("src"): s.files.append(a["src"])
        if t == "source": s.files.append(a["srcset"])
        if t == "img" and ("alt" not in a or not a.get("width") or not a.get("height")): bad.append(f"{s.f}: picture without alt or size {a.get('src')}")
        if a.get("data-play"): s.files.append(a["data-play"])
        if a.get("data-motion"): s.files.append(a["data-motion"])
        if a.get("data-anime"): s.files.append(a["data-anime"])
    def handle_data(s, d):
        if s.stack and s.stack[-1] == "title": s.title += d
        if s.stack and s.stack[-1] == "script" and d.strip().startswith(("{", "[")): s.ld.append(json.loads(d))

pages = {f: Page(f) for f in sorted(D.rglob("*.html")) if not f.name.startswith("google")}   # not the proof for Search Console
def target(u):
    """The file an address of the site leads to."""
    p = urlparse(u).path
    if not p.startswith(PATH + "/"): return None
    f = D / p[len(PATH) + 1:]
    return f / "index.html" if p.endswith("/") else f

out = set(); titles = {}; descs = {}
for f, p in pages.items():
    n = f.relative_to(D)
    for u in p.links + p.files:
        u, frag = urldefrag(u or "")
        if u.startswith("http") and not u.startswith(BASE + "/"): out.add(u); continue
        t = f if not u else target(u)
        if t is None or not t.is_file(): bad.append(f"{n}: dead link {u}")
        elif frag and frag not in pages[t].ids: bad.append(f"{n}: no #{frag} in {t.relative_to(D)}")
    for i in {i for i in p.ids if p.ids.count(i) > 1}: bad.append(f"{n}: id {i} twice")
    if p.h1 != 1: bad.append(f"{n}: {p.h1} h1")
    for a, b in zip(p.heads, p.heads[1:]):
        if b > a + 1: bad.append(f"{n}: h{a} then h{b}")
    if n.name == "404.html": continue
    here = BASE + "/" + str(n)[:-len("index.html")]
    if p.canon != here: bad.append(f"{n}: canonical {p.canon}")
    if p.title in titles: bad.append(f"{n}: same title as {titles[p.title]}")
    if p.meta["description"] in descs: bad.append(f"{n}: same description as {descs[p.meta['description']]}")
    titles[p.title] = descs[p.meta["description"]] = n
    for l, u in p.alt.items():
        t = target(u)
        if not t.is_file() or pages[t].alt != p.alt: bad.append(f"{n}: hreflang {l} does not come back")
    if not target(p.meta["og:image"]).is_file(): bad.append(f"{n}: no sharing picture")
    if not any(x["@type"] == "BreadcrumbList" for d in p.ld for x in (d if isinstance(d, list) else [d])): bad.append(f"{n}: no BreadcrumbList")
locs = re.findall(r"<loc>(.*?)</loc>", (D / "sitemap.xml").read_text())
if sorted(locs) != sorted(p.canon for p in pages.values() if p.canon): bad.append("the sitemap and the pages differ")
if re.findall(r"<loc>(.*?)</loc>", (D / "sitemap-revim.xml").read_text()) != locs or (D / "pages.txt").read_text().split() != locs: bad.append("the sitemaps differ")
for f in ("install.sh", "install.ps1"):
    s = (D / f).read_bytes()
    if b"@BASE@" in s or not s.isascii(): bad.append(f"{f}: not ready")

if "--web" in sys.argv:
    def head(u):
        try:
            urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).close()
        except Exception as e: return f"{u}: {e}"
    with ThreadPoolExecutor(8) as ex: bad += [r for r in ex.map(head, sorted(out)) if r]
    print(len(out), "links to other sites")
print(len(pages), "pages,", sum(len(p.links) for p in pages.values()), "links")
print("\n".join(bad) or "all is well"); sys.exit(bool(bad))
