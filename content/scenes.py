"""The small Vim screens of the home page: 9 rows of 40 columns, plain ASCII.

They copy the captures of the READMEs. The HTML holds the last picture of each
one, so that it is right without any script; static/js/motion.js plays the way
there.

Marks: {{STYLE ACTION|text}}. A style is one letter (see STYLE below) or
#rrggbb for a background. Actions, played in the order of their number:
    type1       typed letter by letter at step 1 (flow1: pushes what follows)
    in2         appears at step 2
    out2        there at first, leaves at step 2
    was3=old    reads "old" until step 3
    x4=-2,y4=-3 comes from 2 columns to the left, 3 rows above, at step 4
    thin1       a block that becomes a bar at step 1
Same step: together, one after the other in the order of the text.
"""
import html, re

STYLE = {"k": "comment", "b": "blue", "c": "cyan", "o": "orange", "g": "green", "r": "red", "y": "yellow",
         "p": "purple", "w": "strong", "M": "mode", "G": "tag", "C": "cursor", "B": "beam", "L": "line", "e": "error"}
MARK = re.compile(r"\{\{([^|{}]*)\|(.*?)\}\}(?!\})")
plain = lambda s: MARK.sub(lambda m: "" if "out" in m[1] and "abs" in m[1] else m[2], s)

def pad(s, n): return s + " " * (n - len(plain(s)))

def box(title, tag, rows, foot, prompt):
    """The frame that vim-spacefind, vim-tuner and vim-eye-con draw."""
    top = f"+- {{{{w|{title}}}}} "
    end = f" {{{{G| {tag} }}}} -+" if tag else "-+"
    n = 40 - len(plain(top)) - len(plain(end))
    line = lambda s: "|" + pad(s, 38) + "|"
    return [top + "-" * n + end, line(prompt), "+" + "-" * 38 + "+"] + [line(r) for r in rows] + ["+- " + foot + " " + "-" * (34 - len(plain(foot))) + "-+"]

def status(left, right, mode=" NORMAL "):
    return "{{M|" + mode + "}}{{L|" + pad(" " + left, 40 - len(mode) - len(plain(right)) - 1) + right + " }}"

LUA = ["{{k|-- Settings of the coffee machine}}", "local M = {{c|{}}}", "", 'M.size = {{g|"large"}}', "M.sugar = {{o|false}}"]
def numbered(lines, first=1): return [f"{{{{k|{i:3} }}}}{l}" for i, l in enumerate(lines, first)]
sw = lambda *c: "".join(f"{{{{#{x}|  }}}}" for x in c)

def split(width, *rows):
    """Two windows side by side."""
    return [pad(l, width) + "{{k||}}" + r for l, r in rows]

S = {
"vim-spacefind": dict(bar="3", rows=box("SpaceFind", "FILES", [
    " src/models/{{G|user}}.js", " tests/{{G|user}}.test.js", " src/routes/{{G|user}}s.js", "{{k out2| src/app.js}}", "{{k out2| README.md}}"],
    "{{ was2=9/9|1/3}} files", " > {{w type1|user}}{{C x1=-4| }}")),
"vim-tuner": dict(bar="0,1,2,3,4", first=3, rows=box("Tuner: vim-spacefind", "OPTIONS", [
    "   spacefind_smartcase ..... on", "   spacefind_max_files ..... 100000", "   spacefind_max_results ... 500", "   spacefind_no_mappings ... {{k|off}}", " {{r in2|*}} spacefind_height ........ {{r was2=20|14}}"],
    "{{r in3|Saved: let g:spacefind_height = 14}}", "{{k| / to filter}}")),
"vim-coolor": dict(bar="0,1,3,4,2", first=3, themes="storm,mocha,dracula,nord,gruvbox", rows=box("Coolor", "THEMES", [
    f" {n:17}{d:6}" + sw(*c) for n, d, c in (
     ("tokyonight-storm", "dark", ("24283b", "c0caf5", "bb9af7", "7aa2f7", "9ece6a", "ff9e64")),
     ("catppuccin-mocha", "dark", ("1e1e2e", "cdd6f4", "cba6f7", "89b4fa", "a6e3a1", "fab387")),
     ("gruvbox-light", "light", ("fbf1c7", "3c3836", "9d0006", "076678", "79740e", "af3a03")),
     ("dracula", "dark", ("282a36", "f8f8f2", "ff79c6", "8be9fd", "50fa7b", "ffb86c")),
     ("nord", "dark", ("2e3440", "d8dee9", "b48ead", "81a1c1", "a3be8c", "d08770")))],
    "<CR> use  e edit a copy", "{{k| / to filter}}")),
"vim-tree-mendous": dict(rows=split(20,
    ("{{o|~/coffee/}}", "{{k|  1 -- Brew a cup}}"),
    ("{{b|+}} assets/", "{{k|  2 }}local M = {{c|{}}}"),
    ("{{b was1=+|-}} src/", "{{k|  3}}"),
    ("{{k in2||}} {{b in2|-}}{{ in2| lib/}}", "{{k|  4 }}{{b|function}} M.brew"),
    ("{{k in2||}} {{k in2||}} {{g in2|[lua]}}{{ in2| grind.lua}}", "{{k|  5 }}  {{b|return}} cup"),
    ("{{k in2||}} {{g in2|[lua]}}{{o in2| brew.lua}}", "{{k|  6 }}{{b|end}}"),
    ("{{o y2=-3|[json]}}{{ y2=-3| config.json}}", "{{k|  7}}"),
    ("{{o y2=-3|[make]}}{{ y2=-3| Makefile}}", "{{k|  8 }}{{b|return}} M"),
    ("{{g y2=-3|[md]}}{{ y2=-3| README.md}}", "{{k|~}}"))),
"vim-mark-my-words": dict(rows=[
    "{{b|# Coffee Log}}        {{k||}} {{o in1|=== Coffee Log ===}}",
    "                    {{k||}}",
    "Track **every cup** {{k||}} {{ in2|Track }}{{w in2|every cup}}",
    "or run {{g|`coffee`}}.    {{k||}} {{ in3|or run }}{{g in3|coffee}}{{ in3|.}}",
    "                    {{k||}}",
    "- [x] offline       {{k||}} {{g in4|[x]}}{{ in4| offline}}",
    "- [ ] shared        {{k||}} {{ in5|[ ] shared}}",
    "                    {{k||}}",
    "{{k|[md] README.md}}      {{k||}} {{k|[Reader] README.md}}"]),
"vim-eye-con": dict(rows=box("EyeCon", "", [
    " {{c in2|[ci]}}   {{k in2|Config}}  {{ in2|.gitlab-ci.yml}}", " {{c in2|[dock]}} {{k in2|Config}}  {{ in2|compose.yaml}}", " {{c in2|[make]}} {{k in2|Config}}  {{ in2|makefile .mk}}",
    " {{c in2|[toml]}} {{k in2|Config}}  {{ in2|.toml}}", " {{o in2|[git]}}  {{k in2|Git}}     {{ in2|.gitattributes}}"], "type to filter", " > {{w type1|config}}{{C x1=-6| }}")),
"vim-indentist": dict(rows=numbered([
    "{{b|function}} M.brew(beans, water)", "{{k in1||}} {{b|if}} beans > {{o|0}} {{b|then}}", "{{k in1||}} {{k in2||}} {{b|for}} i = {{o|1}}, beans {{b|do}}", "{{k in1||}} {{k in2||}} {{k in3||}} {{c|local}} cup = grind(i)",
    "{{k in1||}} {{k in2||}} {{k in3||}} water = water - cup", "{{k in1||}} {{k in2||}} {{b|end}}", "{{k in1||}} {{b|end}}", "{{b|end}}"]) + [status("[lua] brew.lua", "4:7")]),
"vim-bar-tender": dict(rows=numbered(LUA[:3] + ["{{B thin1| }}" + LUA[3], LUA[4], "", "{{b|function}} M.brew(cups)", "  {{b|return}} cups"]) + [status("coffee.lua", "lua |  30% | 4:1")]),
"vim-status-quo": dict(rows=LUA + ["", "{{b|function}} M.brew(cups)", "{{b|end}}",
    "{{M x1=-8| NORMAL }}{{L x2=-10| [lua] coffee.lua   }}{{L y3=2| 30%}}{{L y3=2| | 4:3 }}"]),
"vim-branch-manager": dict(rows=["CUPS = {{o|4}}", "", "{{b|def}} {{c|brew}}():", "    {{b|return}} CUPS", "{{k|~}}",
    "{{M| NORMAL }}{{L| }}{{L was1=tea |main}}{{L in2||MERGE}}{{L| | [py] tea.py   1:1 }}", LUA[0], LUA[1], "{{k| }}{{k was3=dev |main}}{{k| | [lua] coffee.lua}}"]),
"vim-tick-talk": dict(rows=LUA + ["", "{{b|function}} M.brew(cups)", "{{b|end}}", status("coffee.lua", "Sat 26/12 {{L was1=14:28,14:29|14:30}}").replace("Sat 26/12 {{L was1=14:28,14:29|14:30}} }}", "Sat 26/12 }}{{L was1=14:28,14:29|14:30}}{{L| }}")]),
"vim-keeping-tabs": dict(rows=[
    "{{w x1=-6| 1 [sh] brew.sh}}{{r in4| E1}}{{y in4| W1}} {{k||}}{{k x2=6| 2 [lua] coffee.l}}", "  {{k|#!/bin/sh}}", "{{r in3|E>}}for f {{b|in}} {{e|$(ls *.txt)}}; {{b|do}}", "    cat $f", "  {{b|done}}", "{{y in3|W>}}{{y|unused}}=1", "{{k|~}}", "{{k|~}}", status("[sh] brew.sh", "20% | 1:1")]),
"vim-gutter-gossip": dict(rows=[
    "  {{k|  1 -- Settings of the machine}}", "  {{k|  2 }}local M = {{c|{}}}", "  {{k|  3 }}", "{{y in2|~}} {{k|  4 }}M.size = {{g was1=\"large\"|\"small\"}}", "  {{k|  5 }}M.sugar = {{o|false}}",
    "{{g in4|+}} {{k|  6 }}{{ type3|M.milk = }}{{g type3|\"oat\"}}", "{{g in4|+}} {{k|  7 }}{{ type3|M.spoon = }}{{o type3|true}}", "{{r in4|_}} {{k|  8 }}",
    "{{M| NORMAL }}{{L| [lua] coffee.lua }}{{L in5|| +2 ~1 -1}}{{L|    }}"]),
"vim-git-a-clue": dict(rows=split(20,
    ("{{o|~/coffee/}}", "{{k|  1 -- Settings}}"), ("{{b|+}} docs/ {{g in1|+}}", "{{k|  2 }}local M = {{c|{}}}"), ("{{b|+}} src/ {{y in2|M}}", "{{k|  3}}"),
    ("{{b|+}} test/ {{k in3|?}}", "{{k|  4 }}M.sugar = {{o|0}}"), ("{{g|[md]}} README.md {{g in4|+}} {{y in4|M}}", "{{k|  5}}"), ("{{k|(1 hidden)}}", "{{k|  6 }}{{b|return}} M"),
    ("{{k|~}}", "{{k|~}}"), ("{{k|~}}", "{{k|~}}")) + ["{{M| N }}{{L| [file] TreeMendous  1:2   }}{{k| [lua]}}"]),
"vim-lspkit": dict(rows=[
    "   {{k|  1 #!/bin/sh}}", "{{r in2|E>}} {{k|  2 }}for f {{b|in}} {{e type1|$(ls *.txt)}}; {{b|do}}", "{{c in3|I>}} {{k|  3 }}  cat {{y type1|$f}}", "   {{k|  4 }}{{b|done}}", "{{y in4|W>}} {{k|  5 }}{{y type1|unused}}=1", "   {{k|~}}", "   {{k|~}}",
    status("[sh] brew.sh", "E1 W1 I1"), "{{r type5|shellcheck: iterating over ls output}}"]),
"vim-dent-o-matic": dict(rows=[
    "{{p|class}} web {", "  {{c x1=4|package}}{{ x1=4| { }}{{g x1=4|\"nginx\"}}{{ x1=4|:}}", "    {{ x1=-3|ensure => installed,}}", "  {{ x1=6|}}}", "  {{p x1=-2|if}}{{y x1=-2| $ssl}}{{ x1=-2| {}}", "    {{p x1=5|include}}{{ x1=5| web::ssl}}", "  }",
    status("web.pp [+]", "{{L in2|sp:2 | puppet}}").replace("{{L in2|sp:2 | puppet}} }}", "}}{{L in2|sp:2 | puppet}}{{L| }}"), "{{ in3|DentOMatic: 5 lines changed}}"]),
"vim-pair-pressure": dict(rows=numbered([
    "{{c|<menu>}}", "  {{c flow1|<item id=}}{{r flow1|\"1\"}}{{c flow1|>}}{{ flow3|tea}}{{c in2|</item>}}", "{{c|</menu>}}"]) + ["{{k|~}}"] * 5 + ["{{L|" + pad("demo.xml [+]", 40) + "}}"]),
"vim-size-matters": dict(rows=[pad(l, 14) + "{{" + ("G" if i == 3 else "k") + " x1=8||}}{{ x1=8| " + r + "}}" for i, (l, r) in enumerate([
    ("{{o|~/coffee/}}", "local M = {}"), ("{{b|+}} assets/", ""), ("{{b|-}} src/", "function M.brew(cups)"), ("{{k||}} {{g|[lua]}} brew", "  local water = cups * 2"),
    ("{{k||}} {{g|[lua]}} cup", "  return cups, water"), ("{{o|[make]}}", "end"), ("{{g|[md]}}", ""), ("{{k|~}}", "return M")])] + ["{{k|[file] Tree}}  {{M x1=8| N }}{{L x1=8| [lua] brew.lua   4:1 }}"]),
"vim-pilot-light": dict(rows=[pad(l, 19) + "{{k in2||}}" + r for l, r in [
    ("{{b|def}} {{c|coffee}}():", "{{b in2|def}} {{c in2|coffee}}{{ in2|():}}"), ("  {{k|# the price}}", "{{k in2|  # the price}}"), ("  {{b|return}} {{r|1.5}}", "{{b in2|  return}} {{g in3|2.0}}"), ("", ""),
    ("{{b|def}} {{c|tea}}():", "{{b in2|def}} {{c in2|tea}}{{ in2|():}}"), ("  {{b|return}} {{o|1.2}}", "{{b in2|  return}} {{o in2|1.2}}"), ("{{k|~}}", "{{k in2|~}}")]]
    + ["{{L| now: menu.py       }}{{L in2|" + pad("proposed   y / n", 20) + "}}", "{{y type1|> a coffee is 2.0, not 1.5}}{{g in4|  -> yes}}"]),
}

def scene(name):
    d = S[name]; out = []
    for i, r in enumerate(d["rows"]):
        assert len(plain(r)) <= 40, (name, i, len(plain(r)), plain(r))
        res, at = "", 0
        for m in MARK.finditer(r):
            res += html.escape(r[at:m.start()], False); at = m.end()
            st, _, act = m[1].partition(" "); a = ""; style = ""
            if st.startswith("#"): style = f' style="background:{st}"'; st = ""
            if act:
                k = re.fullmatch(r"(\w*?)(\d)(?:=(.*))?", act)
                a = f' data-a="{k[1]}" data-t="{k[2]}"' + (f' data-v="{html.escape(k[3])}"' if k[3] else "")
            c = f' class="{st}"' if st else ""
            res += f"<b{c}{style}{a}>{html.escape(m[2], False)}</b>"
        out.append(res + html.escape(r[at:], False))
    assert len(out) == 9, (name, len(out))
    bar = ""
    if "bar" in d:
        rows = d["bar"].split(","); off = d.get("first", 0)
        last = int(rows[-1]) + off
        bar = f'<i class="bar" style="--r:{last}" data-path="{",".join(str(int(x) + off) for x in rows)}"></i>'
    th = f' data-themes="{d["themes"]}"' if "themes" in d else ""
    cls = " t-" + d["themes"].split(",")[-1] if "themes" in d else ""
    return f'<div class="scene{cls}"{th} aria-hidden="true">{bar}<pre>' + "\n".join(out) + "</pre></div>"

ALL = '''<div class="scene" aria-hidden="true"><pre>$ <b data-a="type" data-t="1">curl -fsSL .../install.sh | bash</b>

%s</pre></div>'''
def all_scene(names):
    rows, w = [[]], 0
    for i, n in enumerate(names):
        n = n[4:]
        if w + len(n) > 39: rows.append([]); w = 0
        rows[-1].append(f'<b class="{"gbcopy"[i % 6]}" data-a="in" data-t="2">{n}</b>'); w += len(n) + 1
    return ALL % "\n".join(" ".join(r) for r in rows)
if __name__ == "__main__":
    for n in S:
        print(n); [print("   ", f"{plain(r):40}<", "" if len(plain(r)) < 41 else "TOO LONG") for r in S[n]["rows"]]
