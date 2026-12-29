#!/usr/bin/env python3
"""Copies the READMEs and the pictures of the plugins into this repository.

    tools/sync.py [~/.vim/bundle]

READMEs go to content/readme/, pictures are converted to lossless WebP in
static/media/, with their sizes in content/media.json. Needs cwebp, gif2webp.
"""
import json, os, re, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "content"))
from plugins import PLUGINS

BUNDLE = Path(sys.argv[1] if len(sys.argv) > 1 else "~/.vim/bundle").expanduser()
README, MEDIA, OVER = ROOT / "content/readme", ROOT / "static/media", ROOT / "content/overrides"

# The pictures of the home page: a part of a screenshot, x y width, twice as
# wide as high.
THUMBS = {
    "vim-spacefind": ("files.png", 100, 100, 690), "vim-tuner": ("options.png", 105, 115, 730),
    "vim-coolor": ("picker.png", 535, 40, 550), "vim-tree-mendous": ("explorer.png", 0, 30, 640),
    "vim-mark-my-words": ("reader.png", 570, 30, 577), "vim-eye-con": ("filter.png", 125, 75, 720),
    "vim-indentist": ("guides.png", 0, 30, 640), "vim-bar-tender": ("bar.png", 0, 30, 560),
    "vim-status-quo": ("windows.png", 0, 130, 600), "vim-branch-manager": ("windows.png", 0, 100, 600),
    "vim-tick-talk": ("statusline.png", 84, 0, 756), "vim-keeping-tabs": ("demo.gif", 0, 30, 560),
    "vim-gutter-gossip": ("status.png", 0, 30, 600), "vim-git-a-clue": ("demo.gif", 0, 30, 600),
    "vim-lspkit": ("with-coolor.png", 0, 190, 660), "vim-dent-o-matic": ("after.png", 0, 30, 600),
    "vim-pair-pressure": ("vim80.png", 0, 30, 416), "vim-size-matters": ("resized.png", 0, 30, 660),
    "vim-pilot-light": ("diff.png", 0, 30, 760),
}

def thumb(name):
    f, x, y, w = THUMBS[name]
    out = MEDIA / name / "thumb.webp"
    if f.endswith(".gif"):
        src = MEDIA / name / (Path(f).stem + "-still.webp")
    else:
        src = OVER / name / f
        if not src.exists(): src = BUNDLE / name / "assets" / f
    sizes[f"{name}/thumb.webp"] = (w, w // 2)
    subprocess.run(["cwebp", "-quiet", "-lossless", "-z", "9", "-crop", str(x), str(y), str(w), str(w // 2), str(src), "-o", str(out)], check=True)

def size(p):
    d = p.read_bytes()[:32]
    if d[:3] == b"GIF":
        return struct.unpack("<HH", d[6:10])
    return struct.unpack(">II", d[16:24])

def convert(job):
    src, out = job
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return
    if src.suffix == ".gif":
        subprocess.run(["gif2webp", "-quiet", "-m", "6", "-min_size", str(src), "-o", str(out)], check=True)
        # first picture, shown to people who prefer no motion
        still = out.with_name(out.stem + "-still.webp")
        subprocess.run(["webpmux", "-get", "frame", "1", str(out), "-o", str(still)], check=True, stderr=subprocess.DEVNULL)
    else:
        subprocess.run(["cwebp", "-quiet", "-lossless", "-z", "9", str(src), "-o", str(out)], check=True)

jobs, sizes = [], {}
for name in PLUGINS:
    src = BUNDLE / name
    (README / name).mkdir(parents=True, exist_ok=True)
    for f in ("README.md", "README.fr.md"):
        shutil.copyfile(src / f, README / name / f)
        for a in re.findall(r"\]\(assets/([^)]+)\)", (src / f).read_text()):
            p = OVER / name / a            # a picture redone for the site
            if not p.exists(): p = src / "assets" / a
            if f"{name}/{a}" not in sizes:
                sizes[f"{name}/{a}"] = size(p)
                jobs.append((p, MEDIA / name / (p.stem + ".webp")))
with ThreadPoolExecutor(4) as ex:
    list(ex.map(convert, jobs))
    list(ex.map(thumb, PLUGINS))
(ROOT / "content/media.json").write_text(json.dumps(sizes, indent=1, sort_keys=True) + "\n")
print(len(jobs), "pictures,", sum(f.stat().st_size for f in MEDIA.rglob("*.webp")) // 1024, "KB")
for name in PLUGINS:   # name of the help file, for the links
    h = next((BUNDLE / name / "doc").glob("*.txt")).stem
    (README / name / f"{h}.help").write_text(h + "\n")
