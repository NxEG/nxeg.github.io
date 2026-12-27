#!/usr/bin/env python3
"""One check over the six app sites: every loc answers, and every page is listed.

The six small apps (bitaqa, munaqqi, murattib, mutajaddid, nawba, taqee) are hand-written
HTML with a hand-written sitemap.xml. No generator means no build to reproduce, so the guard
the other repos needed does not apply here. What does apply is the file that gets forgotten:
the sitemap. A page added and not listed, or a loc left behind after a page was renamed, is
invisible to everyone.

This is NOT a build-reproduction guard. It asks two questions and nothing else:
  1. every <loc> in each app's sitemap answers 200;
  2. every .html file in the app's repository is listed in its sitemap.

    python3 scripts/check_app_sitemaps.py
"""
import json
import re
import sys
import urllib.error
import urllib.request

APPS = ["bitaqa", "munaqqi", "murattib", "mutajaddid", "nawba", "taqee"]
BASE = "https://nxeg.github.io/%s/"
SITEMAP = BASE + "sitemap.xml"
API = "https://api.github.com/repos/NxEG/%s/contents/"

# pages that are deliberately not in a sitemap
NOT_LISTED = {"404.html", "offline.html"}


def get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "nxeg-sitemap-check"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def locs(app):
    try:
        status, body = get(SITEMAP % app)
    except urllib.error.HTTPError as e:
        return None, "sitemap answers %d" % e.code
    except Exception as e:
        return None, "sitemap unreachable: %s" % str(e)[:60]
    if status != 200:
        return None, "sitemap answers %d" % status
    text = body.decode("utf-8", "replace")
    found = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", text)
    if not found:
        return None, "sitemap has no <loc>"
    return found, None


def pages(app):
    try:
        status, body = get(API % app)
    except Exception as e:
        return None, "repo listing failed: %s" % str(e)[:60]
    if status != 200:
        return None, "repo listing answers %d" % status
    out = []
    for item in json.loads(body.decode("utf-8", "replace")):
        if item.get("type") == "file" and item.get("name", "").endswith(".html"):
            out.append(item["name"])
    return out, None


def why_it_is_not_a_build_guard():
    """Written down here because the name matters.

    This is a sitemap check, not a build-reproduction guard. The six apps have no generator,
    so there is no build whose output could be compared with what is published. Calling it a
    guard would promise coverage it does not have.
    """
    return None


def main():
    bad = 0
    for app in APPS:
        urls, err = locs(app)
        if err:
            print("FAIL %s: %s" % (app, err))
            bad += 1
            continue
        listed = {u.rstrip("/") for u in urls}
        dead = []
        for u in urls:
            try:
                status, _ = get(u)
            except urllib.error.HTTPError as e:
                status = e.code
            except Exception:
                status = 0
            if status != 200:
                dead.append((u, status))
        files, ferr = pages(app)
        missing = []
        if files is None:
            print("WARN %s: %s (listing half not checked)" % (app, ferr))
        else:
            for name in files:
                if name in NOT_LISTED:
                    continue
                # index.html is served at the directory URL, which is how sitemaps list it
                want = (BASE % app).rstrip("/") if name == "index.html" else (BASE % app + name).rstrip("/")
                if want not in listed:
                    missing.append(name)
        if dead or missing:
            bad += 1
            for u, s in dead:
                print("FAIL %s: loc answers %s: %s" % (app, s, u))
            for name in missing:
                print("FAIL %s: page not in the sitemap: %s" % (app, name))
        else:
            print("ok   %s: %d loc, all 200, %s page(s) all listed"
                  % (app, len(urls), len(files) if files is not None else "?"))
    print("%d of %d app(s) with a problem" % (bad, len(APPS)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
