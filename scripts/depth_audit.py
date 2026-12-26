#!/usr/bin/env python3
"""Click depth from each site's root page, measured against its own sitemap.

Universe = the URLs in the site's sitemap.xml. From the site root we follow internal
links one click (depth 1) and then one more (depth 2). Everything in the universe that
is not reached by then counts as deeper than two clicks.

Usage: python3 depth_audit.py site1 site2 ...
Writes/updates /tmp/depth.json keyed by site.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HOST = 'https://nxeg.github.io'
OUT = '/tmp/depth_new.json'
UA = 'Mozilla/5.0 (compatible; nxeg-depth-audit)'


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


def norm(u, base=None):
    u = urllib.parse.urljoin(base or HOST + '/', u)
    p = urllib.parse.urlparse(u)
    if p.netloc != 'nxeg.github.io':
        return None
    path = urllib.parse.unquote(p.path)
    if path.endswith('/index.html'):
        path = path[:-len('index.html')]
    if len(path) > 1 and path.endswith('/'):
        path = path[:-1]
    return path or '/'


def links_of(html, base):
    out = set()
    for h in re.findall(r'href="([^"#]+)', html):
        if h.startswith(('mailto:', 'javascript:', 'tel:')):
            continue
        n = norm(h, base)
        if n:
            out.add(n)
    return out


def safe_fetch(url):
    try:
        return fetch(url)
    except Exception:
        return ''


def audit(site):
    root = '%s/%s/' % (HOST, site)
    try:
        xml = fetch(root + 'sitemap.xml')
    except Exception as e:
        return {'site': site, 'error': 'sitemap: %s' % e}
    locs = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', xml)
    universe = {norm(l) for l in locs}
    universe.discard(None)
    try:
        d1 = links_of(fetch(root), root)
    except Exception as e:
        return {'site': site, 'error': 'root: %s' % e}
    inside = lambda p: p == '/' + site or p.startswith('/' + site + '/')
    d1 = {p for p in d1 if inside(p)}
    pages = sorted(d1)
    fetched = 0
    d2 = set()
    # Each page resolves its own relative links: a category page at /cat/video/ linking
    # ../../offer/x/ points at /offer/x/ relative to ITSELF, not to the site root. Resolving
    # every page against the root put those targets outside the folder and dropped them,
    # which is how 133 linked offers were once counted as unreachable.
    with ThreadPoolExecutor(max_workers=8) as ex:
        for path, html in zip(pages, ex.map(lambda p: safe_fetch(HOST + p), pages)):
            fetched += 1
            if not html:
                continue
            page_url = HOST + path + ('/' if '.' not in path.split('/')[-1] else '')
            d2 |= {q for q in links_of(html, page_url) if inside(q)}
    d2 -= d1
    d0 = {'/' + site}
    d1 -= d0
    at1 = len(universe & d1)
    at2 = len(universe & (d0 | d1 | d2))
    deeper = len(universe) - at2
    return {
        'site': site,
        'pages': len(universe),
        'click1': at1,
        'click2': at2,
        'deeper': deeper,
        'deeper_pct': round(100.0 * deeper / len(universe), 1) if universe else None,
        'depth1_fetched': fetched,
    }


def main():
    data = {}
    if os.path.exists(OUT):
        data = json.load(open(OUT))
    for s in sys.argv[1:]:
        r = audit(s)
        data[s] = r
        print(json.dumps(r, ensure_ascii=False))
    json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
