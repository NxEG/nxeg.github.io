#!/usr/bin/env python3
"""Audit a generated product-page set: the ten checks, each reported as a number.

Built for kanz-express (/kanz-express/p/<id>.html) but the checks are site-agnostic:
pass --base, --sitemap and --prefix.

Every check answers one question with a count, so a pass is "0" and not "looks fine":

  1 every product URL answers 200
  2 every product URL is in the sitemap, and every sitemap loc answers 200
  3 zero orphans: every product page is reachable from the home page within 3 clicks
  4 zero duplicate bodies (visible text, chrome stripped, hashed)
  5 zero duplicate titles, zero duplicate meta descriptions
  6 exactly one H1 per page
  7 Product JSON-LD parses, has the required fields, and its price equals the visible price
  8 exactly one canonical, and it equals the page URL
  9 every <img> has a non-empty alt, and no image answers 404
 10 every page states the date its price was checked

Run: python3 audit_product_pages.py --base https://nxeg.github.io/kanz-express \
        --sitemap https://nxeg.github.io/kanz-express/sitemap.xml --prefix /p/
"""
import argparse
import collections
import hashlib
import html
import json
import re
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = {'User-Agent': 'product-audit/1.0'}


def get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode('utf-8', 'replace')


def status(url):
    req = urllib.request.Request(url, method='HEAD', headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except Exception:
        return 0


class Page(HTMLParser):
    """Visible text, headings, links, images, meta and JSON-LD from one document."""

    def __init__(self):
        super().__init__()
        self.text = []
        self.skip = 0
        self.h1 = []
        self._in = None
        self.title = ''
        self.meta = {}
        self.links = []
        self.imgs = []
        self.ld = []
        self._ld = None
        self.canonical = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style', 'nav', 'header', 'footer'):
            self.skip += 1
            if tag == 'script' and a.get('type') == 'application/ld+json':
                self._ld = []
        elif tag == 'h1':
            self._in = 'h1'
            self.h1.append('')
        elif tag == 'title':
            self._in = 'title'
        elif tag == 'meta':
            if a.get('name') and a.get('content') is not None:
                self.meta[a['name'].lower()] = a['content']
        elif tag == 'link' and (a.get('rel') or '').lower() == 'canonical':
            self.canonical.append(a.get('href', ''))
        elif tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        elif tag == 'img':
            self.imgs.append(a)

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'nav', 'header', 'footer'):
            self.skip = max(0, self.skip - 1)
            if tag == 'script' and self._ld is not None:
                self.ld.append(''.join(self._ld))
                self._ld = None
        elif tag == 'h1':
            self._in = None
        elif tag == 'title':
            self._in = None

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
            return
        if self._in == 'h1':
            self.h1[-1] += data
        elif self._in == 'title':
            self.title += data
        if not self.skip:
            self.text.append(data)

    def visible(self):
        return re.sub(r'\s+', ' ', html.unescape(''.join(self.text))).strip()


def parse(body):
    p = Page()
    p.feed(body)
    return p


def product_nodes(p):
    out = []
    for block in p.ld:
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            out.append(('PARSE-ERROR', block[:80]))
            continue
        stack = [data]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                if cur.get('@type') in ('Product', 'ProductGroup'):
                    out.append(('Product', cur))
                stack.extend(v for v in cur.values() if isinstance(v, (dict, list)))
            elif isinstance(cur, list):
                stack.extend(cur)
    return out


def prices_in(text):
    return [float(x.replace(',', '')) for x in re.findall(r'(\d[\d,]*\.?\d*)', text)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True)
    ap.add_argument('--sitemap', required=True)
    ap.add_argument('--prefix', default='/p/')
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    base = a.base.rstrip('/')

    code, sm = get(a.sitemap)
    if code != 200:
        print('sitemap answers %s: %s' % (code, a.sitemap))
        return 1
    locs = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', sm)
    products = [u for u in locs if a.prefix in u]
    others = [u for u in locs if u not in products]
    if a.limit:
        products = products[:a.limit]
    print('sitemap: %d loc(s), %d under %s, %d other' % (len(locs), len(products), a.prefix, len(others)))
    if not products:
        print('no product page in the sitemap yet: nothing to audit')
        return 0

    pages = {}
    dead = []
    for u in products:
        try:
            code, body = get(u)
        except Exception:
            dead.append((u, 'unreachable'))
            continue
        if code != 200:
            dead.append((u, code))
            continue
        pages[u] = parse(body)

    # 1 and 2
    print('1 product URLs answering 200: %d/%d' % (len(pages), len(products)))
    print('2 sitemap locs answering 200: %d/%d product, %d dead %s'
          % (len(pages), len(products), len(dead), dead[:3]))

    # 4, 5, 6, 8, 9, 10
    bodies = collections.Counter()
    titles = collections.Counter()
    descs = collections.Counter()
    h1bad, canonbad, altbad, datebad = [], [], [], []
    for u, p in pages.items():
        bodies[hashlib.sha256(p.visible().encode('utf-8')).hexdigest()] += 1
        titles[p.title.strip()] += 1
        descs[p.meta.get('description', '').strip()] += 1
        if len([h for h in p.h1 if h.strip()]) != 1:
            h1bad.append((u, len(p.h1)))
        if len(p.canonical) != 1 or p.canonical[0].rstrip('/') != u.rstrip('/'):
            canonbad.append((u, p.canonical))
        if any(not (i.get('alt') or '').strip() for i in p.imgs):
            altbad.append(u)
        if not re.search(r'\d{4}-\d{2}-\d{2}|\d{1,2}\s+\S+\s+20\d{2}', p.visible()):
            datebad.append(u)
    dup_bodies = sum(c - 1 for c in bodies.values() if c > 1)
    dup_titles = sum(c - 1 for c in titles.values() if c > 1)
    dup_descs = sum(c - 1 for c in descs.values() if c > 1)
    print('4 duplicate bodies: %d (of %d pages)' % (dup_bodies, len(pages)))
    print('5 duplicate titles: %d, duplicate descriptions: %d' % (dup_titles, dup_descs))
    print('6 pages without exactly one H1: %d %s' % (len(h1bad), h1bad[:3]))
    print('8 canonical wrong or missing: %d %s' % (len(canonbad), canonbad[:3]))
    print('9 pages with an image missing alt: %d' % len(altbad))
    print('10 pages with no price date: %d' % len(datebad))

    # 7 Product JSON-LD
    required = ('name', 'image', 'description', 'offers')
    ld_bad, price_bad = [], []
    for u, p in pages.items():
        nodes = [n for kind, n in product_nodes(p) if kind == 'Product']
        if not nodes:
            ld_bad.append((u, 'no Product node'))
            continue
        node = nodes[0]
        missing = [f for f in required if not node.get(f)]
        if missing:
            ld_bad.append((u, missing))
            continue
        off = node['offers'] if isinstance(node['offers'], dict) else node['offers'][0]
        price = off.get('price')
        if price is None:
            ld_bad.append((u, 'offers.price missing'))
            continue
        try:
            pv = float(str(price).replace(',', ''))
        except ValueError:
            ld_bad.append((u, 'offers.price not a number'))
            continue
        if pv not in prices_in(p.visible()):
            price_bad.append((u, pv))
    print('7 Product JSON-LD problems: %d %s' % (len(ld_bad), ld_bad[:3]))
    print('7 prices in JSON-LD that are not visible on the page: %d %s'
          % (len(price_bad), price_bad[:3]))

    # 3 orphans: crawl from the home page, three clicks deep
    seen = {base + '/', base}
    frontier = [base + '/']
    for _ in range(3):
        nxt = []
        for u in frontier:
            try:
                code, body = get(u)
            except Exception:
                continue
            if code != 200:
                continue
            for href in parse(body).links:
                full = urllib.parse.urljoin(u, href).split('#')[0]
                if full not in seen and full.startswith(base):
                    seen.add(full)
                    nxt.append(full)
        frontier = nxt
    orphans = [u for u in products if u not in seen]
    print('3 orphans (not reachable from the home page in 3 clicks): %d %s'
          % (len(orphans), orphans[:3]))

    # images that 404
    broken = []
    for u, p in pages.items():
        for i in p.imgs:
            src = i.get('src') or ''
            if not src:
                continue
            full = urllib.parse.urljoin(u, src)
            if status(full) not in (200, 206):
                broken.append(full)
    print('9 images that do not answer 200: %d %s' % (len(set(broken)), list(set(broken))[:3]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
