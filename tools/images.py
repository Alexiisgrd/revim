#!/usr/bin/env python3
"""Draws favicon.ico, the touch icon and the sharing pictures (static/og/).
Needs Playwright with Chromium and Pillow. Only run it when they change."""
import io, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "content"))
from plugins import PLUGINS
S = ROOT / "static"
uri = lambda p: (S / p).as_uri()
CSS = f"""@font-face{{font-family:M;src:url({uri('fonts/marcellus.woff2')})}}*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;background:#f4f6f3;color:#17211c;font:30px/1.4 system-ui;overflow:hidden;position:relative;border-bottom:14px solid #1b6a40}}h1{{font:400 66px/1.1 M}}p{{color:#54625b}}"""
def main_picture(n):
    return f"media/{n}/thumb.webp"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
    tmp = S / "og/.tmp.html"; tmp.parent.mkdir(exist_ok=True)
    def shot(html, w=1200, h=630, clear=False):
        tmp.write_text(html); pg.set_viewport_size({"width": w, "height": h}); pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready")
        return Image.open(io.BytesIO(pg.screenshot(omit_background=clear)))
    def jpg(name, html): shot(f"<meta charset=utf-8><style>{CSS}</style>{html}").convert("RGB").save(S / f"og/{name}.jpg", quality=84, optimize=True, progressive=True)
    jpg("home", f'<div style="text-align:center;padding:46px 90px"><img src="{uri("img/logo-static.svg")}" width="1000"><p style="font-size:36px;margin-top:22px">17 Vim plugins that work from Vim 8.0</p></div>')
    for n, d in PLUGINS.items():
        jpg(n, f'<div style="padding:52px 64px"><img src="{uri("img/logo-static.svg")}" style="position:absolute;right:56px;top:44px" width="230"><h1>{n}</h1><p style="margin-top:14px;max-width:800px">{d["en"]["lede"]}</p></div>'
               f'<img src="{uri(main_picture(n))}" style="position:absolute;left:64px;top:250px;width:1072px;border-radius:12px 12px 0 0">')
    icon = shot(f'<style>body{{margin:0}}</style><img src="{uri("img/icon.svg")}" width=256 height=256 style="display:block">', 256, 256, True)
    icon.save(S / "img/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    flat = Image.new("RGB", (256, 256), "#17522f"); flat.paste(icon, (0, 0), icon.convert("RGBA")); flat.resize((180, 180), Image.LANCZOS).save(S / "img/apple-touch-icon.png", optimize=True)
    tmp.unlink(); b.close()
