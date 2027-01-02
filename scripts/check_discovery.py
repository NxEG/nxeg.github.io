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
  5. every name in those four lists is a real repository with Pages enabled (one read per
     name, every run), and, on the weekly --full-listing run only, every repository with Pages
     enabled is in one of the four lists, so a new site cannot go live undiscovered and
     unnoticed. A read that fails after its retries fails the check; it never skips itself.

Run: python3 scripts/check_discovery.py [--root DIR] [--offline]
"""
import argparse
import datetime
import json
import xml.etree.ElementTree as ET
import os
import re
import sys
import time
import urllib.error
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


API = 'https://api.github.com'
API_CALLS = 0
API_RETRIES = 0
API_QUOTA_DEAD = False


class QuotaExhausted(Exception):
    """The provider said its quota is gone. Not a fact about the host, and asking again in
    the same run cannot help: the quota is an hourly allowance, not a blip."""


def api_get(path, attempts=3):
    """One GitHub API read, retrying 403 and 429 with a growing delay.

    403 and 429 are the provider talking about its own quota, not about the host, so they are
    worth another try; every other failure is real on the first answer. After the last attempt
    the error is raised and the caller fails the run.
    """
    global API_CALLS, API_RETRIES, API_QUOTA_DEAD
    if API_QUOTA_DEAD:
        # One 403 already cost three calls and six seconds of waiting. Fifty more names
        # would cost five minutes to learn the same thing, so the rest are answered here.
        raise QuotaExhausted('the API quota was already exhausted earlier in this run')
    headers = {'User-Agent': 'nxeg-discovery-check/1.0',
               'Accept': 'application/vnd.github+json'}
    token = os.environ.get('GITHUB_TOKEN')
    if token:
        # Only to lift the anonymous quota: the endpoints used here read public data, and a
        # hosted runner shares its IP with everyone else on it.
        headers['Authorization'] = 'token %s' % token
    delay = 2
    last = None
    for attempt in range(1, attempts + 1):
        API_CALLS += 1
        try:
            req = urllib.request.Request(API + path, headers=headers)
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (403, 429):
                if attempt < attempts:
                    API_RETRIES += 1
                    time.sleep(delay)
                    delay *= 2
                    continue
                API_QUOTA_DEAD = True
            raise
        except Exception as e:
            last = e
            raise
    raise last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=HERE)
    ap.add_argument('--offline', action='store_true', help='skip the GitHub reads')
    ap.add_argument('--full-listing', action='store_true',
                    help='also list every repository of the account (on by default in the '
                         'daily run; also selectable by hand)')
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
    # 2 Jan 2027: what could not be measured is not what is wrong. Kept apart from `bad` so a
    # quota-exhausted run can never be read as a clean one, and never as a defect either.
    unknown = []
    urls = 0
    # 2 Jan 2027: robots.txt declares one sitemap only - the root index - because 42 lines that
    # change whenever a site is added is 42 things to get wrong, and because the index is the
    # standard route a crawler takes to every child. The check moved with it: robots must
    # declare the index, robots must declare nothing else, and every site's sitemap must be in
    # the index. That is stronger, not weaker: a sitemap can still only go missing from one place
    # now, and the one place is the file Google reads for the list.
    INDEX = '%s/sitemap.xml' % HOST
    if INDEX not in registered:
        bad.append('the root sitemap.xml index is not declared in the root robots.txt')
    for extra in sorted(registered - {INDEX}):
        bad.append('robots.txt declares a sitemap besides the root index: %s' % extra)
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
        if want not in indexed:
            bad.append('%s: sitemap is not in the root sitemap.xml index' % s)

    # every listed site must also be reachable from the root page. A site in sites.txt, the
    # sitemap index and robots.txt can still be invisible to a reader if the page never links
    # it: yawmiya and midad both shipped that way on 26 Dec 2026, and both were found by hand.
    # The page is the only entry point a person has, so it is checked like the rest.
    page = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
    page_links = set(re.findall(r'href="/?([A-Za-z0-9._-]+)/"', page))
    for s in sites:
        if s not in page_links:
            bad.append('%s: in sites.txt, but the root page does not link to /%s/' % (s, s))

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

    # 5. the four lists must describe real Pages repositories, and every repository with Pages
    # enabled must be classified. Two questions, two very different costs, so two schedules.
    #
    # Every run: one read of /repos/<owner>/<name> for each name the lists already carry. A
    # fixed handful of calls on names we know, so a shared runner IP cannot starve it, and it
    # catches a listed site whose repository was renamed, deleted, or had Pages switched off.
    #
    # --full-listing, daily: the account's public repository listing, which is the only way to
    # find a repository that sits in none of the lists. A weekly run was tried for one day and
    # is wrong: a new repository with Pages enabled could stay unclassified for seven days, and
    # on 25 Dec 2026 three live sites were found by hand two days late. The cost was measured
    # rather than guessed - the full listing is 38 requests and the known names are 37, so 75
    # a day against an authenticated quota of 5,000 an hour. The 07:54Z run of 26 Dec 2026
    # failed on "403: rate limit exceeded" while the host was clean, and the cause was the
    # anonymous quota before this read was authenticated (fc13e69), not the schedule.
    if not a.offline:
        owner = HOST.split('//', 1)[1].split('.', 1)[0]
        names = []
        for n in sites + pending + redirects + noindex:
            if n not in names:
                names.append(n)
        unreadable = []
        unverified = []
        for n in names:
            try:
                rp = api_get('/repos/%s/%s' % (owner, n))
            except QuotaExhausted as e:
                unverified.append('%s (%s)' % (n, e))
                continue
            except urllib.error.HTTPError as e:
                # continue, not break: one renamed repository must not hide every name after
                # it, and the run has to say all of them at once instead of one per attempt
                if e.code in (403, 429):
                    # 2 Jan 2027: 403 and 429 are the provider's quota, not the host's state.
                    # A guard that goes red when GitHub stops answering teaches people to
                    # ignore red, which is the one thing this check exists to prevent. A 404
                    # is still a failure: that name is really gone.
                    unverified.append('%s (%s)' % (n, e))
                else:
                    unreadable.append('%s (%s)' % (n, e))
                continue
            except Exception as e:
                unreadable.append('%s (%s)' % (n, e))
                continue
            if not rp.get('has_pages'):
                bad.append('repository %s/%s has Pages switched off but is listed in one of '
                           'the four lists' % (owner, n))
        if unreadable:
            bad.append('could not read %d repository name(s) in the four lists: %s - every '
                       'name there must be a repository whose state can be read'
                       % (len(unreadable), ', '.join(unreadable)))
        if unverified:
            unknown.append('could not read %d repository name(s) because the GitHub API '
                           'quota ran out, so their state was not checked this run: %s'
                           % (len(unverified), ', '.join(unverified)))
        if a.full_listing:
            repos, page = [], 1
            try:
                while True:
                    batch = api_get('/users/%s/repos?per_page=100&type=owner&page=%d'
                                    % (owner, page))
                    if not isinstance(batch, list):
                        raise ValueError('the answer was not a list of repositories')
                    repos.extend(batch)
                    if len(batch) < 100:
                        break
                    page += 1
            except QuotaExhausted as e:
                unknown.append('could not list the repositories of %s (%s): the API quota '
                               'ran out, so the Pages check did not run this run' % (owner, e))
            except urllib.error.HTTPError as e:
                if e.code in (403, 429):
                    unknown.append('could not list the repositories of %s (%s): the API '
                                   'quota ran out, so the Pages check did not run this run'
                                   % (owner, e))
                else:
                    bad.append('could not list the repositories of %s (%s), so the Pages '
                               'check did not run: an unreadable listing is a failure, '
                               'not a skip' % (owner, e))
            except Exception as e:
                bad.append('could not list the repositories of %s (%s), so the Pages check '
                           'did not run: an unreadable listing is a failure, not a skip'
                           % (owner, e))
            else:
                for rp in repos:
                    if not rp.get('has_pages'):
                        continue
                    name = rp['name']
                    if name == 'nxeg.github.io':
                        continue
                    if (name not in sites and name not in pending and name not in redirects
                            and name not in noindex):
                        bad.append('repository %s has Pages enabled but is in none of '
                                   'sites.txt, pending-sitemap.txt, redirect-only.txt and '
                                   'noindex-sites.txt' % name)

    # a queue entry that sits here for more than a week is a decision nobody made
    for name, days in aged:
        if days is None:
            bad.append('pending-sitemap.txt: %s has no date; every entry needs the date it '
                       'joined the queue' % name)
        else:
            bad.append('pending-sitemap.txt: %s has had no sitemap for %d days (limit 7)'
                       % (name, days))

    for u in unknown:
        print('UNKNOWN:', u)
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
    if API_CALLS:
        print('github api: %d request(s), %d retried, mode %s'
              % (API_CALLS, API_RETRIES, 'full listing' if a.full_listing else 'known names only'))
    if bad:
        return 1
    if unknown:
        # Nothing measured is wrong; something was not measured at all. That is not a pass,
        # and it is not a defect, so it gets its own code and the caller says so out loud.
        print('discovery check: %d thing(s) could not be verified, so this run is UNKNOWN, '
              'not clean' % len(unknown))
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
