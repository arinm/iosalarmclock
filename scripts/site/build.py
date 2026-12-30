#!/usr/bin/env python3
"""Builds punctualalarm.com (docs/) from templates/ and strings/<lang>.json.

    python3 build.py --check    check the texts only, write nothing
    python3 build.py            check, then write the pages into docs/

English keeps its addresses; every other language lives in its own folder.
privacy.html and terms.html are written by hand, in English only.
To change a text: edit strings/en.json AND the other languages, then build.
Publishing = pushing docs/ to main; this script never does that.
"""
import collections, html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).parent
DOCS = HERE.parent.parent / "docs"
SITE = "https://punctualalarm.com"
STORE = "https://apps.apple.com/app/id6783932992"
UPDATED = "2026-12-29"
PAGES = ("home", "guide", "support")

Lang = collections.namedtuple("Lang", "file folder tag hreflang og region name")
LANGS = [
    Lang("en", "", "en", ["en", "x-default"], "en_US", "United States & international", "English"),
    Lang("de", "de", "de", ["de"], "de_DE", "Deutschland", "Deutsch"),
    Lang("es", "es", "es-419", ["es"], "es_MX", "México y Latinoamérica", "Español"),
    Lang("es-es", "es-es", "es-ES", ["es-ES"], "es_ES", "España", "Español"),
    Lang("fr", "fr", "fr", ["fr"], "fr_FR", "France et Canada", "Français"),
    Lang("it", "it", "it", ["it"], "it_IT", "Italia", "Italiano"),
    Lang("ja", "ja", "ja", ["ja"], "ja_JP", "日本", "日本語"),
    Lang("ko", "ko", "ko", ["ko"], "ko_KR", "대한민국", "한국어"),
    Lang("pt-br", "pt-br", "pt-BR", ["pt-BR", "pt"], "pt_BR", "Brasil", "Português"),
    Lang("pt-pt", "pt-pt", "pt-PT", ["pt-PT"], "pt_PT", "Portugal", "Português"),
    Lang("zh-hant", "zh-hant", "zh-Hant", ["zh-Hant", "zh-TW", "zh-HK"], "zh_TW", "台灣與香港", "繁體中文"),
]
GLOBE = ('<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
         'stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 '
         '3.9 5.5 3.9 9s-1.3 6.5-3.9 9c-2.6-2.5-3.9-5.5-3.9-9S9.4 5.5 12 3Z"/></svg>')


def strings(lang):
    return json.loads((HERE / f"strings/{lang.file}.json").read_text("utf-8"))


def path(lang, page, s):
    base = f"/{lang.folder}/" if lang.folder else "/"
    return base + {"home": "", "guide": s["guide.slug"] + ".html", "support": "support.html"}[page]


def plain(text):
    text = re.sub(r"<br\s*/?>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text))).strip()


# ---------- structured data ----------

def faq(pairs, s):
    return [{"@type": "Question", "name": plain(s[q]),
             "acceptedAnswer": {"@type": "Answer", "text": plain(s[a])}} for q, a in pairs]


def ld(page, lang, s):
    url, org, app = SITE + path(lang, page, s), f"{SITE}/#org", f"{SITE}/#app"
    if page == "home":
        offers = [("Free", "0"), ("Pro Monthly", "1.99"), ("Pro Yearly", "9.99"), ("Pro Lifetime", "19.99")]
        answers = ["p1", "p3", "p4", "p5", "p6", "p7", "p8", "p9", "p10"]   # p2 is only a link to the guide
        graph = [
            {"@type": "Organization", "@id": org, "name": "Arin IT Solutions", "url": f"{SITE}/",
             "logo": f"{SITE}/assets/icon-180.png", "email": "contact@arinitsolutions.com"},
            {"@type": "WebSite", "@id": f"{url}#website", "name": "Punctual", "url": url,
             "inLanguage": lang.tag, "publisher": {"@id": org}},
            {"@type": "SoftwareApplication", "@id": app, "name": "Punctual: Smart Alarm Clock", "downloadUrl": STORE,
             "operatingSystem": "iOS 26.0 or later", "applicationCategory": "UtilitiesApplication",
             "description": plain(s["home.ld.description"]), "url": url, "image": f"{SITE}/assets/icon-180.png",
             "screenshot": f"{SITE}/assets/{lang.file}/shot-home-900.webp",
             "offers": [{"@type": "Offer", "name": n, "price": p, "priceCurrency": "USD"} for n, p in offers],
             "author": {"@id": org}},
            {"@type": "FAQPage", "@id": f"{url}#faq", "inLanguage": lang.tag,
             "mainEntity": faq([(f"home.faq.summary{i}", f"home.faq.{a}") for i, a in enumerate(answers, 1)], s)}]
    elif page == "guide":
        graph = [
            {"@type": "Article", "@id": f"{url}#article", "headline": plain(s["guide.title"]),
             "description": plain(s["guide.meta.description2"]), "url": url, "mainEntityOfPage": url,
             "inLanguage": lang.tag, "datePublished": "2026-09-24" if lang.file == "en" else UPDATED,
             "dateModified": UPDATED, "author": {"@id": org}, "publisher": {"@id": org}, "about": {"@id": app}},
            {"@type": "FAQPage", "@id": f"{url}#faq", "inLanguage": lang.tag,
             "mainEntity": faq([(f"guide.s6.h3{i}", f"guide.s6.p{i}") for i in (1, 2, 3)], s)}]
    else:
        return ""
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">\n' + data.replace("</", "<\\/") + "\n</script>"


# ---------- pages ----------

def render(page, lang, S):
    s = S[lang.file]
    t = (HERE / f"templates/{page}.html").read_text("utf-8")

    def links(cls):
        items = []
        for l in LANGS:
            here = ' aria-current="true"' if l is lang else ""
            label = (f"<span>{html.escape(l.region)}</span><span>{l.name}</span>" if cls == "menu" else
                     l.name + ({"es": " (Latinoamérica)", "es-es": " (España)", "pt-br": " (Brasil)",
                                "pt-pt": " (Portugal)"}.get(l.file, "")))
            items.append(f'<li><a href="{path(l, page, S[l.file])}" hreflang="{l.tag}" lang="{l.tag}"{here}>{label}</a></li>')
        return "\n    ".join(items)

    title = html.escape(s["common.language"], quote=True)
    alternates = [f'<link rel="canonical" href="{SITE}{path(lang, page, s)}">']
    alternates += [f'<link rel="alternate" hreflang="{h}" href="{SITE}{path(l, page, S[l.file])}">'
                   for l in LANGS for h in l.hreflang]
    og = f"{SITE}/assets/og.png" if lang.file == "en" else f"{SITE}/assets/{lang.file}/og.png"
    marks = {
        "lang": lang.tag, "url": SITE + path(lang, page, s), "oglocale": lang.og, "og": og, "dir": lang.file,
        "links": "\n".join(alternates), "ld": ld(page, lang, s), "css": (HERE / "templates/lang.css").read_text("utf-8"),
        "langbtn": f'<button class="lang-btn" type="button" popovertarget="languages" aria-label="{title}: {lang.name}">'
                   f"{GLOBE}<span>{lang.name}</span></button>",
        "menu": f'<div class="lang-menu" id="languages" popover role="navigation" aria-label="{title}">\n  <ul>\n    {links("menu")}\n  </ul>\n</div>',
        "footlangs": f'  <nav class="wrap foot-langs" aria-label="{title}">\n  <ul>\n    {links("foot")}\n  </ul>\n  </nav>\n',
    }
    t = re.sub(r"\[\[(\w+)\]\]", lambda m: marks[m[1]], t)

    def text(m):
        v = s[m[1]]
        # inside an attribute the quotes must be escaped too
        attr = t[:m.start()].rfind('="') > max(t[:m.start()].rfind(">"), t[:m.start()].rfind("<"))
        return v.replace('"', "&quot;") if attr else v
    t = re.sub(r"\{\{([\w.]+)\}\}", text, t)
    t = re.sub(r'(<(?:title|meta)[^>]*>[^<]*)&(?!\w+;|#)', r"\1&amp;", t)
    english_only = "" if lang.file == "en" else '" hreflang="en'
    for k, v in {"@home": path(lang, "home", s), "@guide": path(lang, "guide", s), "@support": path(lang, "support", s),
                 "@privacy": "/privacy.html" + english_only, "@terms": "/terms.html" + english_only}.items():
        t = t.replace(f'href="{k}', f'href="{v}')
    return t


# ---------- checks ----------

class Balance(HTMLParser):
    VOID = {"meta", "link", "img", "br", "path", "circle", "rect", "input", "hr"}

    def __init__(self):
        super().__init__(); self.stack, self.bad, self.hrefs, self.ids = [], [], [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "href" in a: self.hrefs.append(a["href"])
        if "id" in a: self.ids.add(a["id"])
        if tag not in self.VOID: self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs): pass

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1][0] == tag: self.stack.pop()
        else: self.bad.append(f"</{tag}> at line {self.getpos()[0]}, open: {self.stack[-1:]}")


def numbers(v):
    v = re.sub(r"&#?\w+;|<[^>]+>|@\w+", " ", v)
    return sorted(re.sub(r"[.,:]", ".", n) for n in re.findall(r"\d+(?:[.,:]\d+)?", v))


# The app captures and the clock formats differ per language, so do these numbers.
# 12月, 1日, 1回, 하루 … : months and "one day" are written with digits there, in words in English
CJK_COUNTS = re.compile(r"(?<!\d)(?:12(?=[月월])|1(?=[日回天次일번회]))")
FREE_NUMBERS = {"home.top.chip", "home.skip.span2", "home.features.p2", "guide.s1.p3"}


def check(S):
    en, problems = S["en"], []
    for l in LANGS[1:]:
        s = S[l.file]
        say = lambda k, m: problems.append(f"{l.file} {k}: {m}")
        for k in en.keys() - s.keys(): say(k, "missing")
        for k in s.keys() - en.keys(): say(k, "not in English")
        for k in en.keys() & s.keys():
            a, b = en[k], s[k]
            if not b.strip(): say(k, "empty"); continue
            tags = lambda v: sorted(re.findall(r"<[^>]+>", v))
            if tags(a) != tags(b): say(k, f"tags differ: {tags(a)} / {tags(b)}")
            if k not in FREE_NUMBERS and numbers(a) != numbers(CJK_COUNTS.sub('', b)): say(k, f"numbers differ: {numbers(a)} / {numbers(b)}")
            if a == b and len(a) > 12 and k not in ("home.footer.line1", "guide.slug"): say(k, "still English")
            if '"' in re.sub(r"<[^>]+>", "", b) and '"' not in re.sub(r"<[^>]+>", "", a): say(k, "straight quotes")
        if not re.fullmatch(r"[a-z0-9-]+", s.get("guide.slug", "")): say("guide.slug", "only a-z, 0-9 and -")
        wide = l.file in ("ja", "ko", "zh-hant")
        for k in s:
            limit = {"title1": 38 if wide else 65, "description1": 90 if wide else 165}.get(k.split(".")[-1])
            if ".meta." in k and limit and len(plain(s[k])) > limit: say(k, f"{len(plain(s[k]))} characters, limit {limit}")
    return problems


def check_pages(out):
    problems = []
    ids = {}
    for p, t in out.items():
        if not p.endswith(".html"): continue
        b = Balance(); b.feed(t); ids[p] = b
        problems += [f"{p}: {x}" for x in b.bad] + [f"{p}: <{x}> from line {n} never closed" for x, n in b.stack]
        problems += [f"{p}: left over {x}" for x in re.findall(r"\{\{.*?\}\}|\[\[\w+\]\]|=\"@\w+", t)]
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S): json.loads(block)
    for p, b in ids.items():
        for h in b.hrefs:
            if h.startswith(SITE): h = h[len(SITE):]
            if re.match(r"https?:|mailto:", h): continue
            target, _, frag = h.partition("#")
            f = p if not target else target.lstrip("/") + ("index.html" if target.endswith("/") else "")
            if f not in out and not (DOCS / f).is_file(): problems.append(f"{p}: dead link {h}")
            elif frag and f in ids and frag not in ids[f].ids: problems.append(f"{p}: no #{frag} in {f}")
        for img in re.findall(r"/assets/[\w./-]+", out[p]):
            if img != "/assets/lang.js" and not (DOCS / img.lstrip("/")).is_file(): problems.append(f"{p}: missing file {img}")
    return sorted(set(problems))


# ---------- the other files ----------

def sitemap(S):
    rows = []
    for page in PAGES:
        alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE}{path(l, page, S[l.file])}"/>'
                       for l in LANGS for h in l.hreflang)
        rows += [f"  <url><loc>{SITE}{path(l, page, S[l.file])}</loc><lastmod>{UPDATED}</lastmod>{alts}\n  </url>" for l in LANGS]
    rows += [f"  <url><loc>{SITE}/{p}.html</loc><lastmod>2026-07-18</lastmod></url>" for p in ("privacy", "terms")]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")


def llms(S):
    langs = "\n".join(f"- [{l.name} ({l.region})]({SITE}{path(l, 'home', S[l.file])}): "
                      f"[{plain(S[l.file]['guide.title'])}]({SITE}{path(l, 'guide', S[l.file])})" for l in LANGS[1:])
    return (HERE / "templates/llms.txt").read_text("utf-8").replace("[[languages]]", langs)


def notfound(S):
    data = {l.folder: [l.tag] + [S[l.file]["notfound." + k] for k in ("title", "text", "back")] for l in LANGS[1:]}
    s = S["en"]
    t = (HERE / "templates/404.html").read_text("utf-8")
    for k in ("title", "text", "back"): t = t.replace("{{notfound.%s}}" % k, s["notfound." + k])
    return t.replace("[[data]]", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


def langjs(S):
    data = {l.tag: [S[l.file]["suggest." + k] for k in ("text", "action", "dismiss")] for l in LANGS}
    return (HERE / "templates/lang.js").read_text("utf-8").replace("[[data]]", json.dumps(data, ensure_ascii=False, indent=1))


def main():
    global LANGS
    only = [a for a in sys.argv[1:] if not a.startswith("-")]
    if only: LANGS = [l for l in LANGS if l.file == "en" or l.file in only]     # partial: for checks and trials
    S = {l.file: strings(l) for l in LANGS}
    problems = check(S)
    if "--check" in sys.argv:
        print("\n".join(problems) or "texts OK"); sys.exit(bool(problems))
    out = {}
    for l in LANGS:
        for page in PAGES:
            p = path(l, page, S[l.file]).lstrip("/")
            out[p + "index.html" if page == "home" else p] = render(page, l, S)
    out.update({"sitemap.xml": sitemap(S), "llms.txt": llms(S), "404.html": notfound(S), "assets/lang.js": langjs(S)})
    problems += check_pages(out)
    if problems: print("\n".join(problems)); sys.exit("nothing written")
    dest = Path(next((a[6:] for a in sys.argv if a.startswith("--out=")), DOCS))
    for p, t in out.items():
        f = dest / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t, "utf-8")
    print(f"{len(out)} files written to {dest}")


if __name__ == "__main__":
    main()
