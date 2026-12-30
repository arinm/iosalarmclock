#!/usr/bin/env python3
"""App pictures for the site, one folder per language: docs/assets/<lang>/shot-{home,skip}-{600,900}.webp."""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent.parent
CAPS = {"en": "v3", "de": "de", "es": "es-MX", "es-es": "es", "fr": "fr", "it": "it-v2", "ja": "ja", "ko": "ko",
        "pt-br": "pt-BR", "pt-pt": "pt-PT-v4", "zh-hant": "zh-Hant"}
for lang, cap in CAPS.items():
    out = ROOT / "docs/assets" / lang; out.mkdir(parents=True, exist_ok=True)
    for name, src in (("home", "01-Home"), ("skip", "07-SkipConfirmation")):
        im = Image.open(ROOT / f"artifacts/app-store-screenshots/iphone-17-pro-max-{cap}/png/{src}.png").convert("RGB")
        for w in (600, 900):
            im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save(out / f"shot-{name}-{w}.webp", quality=82, method=6)
    print(lang, sum(f.stat().st_size for f in out.glob("shot-*")) // 1024, "KB")
