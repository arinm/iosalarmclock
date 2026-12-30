"""python3 duo.py [--lang <store page code, en for en-US>] [--size duo|69] [--only 2,4] [--out dir]
App Store screenshots, opaque RGB: iPhone Duo slot (portrait 1398x2034) or the 6.9" slot (1320x2868).
Same look as the 6.9" store slices: terracotta/dark background, caption on top, the real capture in a phone frame.
Captures come from app-store-screenshots/iphone-17-pro-max-<see SRC>/png. The Duo images go into the upload folder
of that store page, by-country/<code ...>/iphone-duo-1398x2034/ (the ones before 29 Dec 2026 are in iphone-duo/).
en-GB, en-AU, en-CA use the en captures and captions, fr-CA the fr ones, as their 6.9" slices do. The de, fr, es, pt-BR
and ja captions are the reviewed ones of those slices (latin_text.py, ja_text.py); the line under frame 3, which
the slices don't have, uses the app's own words from the green "skipped" banner.
Never overwrites: -vN."""
import asyncio, sys, pathlib
from PIL import Image
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
import argparse
ap = argparse.ArgumentParser(); ap.add_argument("--lang", default="en"); ap.add_argument("--size", default="duo")
ap.add_argument("--only", default=""); ap.add_argument("--out", default="")
A = ap.parse_args()
SAME = {"en-GB": "en", "en-AU": "en", "en-CA": "en", "fr-CA": "fr"}.get(A.lang, A.lang)     # whose captures and captions
SRC = ROOT / "app-store-screenshots" / ("iphone-17-pro-max-" + {"en": "v3", "it": "it-v2", "pt-PT": "pt-PT-v4", "es-ES": "es"}.get(SAME, SAME)) / "png"
ONLY = {int(x) for x in A.only.split(",")} if A.only else None
# size: (W, H, phone width, phone top, caption top). Blob paths are drawn for 1398x2034 and scaled.
SIZES = {"duo": (1398, 2034, 880, 760, 150), "69": (1320, 2868, 1000, 860, 230)}
W, H, PW, PT, CT = SIZES[A.size]
def upload_folder():
    code = "en-US" if A.lang == "en" else A.lang
    return next((ROOT / "app-store-screenshots" / "by-country").glob(f"{code} *")) / "iphone-duo-1398x2034"
OUT = pathlib.Path(A.out) if A.out else upload_folder() if A.size == "duo" else ROOT / "app-store-screenshots" / "iphone-69" / A.lang

# (capture, headline, subline, blob variant). No price talk, no "free" (2.3.7).
FRAMES = {"en": [
    ("01-Home", "Skip today.<br>Never forget tomorrow.", "The alarm that tells you before it rings.", 0),
    ("02-Editor", "Always know<br>when it rings", "A live countdown on every alarm.", 1),
    ("07-SkipConfirmation", "One tap.<br>One day skipped.", "Your alarm stays active.", 2),   # the capture may say "tomorrow"
    ("05-Detail", "Go Pro when<br>you're ready", "Vacation pause, alarm groups,<br>custom heads-ups and themes.", 1),
], "ja": [
    ("01-Home", "今日だけスキップ。<br>明日は忘れない。", "鳴る前に知らせてくれる目覚まし。", 0),
    ("02-Editor", "いつ鳴るか、<br>ひと目でわかる", "すべてのアラームに残り時間を表示。", 1),
    ("07-SkipConfirmation", "ワンタップで、<br>今日か明日をスキップ。", "アラームは有効のまま。", 2),
    ("05-Detail", "必要になったら<br>Proへ", "休暇中の一時停止、アラームのグループ、<br>事前通知のカスタマイズ、テーマ、<br>好きなサウンドも。", 1),
], "it": [
    ("01-Home", "Salta oggi. Domani<br>suona come sempre.", "La sveglia che ti avvisa prima di suonare.", 0),
    ("02-Editor", "Sai sempre<br>quando suona", "Conto alla rovescia su ogni sveglia.", 1),
    ("07-SkipConfirmation", "Un tocco.<br>Salti un solo giorno.", "La sveglia resta attiva.", 2),
    ("05-Detail", "Passa a Pro<br>quando vuoi", "Pausa ferie, gruppi, preavvisi su misura,<br>temi e i tuoi suoni.", 1),
], "pt-PT": [
    ("01-Home", "Ignore hoje,<br>sem esquecer amanhã.", "O alarme que avisa antes de tocar.", 0),
    ("02-Editor", "Saiba sempre<br>quando toca", "Contagem decrescente em cada alarme.", 1),
    ("07-SkipConfirmation", "Um toque.<br>Um só dia ignorado.", "O alarme continua ativo.", 2),
    ("05-Detail", "Passe ao Pro<br>quando quiser", "Pausa de férias, grupos, temas,<br>pré-alertas à sua medida e os seus sons.", 1),
], "ko": [
    ("01-Home", "오늘은 건너뛰고<br>내일은 그대로", "울리기 전에 먼저 알려 주는 알람", 0),
    ("02-Editor", "언제 울릴지<br>한눈에", "모든 알람에 실시간 카운트다운.", 1),
    ("07-SkipConfirmation", "탭 한 번으로<br>하루만 건너뛰기", "알람은 그대로 켜져 있어요.", 2),
    ("05-Detail", "필요할 때<br>Pro로", "휴가 일시 정지, 알람 그룹, 맞춤 사전 알림,<br>테마, 나만의 사운드까지.", 1),
], "zh-Hant": [
    ("01-Home", "略過今天，<br>明天不怕忘", "響鈴前，鬧鐘會先提醒你。", 0),
    ("02-Editor", "隨時知道<br>何時響鈴", "每個鬧鐘都有即時倒數。", 1),
    ("07-SkipConfirmation", "點一下，<br>只略過一天", "鬧鐘仍然開啟。", 2),
    ("05-Detail", "需要時<br>再升級Pro", "假期暫停、鬧鐘群組、自訂預先提醒、主題，<br>還有你自己的聲音。", 1),
], "de": [
    ("01-Home", "Heute überspringen,<br>morgen nie vergessen", "Der Wecker, der dich warnt, bevor er klingelt.", 0),
    ("02-Editor", "Immer wissen,<br>wann er klingelt", "Ein Live-Countdown bei jedem Wecker.", 1),
    ("07-SkipConfirmation", "Ein Tipp überspringt<br>heute oder morgen.", "Der Wecker bleibt aktiv.", 2),
    ("05-Detail", "Mit Pro starten,<br>wenn du so weit bist", "Urlaubspause, Weckergruppen,<br>eigene Vorwarnungen, Designs<br>und eigene Töne.", 1),
], "fr": [
    ("01-Home", "Ignorez aujourd’hui,<br>sans oublier demain", "L’alarme qui vous prévient avant de sonner.", 0),
    ("02-Editor", "Sachez toujours<br>quand elle sonne", "Un compte à rebours en direct<br>sur chaque alarme.", 1),
    ("07-SkipConfirmation", "Un appui ignore<br>aujourd’hui ou demain.", "L’alarme reste activée.", 2),
    ("05-Detail", "Passez à Pro<br>quand vous voulez", "Pause vacances, groupes d’alarmes,<br>pré-alertes personnalisées, thèmes<br>et vos propres sons.", 1),
], "es-ES": [
    ("01-Home", "Omite hoy,<br>sin olvidar mañana", "La alarma que te avisa antes de sonar.", 0),
    ("02-Editor", "Siempre sabrás<br>cuándo suena", "Una cuenta atrás en vivo en cada alarma.", 1),
    ("07-SkipConfirmation", "Un toque omite<br>hoy o mañana.", "La alarma sigue activa.", 2),
    ("05-Detail", "Hazte Pro<br>cuando quieras", "Pausa por vacaciones, grupos de alarmas,<br>avisos previos personalizados,<br>temas y tus propios sonidos.", 1),
], "es-MX": [
    ("01-Home", "Omite hoy,<br>sin olvidar mañana", "La alarma que te avisa antes de sonar.", 0),
    ("02-Editor", "Siempre sabrás<br>cuándo suena", "Una cuenta regresiva en vivo en cada alarma.", 1),
    ("07-SkipConfirmation", "Un toque omite<br>hoy o mañana.", "La alarma sigue activa.", 2),
    ("05-Detail", "Hazte Pro<br>cuando quieras", "Pausa por vacaciones, grupos de alarmas,<br>avisos previos personalizados,<br>temas y tus propios sonidos.", 1),
], "pt-BR": [
    ("01-Home", "Pule hoje,<br>sem esquecer amanhã", "O alarme que avisa antes de tocar.", 0),
    ("02-Editor", "Saiba sempre<br>quando toca", "Contagem regressiva ao vivo em cada alarme.", 1),
    ("07-SkipConfirmation", "Um toque pula<br>hoje ou amanhã.", "O alarme continua ativo.", 2),
    ("05-Detail", "Passe para o Pro<br>quando quiser", "Pausa nas férias, grupos de alarmes,<br>alertas prévios personalizados,<br>temas e seus próprios sons.", 1),
]}[SAME]
BLOBS = [
    "M0,1250 C300,1050 650,1350 900,1150 C1150,950 1300,1100 1398,1000 L1398,2034 L0,2034 Z",
    "M0,0 L1398,0 L1398,700 C1100,900 800,500 450,760 C250,900 100,800 0,880 Z M0,1600 C400,1450 900,1800 1398,1550 L1398,2034 L0,2034 Z",
    "M1398,0 L1398,1200 C1100,1000 900,1400 600,1250 C350,1120 200,1300 0,1200 L0,0 Z",
]

# Latin captions use DM Sans Medium, as the 6.9" slices do (font file: see motion/ja-slices/latin_text.py).
DM = (ROOT / "motion/ja-slices/fonts/DMSans[opsz,wght].ttf").as_uri().replace("[", "%5B").replace("]", "%5D")
LATIN = "" if A.lang in ("ja", "ko", "zh-Hant") else f"""@font-face{{font-family:DM;src:url('{DM}');font-weight:100 1000}}
body{{font-family:DM!important;font-optical-sizing:none;font-variation-settings:'opsz' 14}}
h1{{font-size:100px!important;font-weight:500!important;letter-spacing:0!important;line-height:1.04!important}} p{{font-size:46px!important}}"""

def html(img, head, sub, b):
    return f"""<!doctype html><html lang="{A.lang}"><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#B9725A;font-family:-apple-system,'SF Pro Display','Hiragino Sans',sans-serif;position:relative}}
svg{{position:absolute;inset:0}}
:lang(ja) h1{{font-size:{104 if A.size=="duo" else 100}px;letter-spacing:0;line-height:1.2;font-weight:800}} :lang(ja) p{{font-size:44px;line-height:1.45}}
:lang(ko),:lang(zh-Hant){{font-family:-apple-system,'SF Pro Display',{"'Apple SD Gothic Neo'" if A.lang=="ko" else "'PingFang TC'"},sans-serif;word-break:keep-all}}
:lang(ko) h1,:lang(zh-Hant) h1{{font-size:104px;letter-spacing:0;line-height:1.2;font-weight:700}} :lang(ko) p,:lang(zh-Hant) p{{font-size:44px;line-height:1.45}}
.cap{{position:absolute;top:{CT}px;left:0;right:0;text-align:center;color:#F4F4F7}}
h1{{font-size:112px;font-weight:700;letter-spacing:-0.035em;line-height:1.02}}
p{{margin:34px auto 0;font-size:46px;font-weight:500;line-height:1.25;max-width:1020px;color:#F4EDEA}}
{LATIN}
.phone{{position:absolute;left:50%;top:{PT}px;width:{PW}px;height:{round((PW-52)*2868/1320)+52}px;transform:translateX(-50%);
  border-radius:150px;background:#0b0b0e;padding:26px;box-shadow:0 0 0 6px #2a2a30,0 60px 140px rgba(0,0,0,.55)}}
.phone img{{width:100%;height:100%;border-radius:126px;display:block;object-fit:cover;object-position:top}}
</style></head><body>
<svg viewBox="0 0 1398 2034" width="{W}" height="{H}" preserveAspectRatio="none"><path d="{BLOBS[b]}" fill="#1E1512"/></svg>
<div class="cap"><h1>{head}</h1><p>{sub}</p></div>
<div class="phone"><img src="{img.as_uri()}"></div>
</body></html>"""

def free(p):   # never overwrite: earlier versions move to old/, the new one gets -v2, -v3... (as in latin_text.py)
    ver = lambda n: p.name if n == 1 else f"{p.stem}-v{n}{p.suffix}"
    old, n = p.parent / "old", 1
    while (p.parent / ver(n)).exists() or (old / ver(n)).exists(): n += 1
    for m in range(1, n):
        if (p.parent / ver(m)).exists():
            old.mkdir(exist_ok=True); (p.parent / ver(m)).rename(old / ver(m))
    return p.parent / ver(n)

async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=["--force-color-profile=srgb", "--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for k, (cap, head, sub, blob) in enumerate(FRAMES, 1):
            if ONLY and k not in ONLY: continue
            if not (SRC / f"{cap}.png").exists(): sys.exit(f"missing capture {SRC / cap}.png")
            tmp = OUT / f"_tmp{k}.html"
            tmp.write_text(html(SRC / f"{cap}.png", head, sub, blob))
            await pg.goto(tmp.as_uri()); await pg.wait_for_load_state("networkidle")
            if LATIN: assert await pg.evaluate("document.fonts.load('500 104px DM').then(f=>f.length)") == 1, "DM Sans did not load"
            out = free(OUT / f"duo-{k:02d}-{cap.split('-',1)[1].lower()}-{A.lang}-{W}x{H}.png")
            png = out.with_suffix(".tmp.png"); await pg.screenshot(path=str(png)); tmp.unlink()
            Image.open(png).convert("RGB").save(out); png.unlink()
            print(out.name, Image.open(out).size, Image.open(out).mode)
        await b.close()

asyncio.run(main())
