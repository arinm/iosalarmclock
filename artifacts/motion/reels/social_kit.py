#!/usr/bin/env python3
"""Builds the socialAI posting kit ~/Documents/SocialContent/punctual/posts/<id>/ for reels 01-07
(<id>-9x16.mp4 + <id>-cover.png + captions.md). See MARKETING.md, "Posting kit (socialAI)".
Never overwrites: refuses if a post folder already exists."""
import os, subprocess, sys
from pathlib import Path

OUT = Path("/Users/test/Project/alarm/artifacts/motion/reels/out")
KIT = Path.home() / "Documents/SocialContent/punctual/posts"

APP = "https://apps.apple.com/app/apple-store/id6783932992?pt=PROVIDER_ID&ct={ct}&mt=8"

TAGS_EN_IG = "#iphone #alarmclock #iosapps #productivity #morningroutine"
TAGS_EN_TT = "#alarmclock #iphoneapps #iphonetips #morningroutine #productivity"
TAGS_EN_FB = "#alarmclock #iphone"
TAGS_JA = "#二度寝 #目覚まし #アラーム #iPhoneアプリ #朝活"
TAGS_JA_FB = "#目覚まし #iPhoneアプリ"

# id, source mp4 (in OUT), cover time (s), title, lang, pro, captions{ig,fb,tt,x}
POSTS = [
 ("punctual-01-skip-today", "01-showreel-916-v2-social.mp4", "01-showreel-916-v2-master.mp4", 14.2,
  "Skip today. Keep tomorrow. (showreel)", "en", False, dict(
  ig="Skip today's alarm before it rings. Tomorrow still rings as usual.\n\nPunctual is an alarm clock for iPhone that skips one morning without turning the alarm off.",
  fb="Skip today's alarm before it rings. Tomorrow still rings as usual.\n\nPunctual is an alarm clock for iPhone that skips one morning without turning the alarm off, so there's nothing to remember to switch back on.",
  tt="Skip one morning without turning your alarm off. Tomorrow still rings as usual.",
  x="Skip today's alarm before it rings. Tomorrow still rings as usual.\n\nPunctual, an alarm clock for iPhone.")),
 ("punctual-02-forgot-to-turn-it-back-on", "02-forgot-to-turn-it-back-on.mp4", "02-forgot-to-turn-it-back-on-master.mp4", 1.0,
  "Forgot to turn it back on", "en", False, dict(
  ig="Turned your alarm off for a day off... and forgot to turn it back on?\n\nWith Punctual you skip just that one day. The next morning rings as usual.",
  fb="Turned your alarm off for a day off... and forgot to turn it back on?\n\nWith Punctual you skip just that one day. The next morning rings as usual.",
  tt="The day off was great. The next morning, not so much. Skip just one day instead of turning the alarm off.",
  x="Turned your alarm off for a day off and forgot to turn it back on?\n\nSkip just that one day instead. The next morning rings as usual.")),
 ("punctual-03-always-know-when-it-rings", "03-always-know-when-it-rings-v2.mp4", "03-always-know-when-it-rings-v2-master.mp4", 1.0,
  "Always know when it rings", "en", False, dict(
  ig="No more mental math at midnight.\n\nEvery alarm in Punctual shows exactly when it rings: \"Rings in 7h 37m\".",
  fb="No more mental math at midnight. Every alarm in Punctual shows exactly when it rings: \"Rings in 7h 37m\".",
  tt="Me at midnight: if I fall asleep right now, that's... Punctual just tells you. Rings in 7h 37m.",
  x="No more mental math at midnight.\n\nEvery alarm in Punctual shows exactly when it rings: \"Rings in 7h 37m\".")),
 ("punctual-04-decide-from-your-pillow", "04-decide-from-your-pillow.mp4", "04-decide-from-your-pillow-master.mp4", 2.2,
  "Decide from your pillow", "en", False, dict(
  ig="A heads-up 15 minutes before it rings.\n\nDon't need it today? Skip it right from the notification, without getting up.",
  fb="A heads-up 15 minutes before your alarm rings. Don't need it today? Skip it right from the notification, without getting up.",
  tt="Your alarm asks 15 minutes before it rings. Not today? Skip it from your pillow.",
  x="A heads-up 15 minutes before it rings.\n\nDon't need it today? Skip it from the notification, without getting up.")),
 ("punctual-05-going-away-pause-it", "05-going-away-pause-it.mp4", "05-going-away-pause-it-master.mp4", 2.1,
  "Going away? Pause it. (PRO)", "en", True, dict(
  ig="Going away? Pause your alarms for the trip. They come back on their own.\n\n(Vacation pause is part of Punctual Pro.)",
  fb="Going away? Pause your alarms for the trip. They come back on their own. (Vacation pause is part of Punctual Pro.)",
  tt="Out of office means out of alarms. Pause them for the trip, they come back on their own. (Punctual Pro)",
  x="Going away? Pause your alarms for the trip. They come back on their own.\n\n(Punctual Pro)")),
 ("punctual-06-skip-pause-off", "06-skip-pause-off-v2.mp4", "06-skip-pause-off-v2-master.mp4", 1.0,
  "Skip, pause, off", "en", True, dict(
  ig="Skip, pause, off: three different things. Punctual keeps them straight, so you see exactly what will ring.\n\n(Pause is part of Punctual Pro.)",
  fb="Skip, pause, off: three different things. Punctual keeps them straight, so you see exactly what will ring. (Pause is part of Punctual Pro.)",
  tt="Skip = just today. Pause = the whole trip. Off = off. Punctual shows you which one. (Pause: Punctual Pro)",
  x="Skip, pause, off: three different things.\n\nPunctual keeps them straight, so you see exactly what will ring. (Pause: Punctual Pro)")),
 ("punctual-07-are-you-up", "07-are-you-up.mp4", "07-are-you-up-master.mp4", 1.0,
  "Are you up? (PRO)", "en", True, dict(
  ig="Tapped Stop and fell back asleep?\n\nPunctual checks 5 minutes later and rings once more if you don't answer.\n\n(Are you up? is part of Punctual Pro.)",
  fb="Tapped Stop and fell back asleep? Punctual checks 5 minutes later and rings once more if you don't answer. (Are you up? is part of Punctual Pro.)",
  tt="Tapped Stop and fell back asleep? Punctual checks 5 minutes later. No answer, it rings once more. (Punctual Pro)",
  x="Tapped Stop and fell back asleep?\n\nPunctual checks 5 minutes later and rings once more if you don't answer. (Punctual Pro)")),
 ("punctual-07-are-you-up-ja", "07-are-you-up-ja.mp4", "07-are-you-up-ja-master.mp4", 1.0,
  "Are you up? JA (PRO)", "ja", True, dict(
  ig="「停止」をタップして、また寝ちゃった？\n\nPunctualが5分後に静かに確認。返事がなければ、もう一度鳴ります。\n\n（Punctual Pro の機能です）",
  fb="「停止」をタップして、また寝ちゃった？ Punctualが5分後に静かに確認。返事がなければ、もう一度鳴ります。（Punctual Pro の機能です）",
  tt="「停止」のあと、また寝ちゃう人へ。Punctualが5分後に確認して、返事がなければもう一度鳴ります。（Punctual Pro）",
  x="「停止」をタップして、また寝ちゃった？\n\nPunctualが5分後に静かに確認。返事がなければ、もう一度鳴ります。（Punctual Pro）")),
]

def x_weight(s):  # X counts CJK and most non-Latin as 2
    return sum(2 if ord(c) > 0x10FF else 1 for c in s)

def captions_md(pid, src, title, lang, pro, c):
    ja = lang == "ja"
    bio = "プロフィールのリンクから。" if ja else "Link in bio."
    ig_tags, tt_tags, fb_tags = (TAGS_JA, TAGS_JA, TAGS_JA_FB) if ja else (TAGS_EN_IG, TAGS_EN_TT, TAGS_EN_FB)
    fb_link_line = "App Storeのリンクはコメント欄に。" if ja else "App Store link in the comments."
    x_reply = ("App Storeで配信中 · iPhone用\n" if ja else "On the App Store, for iPhone:\n") + APP.format(ct="social-x")
    fb_comment = ("App Storeで配信中 · iPhone用\n" if ja else "On the App Store, for iPhone:\n") + APP.format(ct="social-fb")
    xw = x_weight(c["x"])
    assert xw <= 280, (pid, xw)
    notes = [
        f"- Video: `{pid}-9x16.mp4` (copie a `artifacts/motion/reels/out/{src}`), copertă `{pid}-cover.png`.",
        "- Audio: sunet sintetizat de noi (fără muzică licențiată) - decizia audio în socialAI: „as is”. Pe TikTok/IG poți adăuga un sunet nativ, dar nu e nevoie.",
        "- Fără preț, fără „free”, fără nume de concurenți; nu promitem că alarma sună sigur.",
    ]
    if pro:
        notes.append("- Funcție PRO: eticheta „Punctual Pro” rămâne în fiecare text.")
    if ja:
        notes.append("- Textul japonez NU e verificat de un vorbitor nativ și nu l-ai aprobat încă (draft din 20 nov). Postează-l după OK.")
    notes.append("- Linkurile de campanie au `pt=PROVIDER_ID` de completat - vezi `../../README.md`. Nu posta un link cu PROVIDER_ID în el.")
    return f"""# {title}

<!--
Format socialAI: importul citește numai secțiunile `## Instagram`, `## Facebook`, `## TikTok`.
Tot ce e deasupra lor (X, comentarii, note) e ignorat la import. TikTok rămâne ULTIMA secțiune:
textul ei merge până la sfârșitul fișierului.
-->

### X (manual, {xw}/280 caractere)

```text
{c['x']}
```

Reply imediat la postare (linkul în reply, nu în postare; X reduce reach-ul postărilor cu link):

```text
{x_reply}
```

### Comentariu Facebook (primul comentariu, fixat)

```text
{fb_comment}
```

### Note

{chr(10).join(notes)}

## Instagram

{c['ig']}

{bio}

{ig_tags}

## Facebook

{c['fb']}

{fb_link_line}

{fb_tags}

## TikTok

{c['tt']} {bio}

{tt_tags}
"""

def main():
    KIT.mkdir(parents=True, exist_ok=True)
    for pid, src, master, t, title, lang, pro, c in POSTS:
        d = KIT / pid
        if d.exists():
            sys.exit(f"exists, refusing to overwrite: {d}")
        d.mkdir()
        vid = d / f"{pid}-9x16.mp4"
        subprocess.run(["cp", "-c", str(OUT / src), str(vid)], check=True)  # APFS clone
        assert vid.stat().st_size < 25 * 1024 * 1024, (vid, vid.stat().st_size)
        subprocess.run(["ffmpeg", "-n", "-loglevel", "error", "-ss", str(t), "-i", str(OUT / master),
                        "-frames:v", "1", str(d / f"{pid}-cover.png")], check=True)
        (d / "captions.md").write_text(captions_md(pid, src, title, lang, pro, c))
        print("ok", pid, vid.stat().st_size)

if __name__ == "__main__":
    main()
