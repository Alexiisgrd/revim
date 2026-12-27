"""A small Markdown to HTML converter, for what the READMEs of the plugins use:
paragraphs, headings, lists, tables, code blocks, pictures, links, emphasis."""
import html, re

def slug(t):
    t = re.sub(r"[`*]|\[|\]\([^)]*\)", "", t).strip().lower()
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", t))

def text(t):
    """Plain text of a piece of Markdown."""
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    return re.sub(r"\s+", " ", re.sub(r"\*\*|`|(?<!\w)\*(?=\w)|(?<=\w)\*(?!\w)", "", t)).strip()

def inline(t, link=lambda u: u):
    keep = []
    def hold(s):
        keep.append(s); return f"\0{len(keep)-1}\0"
    t = re.sub(r"`([^`]+)`", lambda m: hold("<code>" + html.escape(re.sub(r"\s+", " ", m[1]), False) + "</code>"), t)
    t = html.escape(t, False)
    def a(m):
        u = link(m[2])
        ext = ' rel="noopener"' if u.startswith("http") else ""
        return hold(f'<a href="{html.escape(u)}"{ext}>') + m[1] + hold("</a>")
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", a, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t, flags=re.S)
    t = re.sub(r"(?<![\w*])\*([^\s*][^*]*?)\*(?![\w*])", r"<em>\1</em>", t)
    while "\0" in t:
        t = re.sub("\0(\\d+)\0", lambda m: keep[int(m[1])], t)
    return t

def code(src, lang=""):
    out = []
    for l in src.split("\n"):
        e = html.escape(l, False)
        if lang == "vim":
            e = re.sub(r'^(\s*&quot;.*|\s*".*)$|(\s{2,}"\s[^"]*)$', lambda m: f"<i>{m[0]}</i>", e)
        elif lang == "sh":
            e = re.sub(r"(^|\s{2,})(# .*)$", r"\1<i>\2</i>", e)
        out.append(e)
    return f'<pre tabindex="0"><code>' + "\n".join(out) + "</code></pre>"

IMG = re.compile(r"^!\[([^\]]*)\]\(assets/([^)]+)\)$")

def cells(row):
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", row.strip().strip("|") if not row.strip().endswith("\\|") else row.strip()[1:])]

def render(src, img, link=lambda u: u, shift=0):
    """img(file, caption, alt) returns the HTML of a picture."""
    L = src.strip("\n").split("\n"); i = 0; out = []; last = ""
    while i < len(L):
        l = L[i]
        if not l.strip():
            i += 1; continue
        m = re.match(r"^(\s*)```(\w*)", l)
        if m:
            j = i + 1
            while not L[j].strip().startswith("```"): j += 1
            out.append(code("\n".join(x[len(m[1]):] for x in L[i+1:j]), m[2])); i = j + 1; continue
        m = re.match(r"^(#+)\s+(.*)", l)
        if m:
            n = min(6, len(m[1]) + shift); last = ""
            out.append(f'<h{n} id="{slug(m[2])}">{inline(m[2], link)}</h{n}>'); i += 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                rows.append(cells(L[i])); i += 1
            head, body = rows[0], rows[2:]
            if body and all(IMG.match(c) for r in body for c in r):
                figs = "".join(img(IMG.match(c)[2], head[k], text(head[k])) for r in body for k, c in enumerate(r))
                out.append(f'<div class="shots">{figs}</div>')
            else:
                th = "".join(f"<th scope=\"col\">{inline(c, link)}</th>" for c in head)
                w = len(head)
                tb = "".join("<tr>" + "".join(f"<td>{inline(c, link)}</td>" for c in (r + [""] * w)[:w]) + "</tr>" for r in body)
                out.append(f'<div class="scroll" tabindex="0"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
            continue
        m = IMG.match(l.strip())
        if m:
            out.append(img(m[2], "", last.rstrip(" :.") or m[1])); i += 1; continue
        m = re.match(r"^(-|\d+\.) +", l)
        if m:
            tag = "ul" if m[1] == "-" else "ol"; items = []
            while i < len(L):
                k = re.match(r"^(-|\d+\.) +(.*)", L[i])
                if k: items.append(k[2])
                elif L[i].startswith("  ") and L[i].strip(): items[-1] += "\n" + L[i].strip()
                else: break
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x, link)}</li>" for x in items) + f"</{tag}>"); continue
        j = i
        while j < len(L) and L[j].strip() and not re.match(r"^(\||#|- |\d+\. |```|!\[)", L[j]): j += 1
        if j == i: j = i + 1
        p = "\n".join(L[i:j]); last = text(re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý:`])", p)[-1])
        out.append(f"<p>{inline(p, link)}</p>"); i = j
    return "\n".join(out)

def sections(src):
    """(introduction, [(title, body)]) of a README, split on its ## titles."""
    parts, cur, fence = [["", []]], None, False
    for l in src.split("\n"):
        if l.startswith("```"): fence = not fence
        if l.startswith("## ") and not fence: parts.append([l[3:].strip(), []])
        else: parts[-1][1].append(l)
    parts = [(t, "\n".join(b).strip("\n")) for t, b in parts]
    return parts[0][1], parts[1:]
