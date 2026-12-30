#!/usr/bin/env python3
"""Puts the header banner of every store page on the DRAFT version in App Store Connect:
artifacts/app-store-screenshots/by-country/<code ...>/header-mark-*.png

    python3 headers.py            # compares and prints what it would change
    python3 headers.py --apply    # makes the changes and reads them back

A page that already has a header is left alone. A banner whose exact file is already in the
app's Asset Library is used from there (so en-GB, en-AU, en-CA share the approved en-US one and
fr-CA the fr one); the others are uploaded. Apple reviews a new image together with the version
it sits on. It never submits anything and never touches a live version.

The API client is Lock Screen Studio's asc.py, as in listing.py: the key is never seen here.
"""
import hashlib
import sys
import time

import listing
from listing import APPLY, ASC_LOCALE, BUNDLE_ID, CODES, EDITABLE, SHOTS, asc, do, get, many

PLACEMENT = "PRODUCT_PAGE_HEADER_ASSET"
SPEC = "1eb43b80-e0b7-4d96-bd32-47a42a8c5fed"       # Apple's id for the 3840x1646 header image
SIZE = (3840, 1646)
READY = ("PREPARE_FOR_SUBMISSION", "APPROVED")


def banner(code):
    found = [p for folder in SHOTS.glob(f"{code} *") for p in folder.glob("header-mark*.png")]
    if len(found) != 1:
        sys.exit(f"{code}: expected one header, found {[p.name for p in found]}")
    head = found[0].read_bytes()[:26]
    if (int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")) != SIZE or head[25] != 2:
        sys.exit(f"{found[0].name}: not an opaque RGB {SIZE[0]}x{SIZE[1]} PNG")
    return found[0]


def library(app):
    return {i["id"]: i["attributes"] for i in get(
        f"/v1/appAssetLibraries/{app}/images", **{"filter[category]": "CREATIVE_ASSETS", "limit": 200})}


def on_pages(version_id):
    """locale -> (page id, id of the image in its header or None)"""
    def one(loc):
        found = get(f"/v1/appStoreVersionLocalizations/{loc['id']}/placements",
                    **{"filter[placementType]": PLACEMENT, "include": "image"})
        image = ((found[0]["relationships"].get("image") or {}).get("data") or {}).get("id", "?") if found else None
        return loc["attributes"]["locale"], (loc["id"], image)
    return dict(many(one, get(f"/v1/appStoreVersions/{version_id}/appStoreVersionLocalizations", limit=50)))


def upload(app, path):
    data = path.read_bytes()
    image = asc.call("POST", "/v1/appAssetLibraryImages", {"data": {
        "type": "appAssetLibraryImages",
        "attributes": {"fileName": path.name, "fileSize": len(data),
                       "category": "CREATIVE_ASSETS", "referenceName": path.name},
        "relationships": {"assetLibrary": {"data": {"type": "appAssetLibraries", "id": app}}}}})["data"]
    for op in image["attributes"]["uploadOperations"]:
        asc.upload_part(op["url"], op["method"], op["requestHeaders"], data[op["offset"]:op["offset"] + op["length"]])
    asc.call("PATCH", f"/v1/appAssetLibraryImages/{image['id']}", {"data": {
        "type": "appAssetLibraryImages", "id": image["id"], "attributes": {"uploaded": True}}})
    return image["id"]


def main():
    if set(sys.argv[1:]) - {"--apply"}:
        sys.exit(__doc__)
    files = {ASC_LOCALE.get(c, c): banner(c) for c in CODES}
    app = get("/v1/apps", **{"filter[bundleId]": BUNDLE_ID})[0]["id"]
    number = listing.number()
    versions = get(f"/v1/apps/{app}/appStoreVersions", **{"filter[platform]": "IOS", "limit": 10})
    draft = [v for v in versions if v["attributes"]["versionString"] == number
             and v["attributes"]["appVersionState"] in EDITABLE]
    if not draft:
        sys.exit(f"no draft {number} that can be edited")
    draft_id = draft[0]["id"]
    print(f"draft {number}")

    have, pages = library(app), on_pages(draft_id)
    if set(files) - set(pages):
        sys.exit(f"the draft has no page for {sorted(set(files) - set(pages))}: run listing.py first")

    # An image in the library is known by its file name and exact size, the approved one first.
    known = {}
    for image_id, a in sorted(have.items(), key=lambda x: x[1]["state"] != "APPROVED"):
        if a["state"] in READY and a["specId"] == SPEC:
            known.setdefault((a["fileName"], a["fileSize"]), image_id)
    by_sum = {}
    for path in files.values():
        image_id = known.get((path.name, path.stat().st_size))
        if image_id:
            by_sum.setdefault(hashlib.md5(path.read_bytes()).hexdigest(), image_id)

    todo = {}
    for locale, path in files.items():
        image_id = pages[locale][1]
        if image_id:
            a = have.get(image_id, {})
            print(f"  {locale}: has {a.get('fileName')} ({a.get('state')})"
                  + ("" if a.get("fileSize") == path.stat().st_size else f"  DIFFERENT from {path.name}: not replaced"))
        else:
            todo[locale] = path

    for locale, path in todo.items():
        digest = hashlib.md5(path.read_bytes()).hexdigest()
        if digest in by_sum:
            a = have[by_sum[digest]]
            print(f"  {locale}: the same image is in the library, {a['fileName']} ({a['state']})")
        else:
            print(f"  {'' if APPLY else '[dry] '}{locale}: upload {path.name}", flush=True)
            by_sum[digest] = upload(app, path) if APPLY else None

    if APPLY and todo:
        wanted = {by_sum[hashlib.md5(p.read_bytes()).hexdigest()] for p in todo.values()}
        for _ in range(24):
            have = library(app)
            if all(have.get(i, {}).get("state") in READY + ("FAILED",) for i in wanted):
                break
            print("  waiting for Apple to process the images", flush=True)
            time.sleep(5)
        bad = [(have.get(i, {}).get("fileName"), have.get(i, {}).get("state"), have.get(i, {}).get("stateDetails"))
               for i in wanted if have.get(i, {}).get("state") not in READY or have[i]["specId"] != SPEC]
        if bad:
            sys.exit(f"not usable as a header, nothing placed: {bad}")

    for locale, path in todo.items():
        image_id = by_sum[hashlib.md5(path.read_bytes()).hexdigest()]
        do(f"{locale}: put it on the page", "POST", "/v1/appAssetLibraryPlacements", {"data": {
            "type": "appAssetLibraryPlacements",
            "attributes": {"placementType": PLACEMENT, "placementGroup": "DEFAULT_PROFILE"},
            "relationships": {
                "image": {"data": {"type": "appAssetLibraryImages", "id": image_id}},
                "appStoreVersionLocalization": {
                    "data": {"type": "appStoreVersionLocalizations", "id": pages[locale][0]}}}}})
    if not APPLY:
        return

    print("reading back")
    have, pages, bad = library(app), on_pages(draft_id), []
    for locale, path in files.items():
        a = have.get(pages[locale][1], {})
        ok = a.get("fileSize") == path.stat().st_size and a.get("specId") == SPEC and a.get("state") in READY
        print(f"  {locale}: {a.get('fileName')} ({a.get('state')})" + ("" if ok else "  NOT RIGHT"))
        bad += [] if ok else [locale]
    state = asc.call("GET", f"/v1/appStoreVersions/{draft_id}")["data"]["attributes"]["appVersionState"]
    print(f"  {len(files)} pages, version state: {state}")
    print("  every page has its header" if not bad else f"  NOT RIGHT: {bad}")


if __name__ == "__main__":
    main()
