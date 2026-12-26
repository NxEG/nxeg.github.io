#!/usr/bin/env python3
"""Does every lastmod in a sitemap come from the page itself?

For each site: read its sitemap, count locs and lastmods, then open the pages and look for a
date the page states about itself — JSON-LD dateModified, article:modified_time, or a <time>
element with datetime. A lastmod that no page supports is a build date wearing a modification
date's clothes, and a sitemap full of those teaches a crawler to stop trusting lastmod here.

Usage: python3 lastmod_audit.py site1 site2 ...   (writes/updates /tmp/lastmod.json)
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HOST = 'https://nxeg.github.io'
OUT = '/tmp/lastmod.json'
UA = 'Mozilla/5.0 (compatible; nxeg-lastmod-audit)'
CAP = 600          # fetch every page up to this; sample above it
SAMPLE = 200


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


def safe(url):
    try:
        return fetch(url)
    except Exception:
        return ''


def norm(u):
    p = urllib.parse.urlparse(u)
    path = urllib.parse.unquote(p.path)
    if path.endswith('/index.html'):
        path = path[:-len('index.html')]
    if len(path) > 1 and path.endswith('/'):
        path = path[:-1]
    return path or '/'


DATE_PATTERNS = [
    r'"dateModified"\s*:\s*"([0-9]{4}-[0-9]{2}-[0-9]{2})',
    r'property=["\']article:modified_time["\'][^>]*content=["\']([0-9]{4}-[0-9]{2}-[0-9]{2})',
    r'<time[^>]*datetime=["\']([0-9]{4}-[0-9]{2}-[0-9]{2})',
]


def page_date(html):
    for pat in DATE_PATTERNS:
        m = re.search(pat, html, re.I)
        if m:
            return m.group(1)
    return None


def audit(site):
    try:
        xml = fetch('%s/%s/sitemap.xml' % (HOST, site))
    except Exception as e:
        return {'site': site, 'error': str(e)}
    blocks = re.findall(r'<url>(.*?)</url>', xml, re.S)
    entries = []
    for b in blocks:
        loc = re.search(r'<loc>\s*([^<\s]+)\s*</loc>', b)
        lm = re.search(r'<lastmod>\s*([^<\s]+)\s*</lastmod>', b)
        if loc:
            entries.append((loc.group(1), lm.group(1)[:10] if lm else None))
    lastmods = [e[1] for e in entries if e[1]]
    distinct = sorted(set(lastmods))
    pages = [e[0] for e in entries]
    if len(pages) > CAP:
        step = max(1, len(pages) // SAMPLE)
        pages = pages[::step][:SAMPLE]
    with ThreadPoolExecutor(max_workers=12) as ex:
        htmls = list(ex.map(safe, pages))
    with_date = 0
    matching = 0
    for url, html in zip(pages, htmls):
        d = page_date(html)
        if d:
            with_date += 1
            lm = dict(entries).get(url)
            if lm and lm[:10] == d:
                matching += 1
    return {
        'site': site,
        'locs': len(entries),
        'lastmods': len(lastmods),
        'distinct_lastmod_dates': len(distinct),
        'newest_lastmod': distinct[-1] if distinct else None,
        'oldest_lastmod': distinct[0] if distinct else None,
        'sampled': len(pages),
        'pages_with_own_date': with_date,
        'lastmod_matches_page': matching,
    }


def main():
    data = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for s in sys.argv[1:]:
        r = audit(s)
        data[s] = r
        print(json.dumps(r, ensure_ascii=False))
    json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
