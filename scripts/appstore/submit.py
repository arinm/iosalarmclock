#!/usr/bin/env python3
"""Attaches an uploaded build to the DRAFT version in App Store Connect and sends the version to
App Review. The version number comes from project.yml, the build number is always typed by hand:

    python3 submit.py 35            # checks everything and prints what it would do
    python3 submit.py 35 --apply    # attaches the build and SUBMITS the version

It stops, and changes nothing, unless: the build is processed and has every language of the app,
the draft's pages are the same as the files (listing.py, headers.py), and nothing else is in review.
The upload itself is done from Xcode. The key is never seen here, as in listing.py.
"""
import subprocess
import sys
import time
from pathlib import Path

import listing
from listing import APPLY, BUNDLE_ID, EDITABLE, asc, do, get

# The languages in the app itself. A build made from another folder or branch lacks some of them.
LANGUAGES = {"en", "de", "es", "es-419", "fr", "it", "ja", "ko", "pt-BR", "pt-PT", "zh-Hant"}
SENT = ("WAITING_FOR_REVIEW", "IN_REVIEW")


def the_build(app, number, build):
    got = asc.call("GET", "/v1/builds", query={
        "filter[app]": app, "filter[version]": build, "filter[preReleaseVersion.version]": number,
        "include": "buildBundles"})
    if len(got["data"]) != 1:
        sys.exit(f"build {number} ({build}): {len(got['data'])} found in App Store Connect, it has to be uploaded first")
    found, a = got["data"][0], got["data"][0]["attributes"]
    if a["processingState"] != "VALID" or a["expired"]:
        sys.exit(f"build {number} ({build}) is {a['processingState']}, expired: {a['expired']}")
    if a["usesNonExemptEncryption"] is not False:
        sys.exit(f"build {number} ({build}): the encryption question is not answered")
    apps = [x["attributes"] for x in got.get("included", [])
            if x["type"] == "buildBundles" and x["attributes"]["bundleId"] == BUNDLE_ID]
    languages = set(apps[0]["locales"] or []) if len(apps) == 1 else set()
    if languages != LANGUAGES:
        sys.exit(f"build {number} ({build}) is not the right one. Missing languages: "
                 f"{sorted(LANGUAGES - languages)}, unexpected: {sorted(languages - LANGUAGES)}")
    print(f"  build {number} ({build}): processed, {len(languages)} languages, uploaded {a['uploadedDate']}")
    return found["id"]


def pages_are_ready():
    """The dry runs of the other two scripts must find nothing left to change."""
    names = ("listing.py", "headers.py")
    runs = [subprocess.Popen([sys.executable, str(Path(__file__).with_name(name))], text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE) for name in names]
    for name, run in zip(names, runs):
        out, err = run.communicate()
        left = [line.strip() for line in out.splitlines() if "[dry]" in line or "DIFFERENT" in line]
        if run.returncode or left:
            sys.exit(f"{name}: the draft is not the same as the files\n" + "\n".join(left) + err)
        print(f"  {name}: nothing left to change")


def open_submission(app, version_id):
    """(id of a submission that was started and not sent, or None; whether the version is in it)"""
    ours = None
    for s in get("/v1/reviewSubmissions", **{"filter[app]": app, "filter[platform]": "IOS", "limit": 50}):
        state = s["attributes"]["state"]
        if state == "COMPLETE":
            continue
        if state != "READY_FOR_REVIEW" or ours:
            sys.exit(f"another submission is {state}, look at it in App Store Connect first")
        ours = s["id"]
    if not ours:
        return None, False
    versions = [((i["relationships"].get("appStoreVersion") or {}).get("data") or {}).get("id")
                for i in get(f"/v1/reviewSubmissions/{ours}/items", include="appStoreVersion", limit=50)]
    if any(v != version_id for v in versions):
        sys.exit("a submission is open with something else in it, look at it in App Store Connect first")
    return ours, bool(versions)


def main():
    args = [a for a in sys.argv[1:] if a != "--apply"]
    if len(args) != 1 or not args[0].isdigit():
        sys.exit(__doc__)
    build, number = args[0], listing.number()
    app = get("/v1/apps", **{"filter[bundleId]": BUNDLE_ID})[0]["id"]
    found = [v for v in get(f"/v1/apps/{app}/appStoreVersions", **{"filter[platform]": "IOS", "limit": 10})
             if v["attributes"]["versionString"] == number]
    if not found or found[0]["attributes"]["appVersionState"] not in EDITABLE:
        sys.exit(f"{number}: {found[0]['attributes']['appVersionState'] if found else 'no such version'}, nothing to submit")
    version = found[0]
    print(f"version {number}, {version['attributes']['appVersionState']}, "
          f"release: {version['attributes']['releaseType']}")

    print("checks")
    build_id = the_build(app, number, build)
    pages_are_ready()
    submission, inside = open_submission(app, version["id"])
    print("  no other submission is open")

    print("submit")
    do(f"attach build {build}", "PATCH", f"/v1/appStoreVersions/{version['id']}/relationships/build",
       {"data": {"type": "builds", "id": build_id}})
    if APPLY and get(f"/v1/appStoreVersions/{version['id']}/build")["id"] != build_id:
        sys.exit("the build is not on the version, nothing submitted")
    if not submission:
        made = do("start a submission", "POST", "/v1/reviewSubmissions", {"data": {
            "type": "reviewSubmissions", "attributes": {"platform": "IOS"},
            "relationships": {"app": {"data": {"type": "apps", "id": app}}}}})
        submission = made["data"]["id"] if made else None
    if not inside:
        do(f"put version {number} in it", "POST", "/v1/reviewSubmissionItems", {"data": {
            "type": "reviewSubmissionItems", "relationships": {
                "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": submission}},
                "appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}})
    do("send it to App Review", "PATCH", f"/v1/reviewSubmissions/{submission}", {"data": {
        "type": "reviewSubmissions", "id": submission, "attributes": {"submitted": True}}})
    if not APPLY:
        return

    print("reading back")
    for _ in range(12):
        state = get(f"/v1/appStoreVersions/{version['id']}")["attributes"]["appVersionState"]
        sent = get(f"/v1/reviewSubmissions/{submission}")["attributes"]
        if state in SENT and sent["state"] in SENT:
            break
        time.sleep(5)
    print(f"  version {number}: {state}")
    print(f"  submission: {sent['state']}, sent {sent.get('submittedDate')}")
    print("  it is with App Review" if state in SENT and sent["state"] in SENT else "  NOT CONFIRMED: check App Store Connect")


if __name__ == "__main__":
    main()
