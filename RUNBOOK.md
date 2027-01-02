# RUNBOOK: discoverability of nxeg.github.io

Last updated 26 Dec 2026. This is a living document: a new guard adds a line here.

Everything under this host shares one root. A crawler reads exactly one `robots.txt`,
`https://nxeg.github.io/robots.txt`; a `robots.txt` inside a site folder is ignored. The root
`sitemap.xml` is a sitemap index and is the only place a crawler learns that a site's sitemap
exists. A sitemap whose `loc` points outside its own folder is rejected whole.

`scripts/check_discovery.py` is the guard for all of that. It runs from
`.github/workflows/discovery.yml` on any push that touches `robots.txt`, `sitemap.xml`,
`sites.txt`, `pending-sitemap.txt`, `redirect-only.txt`, `scripts/check_discovery.py` or the
workflow itself, and once a day at 05:20 UTC. Run it by hand with
`python3 scripts/check_discovery.py` (add `--offline` to skip the GitHub reads, or
`--full-listing` to ask the weekly question by hand).

## The eight checks, and the failure each one reports

1. **Every folder in `sites.txt` serves a page, and a `sitemap.xml` that parses.**
   Catches: `the site itself answers N`, `sitemap answers N`, `sitemap.xml is not a sitemap`.
2. **Every `loc` in that sitemap is absolute and under its own folder.**
   Catches: `loc is not absolute`, `loc is outside this folder`. One loc outside and the whole
   file is rejected by the crawler, which is why this is a hard failure and not a warning.
3. **Every sitemap in `sites.txt` is registered in the root `sitemap.xml` index, and the index
   is the only sitemap the root `robots.txt` declares.** Catches: `sitemap is not in the root
   sitemap.xml index`, `the root sitemap.xml index is not declared in the root robots.txt`, and
   `robots.txt declares a sitemap besides the root index`. Changed 2 Jan 2027: `robots.txt` was
   cut from 42 `Sitemap` lines to one, because it changed 8 times in the 7 days to 31 Dec 2026
   and Search Console was still reading a version from 26-27 Dec.
4. **Every site in `sites.txt` is linked from the root page.**
   Catches: `in sites.txt, but the root page does not link to /<name>/`. A site can be live, in
   the sitemap index and in `robots.txt`, and still be invisible to a person reading the page,
   because the page is the only entry point a reader has. `yawmiya` and `midad` both shipped
   that way on 26 Dec 2026, and both were found by hand.
5. **Every registration points at a sitemap that answers 200 and parses as XML.**
   Catches: `registered sitemap answers N`, `registered sitemap is not valid XML`, and
   `registered but not in sites.txt` for a dead entry. A declared sitemap that 404s is worse
   than a missing one: Search Console records "couldn't fetch" for as long as it stays.
6. **The root index and the root urlset themselves** - the two files no other loop reads.
   Catches: `the root index names an unknown sitemap`, `the root urlset answers N`,
   `root page answers N`, and an index that is not valid XML.
7. **The four lists describe real Pages repositories, and nothing with Pages is missing from
   them.** Two questions with very different costs, so two schedules:
   - every run, one read of `/repos/<owner>/<name>` for each name the lists carry. Catches
     `could not read the repository <owner>/<name>` and `repository <owner>/<name> has Pages
     switched off but is listed in one of the four lists`.
   - on the weekly `--full-listing` run only, the account's public repository listing. Catches
     `repository X has Pages enabled but is in none of ...` and `could not list the
     repositories of <owner> ... an unreadable listing is a failure, not a skip`.

   Reads that answer 403 or 429 are retried three times with a growing delay, because those
   two codes are the provider talking about its own quota. After the third attempt the run
   fails. The summary reports how many API requests the run actually made.
8. **A `pending-sitemap.txt` entry older than 7 days fails.**
   Catches: `has had no sitemap for N days (limit 7)`, and an entry with no date. A queue that
   never moves is a graveyard.

## Six rules that came out of the work on 26 Dec 2026

1. **A check that measures a copy other than the copy being published is not evidence.**
   The check runs against the artefact that reaches the crawler, not against the source and not
   against an earlier copy of it.
2. **A guard that skips itself reads green.** Any failure to read a check's input fails the run;
   it does not print a `note:` and carry on. The Pages check had done exactly that since it was
   written: the Actions token cannot read `/user/repos`, so it skipped, and four repositories
   with Pages enabled sat unclassified while every run reported success.
3. **Proof is computed on the state before the push, not after it.** The same old input run
   against a host that has already moved reports failures the push itself created.
4. **The file publishes first, then it gets registered.** Registering a sitemap before it is
   live turns the guard red for nothing.
5. **A gate that fails on the provider's quota is not a gate.** The fix is to stop the quota
   from being scarce, not to ask the question less often: authenticate the read, retry 403 and
   429 with a growing delay, and know the cost by measurement instead of fear. Measured on
   26 Dec 2026: 37 requests for the known names plus 1 for the listing, against an
   authenticated quota of 5,000 an hour. A weekly listing was tried for one day and retired:
   it leaves a new repository with Pages enabled unclassified for up to seven days, and on
   25 Dec 2026 three live sites were found by hand, two days late.

   **الفحص الكامل يومى — نافذة تغطية ٢٤ ساعة مش ٧ أيام.**

   A name that cannot be read is reported with every other unreadable name in one failure, and
   the run carries on through the rest: one renamed repository used to hide every name after it.
6. **One declaration point, and it is frozen between changes.** From 2 Jan 2027 the root
   `robots.txt` declares exactly one sitemap, the index, and nothing else; a new site is added
   to `sitemap.xml` only. The list is frozen for 14 days after a change: Google re-reads
   `robots.txt` on its own schedule, and a file edited every day is a file read in whatever
   state the crawler happened to arrive in. Measured on 2 Jan 2027: 8 edits in 7 days, and the
   sitemap list in Search Console still showed a 26-27 Dec version with 28 rows and no read.

## State on 26 Dec 2026

27 sites, 10,522 URLs across their sitemaps, 28 registered sitemaps (the 27 below plus the root
`sitemap.xml`; the index also carries `sitemap-root.xml`, which holds the host root and the
privacy page). The check reports 0 problems.

| site | URLs in its sitemap |
| --- | ---: |
| `qannas-books` | 9195 |
| `asafractions` | 535 |
| `yes999-coupons` | 201 |
| `qannas-dropservice` | 167 |
| `qannas-aljadeed` | 161 |
| `kanz-express` | 144 |
| `qarenly` | 43 |
| `landing-pages` | 36 |
| `bitaqa` | 3 |
| `jalsa` | 3 |
| `moadalat` | 3 |
| `riy` | 3 |
| `taqee` | 3 |
| `video-downloader` | 3 |
| `animal-signals` | 2 |
| `miftah` | 2 |
| `munaqqi` | 2 |
| `murattib` | 2 |
| `mutajaddid` | 2 |
| `nawba` | 2 |
| `sijil` | 2 |
| `taebia` | 2 |
| `yt-channel-plan-k7q4x` | 2 |
| `carrefour-basket-d4m7` | 1 |
| `jobs-daily` | 1 |
| `monthly-food-basket` | 1 |
| `tafshan` | 1 |

Not in any sitemap, on purpose: `nxeg-publish-test`, `qatretasal-backlinks`, `channels-index`,
`crystal-requests-q8w3m`, `github-map-k9w3m`, `masar-index-x7k2q`, `seocraft-leads-x7k2q`
(each serves a `noindex` page). Redirect-only repositories with no pages of their own:
`Prayer-times`, `SeoCraft`, `As-A-Fraction`.

## `robots.txt` is read at the host root, and nowhere else

**`robots.txt` بيتقرا من جذر المضيف بس (`https://nxeg.github.io/robots.txt`). أى `robots.txt` جوه مجلد موقع (`nxeg.github.io/<site>/robots.txt`) بيتجاهله جوجل تمامًا. متكتبش فيه `Disallow` وتحسب إنه بيمنع — استخدم `noindex` فى الصفحة نفسها.**

Checked 26 Dec 2026: 14 of the 29 listed sites carry a `robots.txt` inside their own folder
(asafractions, biksel, kanz-express, landing-pages, midad, murattib, nawba, qannas-aljadeed,
qannas-books, qannas-dropservice, qarenly, taqee, yawmiya, yes999-coupons). All of them have
zero `Disallow` lines today, so nothing is broken — but a `Disallow` written into one of them
would block nothing while looking like it blocks. The host root file is the only one a crawler
reads: on the same day it answered 200 with zero `Disallow` lines and 30 `Sitemap` lines.

The same rule cuts the other way for deindexing: a `Disallow` on a page you want out of the
results stops the crawler reading its `noindex`, and the page stays indexed.

## Adding or retiring a site

- A site with real pages gets a `sitemap.xml`, then a line in `sites.txt`, then a block in the
  root `sitemap.xml`. In that order. **Never a line in the root `robots.txt`** - since 2 Jan
  2027 it declares the index and nothing else, and `check_discovery.py` fails on a second
  `Sitemap` line.
- **A new app on `nxeg.github.io` is not "published" until the root page links it.** The page
  is the only entry point a reader has: a site can be live, in the sitemap index and in
  `robots.txt` and still be reachable from nowhere. `yawmiya`, `midad` and `biksel` all
  shipped that way on 26 Dec 2026, and each was found by hand rather than by a check. Check 4
  now fails a name in `sites.txt` that the page does not link, so the order is: page link,
  `sitemap.xml`, `sites.txt`, root `robots.txt`, then the discovery run is green.
- A site that is live but has no sitemap yet goes to `pending-sitemap.txt` with the date it
  joined the queue, and it must leave that queue within 7 days or the run fails.
- A page or a repository that must not be indexed goes to `noindex-sites.txt` with its reason,
  or to `redirect-only.txt` when it serves nothing of its own.
- No URL that is already indexed is removed without the owner's decision.
