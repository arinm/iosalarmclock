#!/usr/bin/env python3
"""Share pictures (og.png, 1200x630) for the translated pages, in the style of docs/assets/og.png.
English keeps its own. Needs Pillow and playwright (Chrome):  python3 share.py"""
import base64, html, io, json, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "docs" / "assets"
TAGS = {"de": "de", "es": "es-419", "es-es": "es-ES", "fr": "fr", "it": "it", "ja": "ja", "ko": "ko",
        "pt-br": "pt-BR", "pt-pt": "pt-PT", "zh-hant": "zh-Hant"}
buf = io.BytesIO()
Image.open(ASSETS / "og.png").convert("RGB").crop((90, 165, 390, 465)).save(buf, "PNG")
ICON = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
PAGE = """<!doctype html><html lang="%s"><meta charset="utf-8"><style>
body{margin:0;width:1200px;height:630px;display:flex;align-items:center;gap:56px;padding:0 60px 0 90px;box-sizing:border-box;
 background:linear-gradient(115deg,#1a1822,#251d25 38%%,#322128);font-family:-apple-system,"Helvetica Neue",sans-serif;font-weight:700;color:#fff}
img{width:300px;height:300px;border-radius:68px;flex:none}
p{margin:0;font-size:31px;color:#b4b1ba}h1{margin:22px 0 26px;font-size:108px;line-height:1.1;letter-spacing:-.02em}
b{display:block;font-size:39px;line-height:1.3;color:#ffab85;text-wrap:balance}</style>
<img src="%s"><div><p>%s</p><h1>Punctual</h1><b>%s</b></div>"""
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1200, "height": 630})
    for lang, tag in TAGS.items():
        s = json.loads((HERE / "strings" / f"{lang}.json").read_text())
        page.set_content(PAGE % (tag, ICON, s["home.top.p1"], s["og.tagline"]))
        page.wait_for_timeout(150)
        shot = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
        shot.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(ASSETS / lang / "og.png", optimize=True)
        print(lang, (ASSETS / lang / "og.png").stat().st_size // 1024, "KB")
    browser.close()
