#!/usr/bin/env python3
"""Puts Punctual's store pages in App Store Connect as a DRAFT: the texts from
artifacts/app-store-listing*.md and the screenshots from
artifacts/app-store-screenshots/by-country/, in every language.

    python3 listing.py            # compares and prints what it would change
    python3 listing.py --apply    # saves a backup, makes the changes, reads them back
    python3 listing.py [--apply] --replace en-US:APP_IPHONE_61 --drop en-US:APP_IPHONE_65

Images that are already in a set are left alone unless the set is named: --replace takes out the
ones that are not ours and puts ours in, --drop deletes the whole set. Both save the images first,
in artifacts/asc-backup/.

It never submits, never attaches a build and never edits a live version.
Only what differs is written, so it is safe to run again.

The API client is Lock Screen Studio's asc.py. It reads the key from its own
folder and signs locally: this script never sees, prints or stores the key.
"""
import hashlib
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path.home() / "Project/iosstudio/scripts/appstore"))
import asc  # noqa: E402

BUNDLE_ID = "com.punctual.app"
ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "artifacts"
SHOTS = ART / "app-store-screenshots" / "by-country"
SIZES = {"APP_IPHONE_61": (1206, 2622), "APP_IPHONE_67": (1290, 2796), "APP_IPHONE_DUO": (1398, 2034)}
DISPLAY_TYPE = "APP_IPHONE_61"      # the one set every page has; Apple scales it for the other iPhones
# en-US also has the large size, from when an old 6.5" set still sat there (dropped 29 Dec 2026).
BOTH_SIZES = {"en-US"}
ASC_LOCALE = {"de": "de-DE", "fr": "fr-FR"}        # file code -> App Store Connect code
CODES = ["en-US", "de", "es-ES", "es-MX", "fr", "ja", "pt-BR",
         "it", "pt-PT", "ko", "zh-Hant", "en-GB", "en-AU", "en-CA", "fr-CA"]
LIMITS = {"name": 30, "subtitle": 30, "promotionalText": 170, "keywords": 100,
          "description": 4000, "whatsNew": 4000}
HEADINGS = {"name": "App Name", "subtitle": "Subtitle", "promotionalText": "Promotional Text",
            "keywords": "Keywords", "description": "Description"}
URLS = {"supportUrl": "Support URL", "marketingUrl": "Marketing URL", "privacyPolicyUrl": "Privacy Policy URL"}
EDITABLE = {"PREPARE_FOR_SUBMISSION", "REJECTED", "METADATA_REJECTED", "DEVELOPER_REJECTED"}
APPLY = "--apply" in sys.argv
DUO = "APP_IPHONE_DUO"              # 4 images of its own, for the pages whose folder has them
DUO_FOLDER = "iphone-duo-1398x2034"
BAD_ARGS = [a for i, a in enumerate(sys.argv[1:], 1)
            if a not in ("--apply", "--replace", "--drop") and sys.argv[i - 1] not in ("--replace", "--drop")]
REPLACE, DROP = ({tuple(sys.argv[i + 1].split(":")) for i, a in enumerate(sys.argv[:-1]) if a == flag}
                 for flag in ("--replace", "--drop"))


def many(fn, items):
    asc.token()     # signed once, before the threads start
    with ThreadPoolExecutor(8) as pool:
        return list(pool.map(fn, items))


def get(path, **query):
    return asc.call("GET", path, query=query or None)["data"]


def do(what, method, path, body=None):
    print(("  " if APPLY else "  [dry] ") + what, flush=True)
    return asc.call(method, path, body) if APPLY else None


def number():
    found = set(re.findall(r'MARKETING_VERSION: "?([\d.]+)"?', (ROOT / "project.yml").read_text()))
    if len(found) != 1:
        sys.exit(f"project.yml has different versions: {sorted(found)}")
    return found.pop()


def page(code, version):
    """One language's fields, read from its .md file and checked against Apple's limits."""
    path = ART / ("app-store-listing.md" if code == "en-US" else f"app-store-listing-{code}.md")
    text = re.sub(r"<!--.*?-->", "", path.read_text(), flags=re.S)
    parts = {}
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        parts.setdefault(head.strip(), body.strip())
    out = {}
    for field, title in HEADINGS.items():
        hits = [b for h, b in parts.items() if re.match(rf"{re.escape(title)}( \(|$)", h)]
        if len(hits) != 1 or not hits[0]:
            sys.exit(f"{path.name}: {len(hits)} sections for {title}")
        out[field] = hits[0]
    out["whatsNew"] = parts.get(f"What's New (v{version})") or sys.exit(f"{path.name}: no What's New for {version}")
    for field, limit in LIMITS.items():
        if len(out[field]) > limit:
            sys.exit(f"{path.name}: {field} has {len(out[field])} characters, the limit is {limit}")
        if field in ("name", "subtitle", "keywords", "promotionalText") and "\n" in out[field]:
            sys.exit(f"{path.name}: {field} has more than one line")
    for field, title in URLS.items():
        hit = re.search(rf"^- {title}: (https://\S+)$", text, flags=re.M)
        out[field] = hit.group(1) if hit else None
    return out


def has_duo(code):
    return any(SHOTS.glob(f"{code} */{DUO_FOLDER}"))


def shots(code, display_type=DISPLAY_TYPE):
    """The 8 files in display order: 01-slice-1 … 08-slice-5 in the folder itself,
    and the same slices, without the order number, in its 1290x2796 subfolder."""
    folder = next(iter(SHOTS.glob(f"{code} *")), None) or sys.exit(f"no screenshot folder for {code}")
    files = sorted(p for p in folder.glob("0*.png") if "1206x2622" in p.name)
    if [p.name[:2] for p in files] != [f"{n:02}" for n in range(1, 9)]:
        sys.exit(f"{folder.name}: expected 01..08, found {[p.name for p in files]}")
    if display_type == DUO:
        files = sorted((folder / DUO_FOLDER).glob("duo-0*.png"))
        if [p.name[:6] for p in files] != [f"duo-0{n}" for n in range(1, 5)]:
            sys.exit(f"{folder.name}: expected duo-01..duo-04, found {[p.name for p in files]}")
    elif display_type != DISPLAY_TYPE:
        size = "{}x{}".format(*SIZES[display_type])
        files = [folder / size / p.name[3:].replace("1206x2622", size) for p in files]
    for p in files:
        head = p.read_bytes()[:24]
        if (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")) != SIZES[display_type]:
            sys.exit(f"{p.name} has the wrong size for {display_type}")
    return files


def read_version(version_id):
    """locale -> its page as App Store Connect has it, with the screenshots of every set."""
    def one(loc):
        sets = {}
        got = asc.call("GET", f"/v1/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets",
                       query={"include": "appScreenshots", "limit[appScreenshots]": 50, "limit": 50})
        images = {x["id"]: x["attributes"] for x in got.get("included", [])}
        for s in got["data"]:
            sets[s["attributes"]["screenshotDisplayType"]] = {"id": s["id"], "shots": [
                {"id": x["id"], **{k: images[x["id"]].get(k) for k in (
                    "fileName", "fileSize", "sourceFileChecksum", "assetDeliveryState", "imageAsset")}}
                for x in s["relationships"]["appScreenshots"].get("data", [])]}
        return loc["attributes"]["locale"], {"id": loc["id"], **loc["attributes"], "sets": sets}
    return dict(many(one, get(f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations", limit=50)))


def read_info(app, live):
    """The app info (name, subtitle) that is live, or the one that can be edited."""
    for info in get(f"/v1/apps/{app}/appInfos"):
        if (info["attributes"]["state"] == "READY_FOR_DISTRIBUTION") == live:
            locs = get(f"/v1/appInfos/{info['id']}/appInfoLocalizations", limit=50)
            return info["id"], {l["attributes"]["locale"]: {"id": l["id"], **l["attributes"]} for l in locs}
    return None, {}


def differs(have, want):
    clean = lambda s: (s or "").replace("\r\n", "\n").strip()
    return {k: v for k, v in want.items() if clean(have.get(k)) != clean(v)}


def write(kind, parent, parent_id, locale, have, want):
    if have:
        change = differs(have, want)
        if change:
            do(f"{locale}: change {', '.join(change)}", "PATCH", f"/v1/{kind}/{have['id']}",
               {"data": {"type": kind, "id": have["id"], "attributes": change}})
        return have["id"]
    made = do(f"{locale}: new page ({', '.join(want)})", "POST", f"/v1/{kind}", {"data": {
        "type": kind, "attributes": {"locale": locale, **want},
        "relationships": {parent: {"data": {"type": parent + "s", "id": parent_id}}}}})
    return made["data"]["id"] if made else None


def same_shots(have, files):
    return [s["sourceFileChecksum"] for s in have] == [hashlib.md5(p.read_bytes()).hexdigest() for p in files]


def upload(set_id, path):
    data = path.read_bytes()
    shot = asc.call("POST", "/v1/appScreenshots", {"data": {
        "type": "appScreenshots", "attributes": {"fileName": path.name, "fileSize": len(data)},
        "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": set_id}}}}})["data"]
    for op in shot["attributes"]["uploadOperations"]:
        asc.upload_part(op["url"], op["method"], op["requestHeaders"], data[op["offset"]:op["offset"] + op["length"]])
    asc.call("PATCH", f"/v1/appScreenshots/{shot['id']}", {"data": {
        "type": "appScreenshots", "id": shot["id"],
        "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
    return shot["id"]


def save_images(locale, kind, shots, folder):
    """Keeps a copy of images that are about to be deleted. Stops if one can't be saved."""
    folder = folder / f"{locale} {kind}"
    folder.mkdir(parents=True)
    for n, s in enumerate(shots, 1):
        a = s["imageAsset"]
        url = a["templateUrl"].format(w=a["width"], h=a["height"], f="png")
        data = urllib.request.urlopen(url, timeout=60).read()      # a public image address, no key involved
        if data[:4] != b"\x89PNG":
            sys.exit(f"{locale} {kind} {s['fileName']}: could not save a copy, nothing deleted")
        (folder / f"{n:02}-{Path(s['fileName']).stem}.png").write_bytes(data)
    print(f"  {locale} {kind}: {len(shots)} images saved in {folder.relative_to(ROOT)}")


def put_shots(job):
    """Brings a set to exactly our files: keeps the ones that are there, deletes the others, uploads the rest.
    The order is set at the end, so the files can go up together."""
    locale, display_type, loc_id, set_id, have, files = job
    if not set_id:
        set_id = asc.call("POST", "/v1/appScreenshotSets", {"data": {
            "type": "appScreenshotSets", "attributes": {"screenshotDisplayType": display_type},
            "relationships": {"appStoreVersionLocalization": {
                "data": {"type": "appStoreVersionLocalizations", "id": loc_id}}}}})["data"]["id"]
    there = {s["sourceFileChecksum"]: s["id"] for s in have}
    sums = [hashlib.md5(p.read_bytes()).hexdigest() for p in files]
    for s in have:
        if s["sourceFileChecksum"] not in sums:
            asc.call("DELETE", f"/v1/appScreenshots/{s['id']}")
    with ThreadPoolExecutor(4) as pool:
        ids = list(pool.map(lambda x: there.get(x[0]) or upload(set_id, x[1]), zip(sums, files)))
    asc.call("PATCH", f"/v1/appScreenshotSets/{set_id}/relationships/appScreenshots",
             {"data": [{"type": "appScreenshots", "id": i} for i in ids]})
    print(f"  {locale} {display_type}: {len(ids)} screenshots in place, {sum(c not in there for c in sums)} new", flush=True)


def main():
    if BAD_ARGS or any(len(x) != 2 for x in REPLACE | DROP):
        sys.exit(__doc__)
    version = number()
    pages = {ASC_LOCALE.get(c, c): page(c, version) for c in CODES}
    files = {(ASC_LOCALE.get(c, c), t): shots(c, t) for c in CODES for t in SIZES
             if t == DISPLAY_TYPE or (t == DUO and has_duo(c)) or (t not in (DISPLAY_TYPE, DUO) and c in BOTH_SIZES)}
    if REPLACE - set(files) or DROP & set(files):
        sys.exit(f"no files for {REPLACE - set(files)}, or a set to drop is one of ours: {DROP & set(files)}")
    app = get("/v1/apps", **{"filter[bundleId]": BUNDLE_ID})[0]["id"]

    versions = get(f"/v1/apps/{app}/appStoreVersions", **{"filter[platform]": "IOS", "limit": 10})
    state = {v["attributes"]["versionString"]: (v["id"], v["attributes"]["appVersionState"]) for v in versions}
    draft_id = None
    if version in state:
        draft_id, now = state[version]
        if now not in EDITABLE:
            sys.exit(f"{version} is {now}: not touching it")
    print(f"version {version}: {'draft exists' if draft_id else 'no draft yet'}")

    # Before a draft exists the live version stands in for it: a new version starts as its copy.
    base_id = draft_id or versions[0]["id"]
    base = read_version(base_id)
    info_id, info = read_info(app, live=not draft_id)
    if APPLY:
        folder = ART / "asc-backup"
        folder.mkdir(exist_ok=True)
        stamp = f"{datetime.now():%Y-%m-%d-%H%M%S}"
        backup = folder / f"{stamp}-{version}-before.json"
        backup.write_text(json.dumps({"versions": state, "info": info, "pages": base}, indent=1, ensure_ascii=False))
        print(f"backup: {backup.relative_to(ROOT)}")
    if not draft_id:
        made = do(f"create the draft {version}", "POST", "/v1/appStoreVersions", {"data": {
            "type": "appStoreVersions",
            "attributes": {"platform": "IOS", "versionString": version, "releaseType": "AFTER_APPROVAL"},
            "relationships": {"app": {"data": {"type": "apps", "id": app}}}}})
        if made:
            draft_id = made["data"]["id"]
            base = read_version(draft_id)
            info_id, info = read_info(app, live=False)
            if not info_id:
                sys.exit("the draft has no editable app info")

    print("name, subtitle, privacy link")
    for locale, p in pages.items():
        want = {k: p[k] for k in ("name", "subtitle", "privacyPolicyUrl") if p[k]}
        write("appInfoLocalizations", "appInfo", info_id, locale, info.get(locale), want)

    print("texts")
    if draft_id:    # an app info locale can create its page by itself
        base = read_version(draft_id)
    ids = {}
    for locale, p in pages.items():
        have = base.get(locale)
        want = {k: p[k] for k in ("description", "keywords", "promotionalText", "whatsNew", "supportUrl", "marketingUrl") if p[k]}
        ids[locale] = write("appStoreVersionLocalizations", "appStoreVersion", draft_id, locale, have, want)

    print("screenshots")
    jobs, gone = [], []
    for (locale, kind), paths in files.items():
        have = base.get(locale, {}).get("sets", {}).get(kind, {"id": None, "shots": []})
        if have["shots"] and same_shots(have["shots"], paths):
            print(f"  {locale} {kind}: the same {len(paths)} images are there already")
        elif have["shots"] and (locale, kind) in REPLACE:
            sums = [hashlib.md5(p.read_bytes()).hexdigest() for p in paths]
            out = [s for s in have["shots"] if s["sourceFileChecksum"] not in sums]
            print(f"  {'' if APPLY else '[dry] '}{locale} {kind}: take out {[s['fileName'] for s in out]}, "
                  f"keep {len(have['shots']) - len(out)}, {len(paths)} at the end")
            gone.append((locale, kind, out))
            jobs.append((locale, kind, ids[locale], have["id"], have["shots"], paths))
        elif have["shots"]:
            print(f"  {locale} {kind}: DIFFERENT images there: {[s['fileName'] for s in have['shots']]}: not replaced")
        else:
            print(f"  {'' if APPLY else '[dry] '}{locale} {kind}: upload {len(paths)}")
            jobs.append((locale, kind, ids[locale], have["id"], [], paths))
    drops = []
    for locale, kind in sorted(DROP):
        have = base.get(locale, {}).get("sets", {}).get(kind)
        if not have:
            print(f"  {locale} {kind}: no such set, nothing to drop")
            continue
        print(f"  {'' if APPLY else '[dry] '}{locale} {kind}: DROP the set, {[s['fileName'] for s in have['shots']]}")
        gone.append((locale, kind, have["shots"]))
        drops.append(have["id"])
    if gone:        # what we delete must belong to the draft alone
        others = {i for v in versions if v["id"] != draft_id and v["attributes"]["appVersionState"] == "READY_FOR_DISTRIBUTION"
                  for p in read_version(v["id"]).values() for t in p["sets"].values()
                  for i in [t["id"], *(s["id"] for s in t["shots"])]}
        mine = set(drops) | {s["id"] for _, _, out in gone for s in out}
        if mine & others:
            sys.exit("a set or image to delete also belongs to the live version: stopped, nothing deleted")
        print(f"  {len(mine)} sets and images to delete, none of them in the live version ({len(others)} there)")
    if not APPLY:
        return
    for locale, kind, out in gone:
        if out:
            save_images(locale, kind, out, folder / f"{stamp}-{version}-images")
    for set_id in drops:
        asc.call("DELETE", f"/v1/appScreenshotSets/{set_id}")
    many(put_shots, jobs)
    check(app, draft_id, pages, files)


def check(app, draft_id, pages, files):
    """Reads everything back and compares it with the files."""
    print("reading back")
    for _ in range(20):
        now = read_version(draft_id)
        waiting = [s for l, t in files for s in now[l]["sets"][t]["shots"]
                   if (s["assetDeliveryState"] or {}).get("state") not in ("COMPLETE", "FAILED")]
        if not waiting:
            break
        print(f"  {len(waiting)} images still processing", flush=True)
        time.sleep(10)
    _, info = read_info(app, live=False)
    bad = []
    for locale, p in pages.items():
        bad += [f"{locale} {k}" for k in differs(info.get(locale, {}), {k: p[k] for k in ("name", "subtitle")})]
        bad += [f"{locale} {k}" for k in differs(now.get(locale, {}), {k: p[k] for k in (
            "description", "keywords", "promotionalText", "whatsNew")})]
    for (locale, kind), paths in files.items():
        got = now[locale]["sets"][kind]["shots"]
        if not same_shots(got, paths):
            bad.append(f"{locale} {kind}: not our images, or not in order")
        bad += [f"{locale} {k}: still there" for l, k in DROP if l == locale and k in now[locale]["sets"]]
        bad += [f"{locale} {s['fileName']}" for s in got if (s["assetDeliveryState"] or {}).get("state") != "COMPLETE"]
    state = asc.call("GET", f"/v1/appStoreVersions/{draft_id}")["data"]["attributes"]["appVersionState"]
    print(f"  {len(pages)} pages, {len(files)} screenshot sets, version state: {state}")
    print("  everything matches the files" if not bad else f"  NOT RIGHT: {bad}")


if __name__ == "__main__":
    main()
