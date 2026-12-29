#!/usr/bin/env python3
"""Builds the ReVim site into dist/. Python 3.8 or later, nothing to install.

    ./build.py            build
    ./build.py --serve    build, then serve on http://localhost:8000
"""
import hashlib, html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "content"), str(ROOT / "tools")]
import config, md
from scenes import scene, all_scene
from plugins import GROUPS, PLUGINS
from text import T

BASE = config.BASE_URL.rstrip("/")
PATH = urlparse(BASE).path                 # "/revim", or "" with an own domain
OUT = ROOT / "dist"
MEDIA = json.loads((ROOT / "content/media.json").read_text())
ORDER = [p for g in GROUPS for p in g[2]]
GH = f"https://github.com/{config.OWNER}"
esc = html.escape

def rev(rel):
    """Address of a static file, with a mark that changes with its content."""
    h = hashlib.sha256((ROOT / "static" / rel).read_bytes()).hexdigest()[:8]
    return f"{PATH}/{rel}?v={h}"

def url(lang, name=""):
    return f"{PATH}{'/fr' if lang == 'fr' else ''}/{f'plugins/{name}/' if name else ''}"

def absolute(path): return BASE + path[len(PATH):]

FLAGS = {
 "en": '<svg viewBox="0 0 60 40" width="24" height="16" aria-hidden="true"><path fill="#012169" d="M0 0h60v40H0z"/><path stroke="#fff" stroke-width="8" d="m0 0 60 40M60 0 0 40"/><path stroke="#c8102e" stroke-width="3" d="m0 0 60 40M60 0 0 40"/><path stroke="#fff" stroke-width="13" d="M30 0v40M0 20h60"/><path stroke="#c8102e" stroke-width="8" d="M30 0v40M0 20h60"/></svg>',
 "fr": '<svg viewBox="0 0 60 40" width="24" height="16" aria-hidden="true"><path fill="#fff" d="M0 0h60v40H0z"/><path fill="#0055a4" d="M0 0h20v40H0z"/><path fill="#ef4135" d="M40 0h20v40H40z"/></svg>'}
BUTTERFLY = '''<svg class="butterfly" viewBox="-60 -56 120 104" width="44" height="38" aria-hidden="true"><g class="wing l"><g><path d="M0-4C6-26 26-50 50-50 64-49 62-30 54-18 46-6 22 2 0 2Z"/><path d="M0 0C18 0 40 6 42 20 43 34 30 44 20 40 9 36 3 18 0 6Z"/></g></g><g class="wing r"><g><path d="M0-4C6-26 26-50 50-50 64-49 62-30 54-18 46-6 22 2 0 2Z"/><path d="M0 0C18 0 40 6 42 20 43 34 30 44 20 40 9 36 3 18 0 6Z"/></g></g><path class="body" d="M0-16v34M-1-16q-4-13-12-17M1-16q4-13 12-17"/></svg>'''

# Before the first paint: is there a script, and does the reader want motion?
HEAD_JS = "(function(c,m){c.add('js');try{m=localStorage.motion}catch(e){}if(m!='off'&&!matchMedia('(prefers-reduced-motion:reduce)').matches)c.add('motion')})(document.documentElement.classList)"

def flags(lang, name, both=True):
    o = []
    for l in ("en", "fr"):
        label = "English" if l == "en" else "Français"
        cur = ' aria-current="true"' if l == lang else ""
        o.append(f'<a href="{url(l, name)}" hreflang="{l}" lang="{l}"{cur} title="{label}">{FLAGS[l]}<span class="vh">{label}</span></a>')
    return f'<div class="flags">{"".join(o)}</div>'

def page(lang, name, title, desc, body, crumbs, og, extra="", index=True):
    t = T[lang]; here = url(lang, name); home = url(lang)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": absolute(u)} for i, (n, u) in enumerate(crumbs)]}]
    if not name and index:
        ld.append({"@context": "https://schema.org", "@type": "WebSite", "name": "ReVim", "url": absolute(url("en"))})
    seo = f'''<link rel="canonical" href="{absolute(here)}">
<link rel="alternate" hreflang="en" href="{absolute(url("en", name))}">
<link rel="alternate" hreflang="fr" href="{absolute(url("fr", name))}">
<link rel="alternate" hreflang="x-default" href="{absolute(url("en", name))}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ReVim">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{absolute(here)}">
<meta property="og:image" content="{BASE}/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(title)}">
<meta property="og:locale" content="{t["locale"]}">
<meta property="og:locale:alternate" content="{T[t["other"]]["locale"]}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld if len(ld) > 1 else ld[0], ensure_ascii=False)}</script>''' if index else '<meta name="robots" content="noindex">'
    nav = "".join(f'<a href="{home}{a}">{n}</a>' for n, a in t["nav"])
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{seo}
<meta name="theme-color" content="#f4f6f3" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1613" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{PATH}/favicon.ico" sizes="32x32">
<link rel="icon" href="{PATH}/img/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{PATH}/img/apple-touch-icon.png">
<link rel="preload" href="{PATH}/fonts/marcellus.woff2" as="font" type="font/woff2" crossorigin>
{extra}<link rel="stylesheet" href="{rev("css/site.css")}">
<script>{HEAD_JS}</script>
<script type="module" src="{rev("js/site.js")}" data-motion="{rev("js/motion.js")}" data-anime="{rev("js/anime.esm.min.js")}"></script>
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="top"><div class="wrap">
<a class="brand" href="{home}"><img src="{PATH}/img/icon.svg" width="32" height="32" alt=""> ReVim</a>
<nav aria-label="{t["home"] if lang == "fr" else "Main"}">{nav}</nav>
<button type="button" class="mot" aria-pressed="true" title="{t["motion"]}" hidden>{BUTTERFLY.replace("butterfly", "bfly").replace('width="44" height="38"', 'width="24" height="21"')}<span class="vh">{t["motion"]}</span></button>
{flags(lang, name if index else "")}
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap">
<p>{t["foot"]} <a href="{GH}" rel="noopener">{config.OWNER}</a>.</p>
<p>{t["foot_vim"]}</p>
</div></footer>
</body>
</html>
'''

def cmdline(cmd, t):
    return f'<div class="cmd"><pre tabindex="0"><code>{esc(cmd, False)}</code></pre><button type="button" class="copy" data-done="{t["copied"]}" hidden>{t["copy"]}</button></div>'

def installer(t, name="", key="os"):
    sh = f"curl -fsSL {BASE}/install.sh | bash" + (f" -s -- {name}" if name else "")
    ps = f"& ([scriptblock]::Create((irm {BASE}/install.ps1))) {name}" if name else f"irm {BASE}/install.ps1 | iex"
    return f'''<div class="installer">
<input type="radio" name="{key}" id="{key}-unix" checked><label for="{key}-unix">{t["tab_unix"]}</label>
<input type="radio" name="{key}" id="{key}-win"><label for="{key}-win">{t["tab_win"]}</label>
<div class="panel unix">{cmdline(sh, t)}<p>{t["run_unix"]} <a href="{PATH}/install.sh">{t["script"]}</a></p></div>
<div class="panel win">{cmdline(ps, t)}<p>{t["run_win"]} <a href="{PATH}/install.ps1">{t["script"]}</a></p></div>
</div>'''

def picture(name, file, alt, eager=False, cls=""):
    w, h = MEDIA[f"{name}/{file}"]
    src = f"{PATH}/media/{name}/{Path(file).stem}.webp"
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    im = f'<img src="{src}" width="{w}" height="{h}" alt="{esc(alt)}" {load}{cls}>'
    if file.endswith(".gif"):
        return f'<picture><source srcset="{src[:-5]}-still.webp" media="(prefers-reduced-motion: reduce)">{im}</picture>'
    return im

def hero_file(name):
    return re.search(r"!\[[^\]]*\]\(assets/([^)]+)\)", (ROOT / f"content/readme/{name}/README.md").read_text())[1]

# ---- who uses whom, drawn: the list next to it says it in words ----------------
RING = {"eye-con": (50, 3), "tree-mendous": (76, 13), "git-a-clue": (85, 25), "spacefind": (88, 37), "mark-my-words": (86, 49), "size-matters": (87, 61), "pair-pressure": (85, 73), "bar-tender": (78, 86),
        "gutter-gossip": (53, 97), "indentist": (28, 86.5), "dent-o-matic": (17, 76), "tick-talk": (12, 65.5), "branch-manager": (15, 55), "status-quo": (12, 44.5), "pilot-light": (13, 33.5), "lspkit": (14, 22.5), "keeping-tabs": (25, 12)}
USES = [("tree-mendous", "eye-con"), ("keeping-tabs", "eye-con"), ("status-quo", "eye-con"), ("status-quo", "branch-manager"), ("status-quo", "tick-talk"),
        ("status-quo", "dent-o-matic"), ("status-quo", "pilot-light"), ("indentist", "dent-o-matic"), ("keeping-tabs", "lspkit"), ("tree-mendous", "git-a-clue")]
def network():
    at = dict(RING)
    at.update({"tuner": (50, 37), "coolor": (50, 63)})
    line = lambda a, b, c: f'<line class="{c}" data-a="{a}" data-b="{b}" x1="{at[a][0]:.1f}%" y1="{at[a][1]:.1f}%" x2="{at[b][0]:.1f}%" y2="{at[b][1]:.1f}%"/>'
    lines = "".join(line(h, n, "hub") for h in ("tuner", "coolor") for n in RING) + "".join(line(a, b, "use") for a, b in USES)
    nodes = "".join(f'<span class="node{" big" if n in ("tuner", "coolor") else ""}" data-n="{n}" style="left:{x:.1f}%;top:{y:.1f}%">{n}</span>' for n, (x, y) in at.items())
    return f'<div class="net" aria-hidden="true"><svg width="100%" height="100%">{lines}</svg>{nodes}</div>'

# ---- home ----------------------------------------------------------------------
def home(lang):
    t = T[lang]
    rules = "".join(f'<li><i class="col" aria-hidden="true"></i><h3>{a}</h3><p>{b}</p></li>' for a, b in t["rules"])
    cards, chips = "", f'<button type="button" aria-pressed="true" data-g="">{t["every"]} <small>{len(ORDER)}</small></button>'
    for gid, names, plugins in GROUPS:
        chips += f'<button type="button" aria-pressed="false" data-g="{gid}">{names[lang][0]} <small>{len(plugins)}</small></button>'
        for n in plugins:
            p = PLUGINS[n][lang]
            cards += (f'<li class="card" data-g="{gid}"><div class="in">{scene(n)}<div class="ct"><p class="tag">{names[lang][0]}</p>'
                      f'<h3 style="view-transition-name:{n}"><a href="{url(lang, n)}">{n}</a></h3><p>{p["card"]}</p><code>{PLUGINS[n]["cmd"]}</code></div></div></li>\n')
    a, b, c = t["allcard"]
    cards += f'<li class="card all"><div class="in">{all_scene(ORDER)}<div class="ct"><p class="tag">ReVim</p><h3><a href="#install">{a}</a></h3><p>{b}</p><span class="go">{c}</span></div></div></li>'
    links = "".join(f'<li><a href="{url(lang, n)}">{n}</a> {d}</li>' for n, d in t["links"])
    steps = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in t["steps"])
    body = f'''<section class="hero" id="install"><div class="wrap">
<img class="logo" id="logo" src="{rev("img/logo.svg")}" width="1730" height="658" alt="ReVim" fetchpriority="high">
<h1>{t["h1"]}</h1>
<p class="lede">{t["lede"]}</p>
<div class="perch">{BUTTERFLY}{installer(t)}</div>
<p class="note">{t["note"]}</p>
</div></section>
<section class="why wrap" id="why"><div><h2>{t["why"]}</h2>{"".join(f"<p>{p}</p>" for p in t["why_p"])}</div><ul class="rules">{rules}</ul></section>
<section class="list" id="plugins"><div class="wrap"><h2>{t["plugins"]}</h2><p class="sub">{t["plugins_p"]}</p>
<div class="filter"><div class="chips" role="group" aria-label="{t["plugins"]}">{chips}</div><label><span aria-hidden="true">/</span><span class="vh">{t["search"]}</span><input type="search" placeholder="{t["search"]}" autocomplete="off" spellcheck="false"></label></div>
<p class="none" role="status" hidden>{t["none"]}</p>
<ul class="cards">{cards}</ul></div></section>
<section class="wrap together"><div><h2>{t["together"]}</h2><p>{t["together_p"]}</p><ul>{links}</ul></div>{network()}</section>
<section class="steps"><div class="wrap"><h2>{t["install_h"]}</h2><p class="sub">{t["install_p"]}</p><ol>{steps}</ol>
<p>{t["one"]}</p>{cmdline(f"curl -fsSL {BASE}/install.sh | bash -s -- vim-spacefind", t)}<p>{t["byhand"]}</p></div></section>'''
    pre = f'<link rel="preload" href="{rev("img/logo.svg")}" as="image" type="image/svg+xml" fetchpriority="high">\n'
    return page(lang, "", t["home_title"], t["home_desc"], body, [("ReVim", url(lang))], "home", pre)

# ---- a plugin --------------------------------------------------------------------
METHODS = {"Pathogen": 2, "Vim 8 native packages": 1, "Paquets natifs de Vim 8": 1, "vim-plug": 0}

def plugin(lang, name):
    t = T[lang]; p = PLUGINS[name][lang]
    src = (ROOT / f"content/readme/{name}/README{'.fr' if lang == 'fr' else ''}.md").read_text()
    intro, secs = md.sections(src)
    used = set()
    def link(u):
        m = re.match(rf"{GH}/(vim-[\w-]+)$", u)
        if m and m[1] in PLUGINS:
            if m[1] != name: used.add(m[1])
            return url(lang, m[1])
        if u.startswith("#"): return "#" + md.slug(u[1:].replace("-", " "))
        if u in ("README.md", "README.fr.md", "LICENSE"): return f"{GH}/{name}/blob/main/{u}"
        return u
    main = hero_file(name)
    def img(file, cap, alt):
        full = p["alt"] if file == main else f"{name} - {alt}" if not alt.startswith(name) else alt
        fig = picture(name, file, full)
        return f"<figure>{fig}{f'<figcaption>{md.inline(cap, link)}</figcaption>' if cap else ''}</figure>"
    render = lambda s, shift=0: md.render(s, img, link, shift)
    # the introduction, without the title, the language line and the main picture
    lines = [l for l in intro.split("\n") if not re.match(r"^# |^(English|\[English\])|^!\[[^\]]*\]\(assets/" + re.escape(main), l)]
    what = render("\n".join(lines))
    # installation: one block to open for each method of the README
    inst = next(b for h, b in secs if h == "Installation")
    pre, *subs = re.split(r"^### ", inst, flags=re.M)
    methods, note = [], []
    for s in subs:
        h, b = s.split("\n", 1); label = md.text(h)
        if label in ("Manually", "À la main"):
            first, *rest = re.split(r"\n\n", b.strip(), maxsplit=1); b = first; note += rest
        methods.append((METHODS.get(label, 9), label, render(b)))
    methods.sort(key=lambda m: m[0])
    opts = "".join(f'<details name="method"{" open" if i == 0 else ""}><summary>{l}</summary>{b}</details>' for i, (_, l, b) in enumerate(methods))
    req = re.search(r"(Vim (?:needs|a besoin).*?)$", pre.strip(), re.S)
    extra = render("\n\n".join(([req[1]] if req else []) + note))
    rest = [(h, render(b, 0)) for h, b in secs if h not in t["drop"]]
    toc = [("problem", t["problem"]), ("what", t["what"]), ("install", t["install"])] + [(md.slug(h), md.text(h)) for h, _ in rest] + [("versions", t["needs"]), ("source", t["docs"])]
    k = ORDER.index(name); before, after = ORDER[k-1], ORDER[(k+1) % len(ORDER)]
    helpf = next((ROOT / "content/readme" / name).glob("*.help")).read_text().strip()
    readme = "README.fr.md" if lang == "fr" else "README.md"
    related = "".join(f'<li><a href="{url(lang, n)}">{n}</a> <span>{PLUGINS[n][lang]["card"]}</span></li>' for n in ORDER if n in used)
    rel = f'<h3>{t["related"]}</h3><p>{t["related_p"]}</p><ul class="related">{related}</ul>' if related else ""
    big = main.endswith(".gif") and (ROOT / f"static/media/{name}/{Path(main).stem}.webp").stat().st_size > 200_000
    demo = picture(name, main, p["alt"], True)
    if big:      # the first picture at once, the motion when it is loaded
        gif = f"{PATH}/media/{name}/{Path(main).stem}.webp"
        demo = re.search(r"<img.*>(?=</picture>)", demo)[0].replace(f'src="{gif}"', f'src="{gif[:-5]}-still.webp" data-play="{gif}"')
    w, h = MEDIA[f"{name}/{main}"]
    body = f'''<div class="wrap phead">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{url(lang)}">ReVim</a> <span aria-hidden="true">/</span> <a href="{url(lang)}#plugins">Plugins</a> <span aria-hidden="true">/</span> <span aria-current="page">{name}</span></nav>
<h1 style="view-transition-name:{name}">{name}</h1>
<p class="lede">{p["lede"]}</p>
<p class="act"><a class="btn" href="#install">{t["see_install"]}</a> <a class="btn alt" href="{GH}/{name}" rel="noopener">{t["repo"]}</a></p>
<div class="demo">{demo}</div>
</div>
<div class="wrap doc">
<nav class="toc" aria-label="{t["on_page"]}"><p>{t["on_page"]}</p><ul>{"".join(f'<li><a href="#{i}">{esc(l)}</a></li>' for i, l in toc)}</ul></nav>
<article>
<section><h2 id="problem">{t["problem"]}</h2>{"".join(f"<p>{md.inline(x)}</p>" for x in p["problem"])}</section>
<section><h2 id="what">{t["what"]}</h2>{what}</section>
<section><h2 id="install">{t["install"]}</h2><p>{t["oneline"]}</p>{installer(t, name)}<p>{t["managers"]}</p>{opts}{extra}</section>
{"".join(f'<section><h2 id="{md.slug(h)}">{md.inline(h)}</h2>{b}</section>' for h, b in rest)}
<section><h2 id="versions">{t["needs"]}</h2><p>{p["needs"]} {t["needs_t"]}</p></section>
<section><h2 id="source">{t["docs"]}</h2><ul>
<li><a href="{GH}/{name}" rel="noopener">{name} - {t["repo"]}</a></li>
<li><a href="{GH}/{name}/blob/main/{readme}" rel="noopener">{t["readme"]}</a></li>
<li><a href="{GH}/{name}/blob/main/doc/{helpf}{".frx" if lang == "fr" else ".txt"}" rel="noopener">{t["helpfile"]}</a>. {t["in_vim"]} <code>:help {helpf}{"@fr" if lang == "fr" else ""}</code></li>
<li><a href="{GH}/{name}/issues" rel="noopener">{t["issues"]}</a></li>
<li><a href="{GH}/{name}/blob/main/LICENSE" rel="noopener">{t["license"]}</a></li></ul>{rel}</section>
<nav class="pager" aria-label="{t["all"]}"><a href="{url(lang, before)}"><small>{t["prev"]}</small>{before}</a><a href="{url(lang, after)}"><small>{t["next"]}</small>{after}</a></nav>
</article></div>'''
    return page(lang, name, p["title"], p["desc"], body, [("ReVim", url(lang)), (name, url(lang, name))], name)

def not_found():
    t = T["en"]; f = T["fr"]
    body = f'''<div class="wrap nf"><h1>{t["nf_h"]}</h1><p class="lede">{t["nf_p"]}</p><p><a class="btn" href="{url("en")}">{t["nf_a"]}</a></p>
<p lang="fr">Cette page n'existe pas, ou elle a été déplacée. <a href="{url("fr")}">Aller à l'accueil</a></p></div>'''
    return page("en", "", t["nf_t"], t["nf_p"], body, [], "home", index=False)

def write(rel, s):
    f = OUT / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding="utf-8", newline="\n")

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT, ignore=shutil.ignore_patterns(".DS_Store"))
    shutil.move(OUT / "img/favicon.ico", OUT / "favicon.ico")
    pages = []
    for lang in ("en", "fr"):
        write(url(lang)[len(PATH)+1:] + "index.html", home(lang))
        for n in ORDER: write(url(lang, n)[len(PATH)+1:] + "index.html", plugin(lang, n))
    write("404.html", not_found())
    sm = ""
    for n in [""] + ORDER:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{absolute(url(l, n))}"/>' for h, l in (("en", "en"), ("fr", "fr"), ("x-default", "en")))
        sm += "".join(f"<url><loc>{absolute(url(l, n))}</loc>{alts}</url>\n" for l in ("en", "fr"))
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{sm}</urlset>\n')
    # The same list, plain, under other names: Search Console can hold on to a failed address.
    # The languages are in the head of each page.
    locs = [absolute(url(l, n)) for n in [""] + ORDER for l in ("en", "fr")]
    write("sitemap-revim.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in locs) + "</urlset>\n")
    write("pages.txt", "\n".join(locs) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    write(".nojekyll", "")
    if config.DOMAIN: write("CNAME", config.DOMAIN + "\n")
    for f in ("install.sh", "install.ps1"):
        s = (ROOT / "installer" / f).read_text(encoding="utf-8")
        write(f, s.replace("@BASE@", BASE).replace("@OWNER@", config.OWNER).replace("@PLUGINS@", " ".join(ORDER)))
    print(f"{len(ORDER) * 2 + 2} pages, {sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) // 1024} KB, for {BASE}/")

def serve():
    import http.server, functools
    class H(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, p):
            return super().translate_path(p[len(PATH):] or "/" if p.startswith(PATH) else "/__none__")
        def send_error(self, code, *a, **k):
            if code != 404: return super().send_error(code, *a, **k)
            b = (OUT / "404.html").read_bytes()
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        def log_message(self, *a): pass
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8000
    print(f"http://localhost:{port}{PATH}/", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=str(OUT))).serve_forever()

if __name__ == "__main__":
    build()
    if "--serve" in sys.argv: serve()
