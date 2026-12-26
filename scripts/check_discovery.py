#!/usr/bin/env python3
"""Every live site under nxeg.github.io must be discoverable, and only from its own path.

Why this exists (24 Dec 2026): robots.txt is read at the host root only, so a robots.txt
inside /yes999-coupons/ is ignored by every crawler. The one file that matters is
https://nxeg.github.io/robots.txt, and it listed 4 sitemaps out of 6 that were live:
qannas-books (6,673 URLs, the largest thing on the host), landing-pages and qarenly were
reachable only if a crawler guessed them. qarenly's own sitemap made it worse: its 43 locs
were relative ("/p/x.html"), which points at the host root, outside its own folder, and a
sitemap that lists URLs outside its path is rejected whole.

What it checks, in order:
  1. every folder in sites.txt serves a page and a sitemap.xml that parses;
  2. every loc in that sitemap is an absolute URL under its own folder - one outside and
     the file is rejected as a whole;
  3. every sitemap in sites.txt is registered in the root robots.txt AND in the root
     sitemap.xml index, and every registration answers 200;
  4. no registration points at a sitemap that is not in sites.txt (a dead entry);
  5. every repository with Pages enabled is in one of sites.txt, pending-sitemap.txt,
     redirect-only.txt and noindex-sites.txt, so a new site cannot go live undiscovered and
     unnoticed. The listing is public and needs no token; if it cannot be read, the check
     fails instead of skipping itself.

Run: python3 scripts/check_discovery.py [--root DIR] [--offline]
"""
import argparse
import datetime
import json
import xml.etree.ElementTree as ET
import os
import re
import sys
import urllib.request

HOST = 'https://nxeg.github.io'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get(url, timeout=40):
    req = urllib.request.Request(url, headers={'User-Agent': 'nxeg-discovery-check/1.0'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode('utf-8', 'replace')


def lines(path):
    if not os.path.exists(path):
        return []
    out = []
    for ln in open(path, encoding='utf-8'):
        ln = ln.split('#', 1)[0].strip()
        if ln:
            out.append(ln)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=HERE)
    ap.add_argument('--offline', action='store_true', help='skip the GitHub Pages listing')
    a = ap.parse_args()
    root = a.root

    sites = lines(os.path.join(root, 'sites.txt'))
    raw_pending = lines(os.path.join(root, 'pending-sitemap.txt'))
    redirects = lines(os.path.join(root, 'redirect-only.txt'))
    noindex = lines(os.path.join(root, 'noindex-sites.txt'))
    # pending entries carry the date they joined the queue, so the queue can age
    pending, aged = [], []
    today = datetime.date.today()
    for ln in raw_pending:
        parts = ln.split()
        name = parts[0]
        pending.append(name)
        try:
            added = datetime.date.fromisoformat(parts[1])
        except (IndexError, ValueError):
            aged.append((name, None))
            continue
        if (today - added).days > 7:
            aged.append((name, (today - added).days))
    robots = open(os.path.join(root, 'robots.txt'), encoding='utf-8').read()
    index = open(os.path.join(root, 'sitemap.xml'), encoding='utf-8').read()
    registered = set(re.findall(r'^Sitemap:\s*(\S+)\s*$', robots, re.M))
    indexed = set(re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', index))

    bad = []
    urls = 0
    for s in sites:
        base = '%s/%s/' % (HOST, s)
        want = base + 'sitemap.xml'
        try:
            code, html = get(base)
            if code != 200:
                bad.append('%s: the site itself answers %s' % (s, code))
        except Exception as e:
            bad.append('%s: the site itself is not reachable (%s)' % (s, e))
        try:
            code, xml = get(want)
        except Exception as e:
            bad.append('%s: sitemap is not reachable (%s)' % (s, e))
            continue
        if code != 200:
            bad.append('%s: sitemap answers %s' % (s, code))
            continue
        if '<urlset' not in xml and '<sitemapindex' not in xml:
            bad.append('%s: sitemap.xml is not a sitemap' % s)
            continue
        locs = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', xml)
        if not locs:
            bad.append('%s: sitemap lists no URLs' % s)
        urls += len(locs)
        for l in locs:
            if not l.startswith('http'):
                bad.append('%s: loc is not absolute: %s' % (s, l))
            elif not (l.startswith(base) or l.rstrip('/') == base.rstrip('/')):
                bad.append('%s: loc is outside this folder: %s' % (s, l))
        if want not in registered:
            bad.append('%s: sitemap is not in the root robots.txt' % s)
        if want not in indexed:
            bad.append('%s: sitemap is not in the root sitemap.xml index' % s)

    # every registration must point at a sitemap we know about, answer 200 and be XML.
    # A declared entry that 404s is worse than a missing one: Search Console records it as
    # "couldn't fetch" for as long as it stays. munaqqi was declared while its file was gone
    # (24 Dec 2026), and this is the check that has to catch that shape.
    known = ({'%s/%s/sitemap.xml' % (HOST, s) for s in sites}
             | {'%s/sitemap.xml' % HOST, '%s/sitemap-root.xml' % HOST})

    def xml_ok(url, what):
        try:
            code, body = get(url)
        except Exception as e:
            bad.append('%s is not reachable: %s (%s)' % (what, url, e))
            return None
        if code != 200:
            bad.append('%s answers %s: %s' % (what, code, url))
            return None
        try:
            return ET.fromstring(body.encode('utf-8'))
        except ET.ParseError as e:
            bad.append('%s is not valid XML: %s (%s)' % (what, url, e))
            return None

    for u in sorted(registered | indexed):
        if u not in known:
            bad.append('registered but not in sites.txt: %s' % u)
        else:
            xml_ok(u, 'registered sitemap')

    # the index itself, and the root urlset it points at: the two files no other loop reads
    root = xml_ok('%s/sitemap.xml' % HOST, 'the root index')
    if root is not None:
        for loc in [e.text.strip() for e in root.iter() if e.tag.endswith('loc') and e.text]:
            if loc not in known:
                bad.append('the root index names an unknown sitemap: %s' % loc)
    root_pages = xml_ok('%s/sitemap-root.xml' % HOST, 'the root urlset')
    if root_pages is not None:
        for loc in [e.text.strip() for e in root_pages.iter() if e.tag.endswith('loc') and e.text]:
            try:
                code, _ = get(loc)
            except Exception as e:
                bad.append('root page is not reachable: %s (%s)' % (loc, e))
                continue
            if code != 200:
                bad.append('root page answers %s: %s' % (code, loc))

    # 5. every repository with Pages enabled must be accounted for somewhere. The listing is
    # public: /users/<owner>/repos needs no token and carries has_pages. This used to call
    # /user/repos, which the Actions installation token cannot read; the except branch then
    # printed a note and carried on, so the run stayed green while four repositories with
    # Pages enabled sat in none of the lists (As-A-Fraction, murattib, nawba, taqee, 26 Dec
    # 2026). A check that skips itself and reports success is worse than no check at all, so
    # a listing that cannot be read is now a failure.
    if not a.offline:
        owner = HOST.split('//', 1)[1].split('.', 1)[0]
        # The listing itself is public and needs no permission, but an unauthenticated caller
        # shares GitHub's 60-requests-an-hour quota per IP and a hosted runner's IP is shared
        # with everyone else on it: the first version of this fix was refused on the first
        # run with "403: rate limit exceeded". GITHUB_TOKEN is used only to lift that quota -
        # the endpoint still returns the public repositories of the account, with has_pages.
        headers = {'User-Agent': 'nxeg-discovery-check/1.0'}
        token = os.environ.get('GITHUB_TOKEN')
        if token:
            headers['Authorization'] = 'token %s' % token
        repos, page, listing_error = [], 1, None
        while True:
            url = ('https://api.github.com/users/%s/repos?per_page=100&type=owner&page=%d'
                   % (owner, page))
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=40) as r:
                    batch = json.load(r)
            except Exception as e:
                listing_error = e
                break
            if not isinstance(batch, list):
                listing_error = 'the answer was not a list of repositories'
                break
            repos.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        if listing_error is not None:
            bad.append('could not list the repositories of %s (%s), so the Pages check did '
                       'not run: an unreadable listing is a failure, not a skip'
                       % (owner, listing_error))
        else:
            for rp in repos:
                if not rp.get('has_pages'):
                    continue
                name = rp['name']
                if name == 'nxeg.github.io':
                    continue
                if (name not in sites and name not in pending and name not in redirects
                        and name not in noindex):
                    bad.append('repository %s has Pages enabled but is in none of sites.txt, '
                               'pending-sitemap.txt, redirect-only.txt and noindex-sites.txt'
                               % name)

    # a queue entry that sits here for more than a week is a decision nobody made
    for name, days in aged:
        if days is None:
            bad.append('pending-sitemap.txt: %s has no date; every entry needs the date it '
                       'joined the queue' % name)
        else:
            bad.append('pending-sitemap.txt: %s has had no sitemap for %d days (limit 7)'
                       % (name, days))

    for b in bad:
        print('FAIL:', b)
    print('discovery check: %d site(s) with a sitemap, %d URL(s) discoverable, '
          '%d sitemap(s) registered, %d problem(s)'
          % (len(sites), urls, len(registered), len(bad)))
    if noindex:
        print('kept out of every sitemap on purpose (%d): %s' % (len(noindex), ', '.join(noindex)))
    if redirects:
        print('redirect-only repositories, no sitemap expected (%d): %s' % (len(redirects), ', '.join(redirects)))
    if pending:
        print('live with no sitemap yet (%d): %s' % (len(pending), ', '.join(pending)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
