# Click depth from the root page, all 30 sites

Measured 26 Dec 2026, second run. Universe = the URLs in each site's own sitemap. The root is
depth 0; a page it links directly is depth 1; a page linked from one of those is depth 2.
Deeper = in the sitemap and not reachable in two clicks.

**First run was wrong and said so loudly: 208 pages deeper (2.0%).** Every page resolved its
relative links against the site root instead of against itself, so a category page linking
`../../offer/x/` was read as pointing outside the folder and dropped. `qannas-dropservice`
looked like 133 unreachable offers; it has none. The resolver now joins each href with the
page URL it was found on, proved on `../../x`, `./x`, `/abs/x`, `//host/x`, `#anchor` and
`?q=1` before any number was published.

| site | pages | click 1 | click 2 | deeper | deeper % | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| video-downloader | 3 | 1 | 2 | 1 | 33.3% | FAIL |
| yt-channel-plan-k7q4x | 2 | 0 | 1 | 1 | 50.0% | FAIL |
| qannas-books | 9251 | 59 | 9251 | 0 | 0.0% | OK |
| asafractions | 535 | 51 | 535 | 0 | 0.0% | OK |
| yes999-coupons | 209 | 34 | 209 | 0 | 0.0% | OK |
| qannas-dropservice | 177 | 43 | 177 | 0 | 0.0% | OK |
| qannas-aljadeed | 161 | 160 | 161 | 0 | 0.0% | OK |
| kanz-express | 157 | 9 | 157 | 0 | 0.0% | OK |
| qarenly | 43 | 42 | 43 | 0 | 0.0% | OK |
| landing-pages | 35 | 34 | 35 | 0 | 0.0% | OK |
| biksel | 3 | 2 | 3 | 0 | 0.0% | OK |
| moadalat | 3 | 2 | 3 | 0 | 0.0% | OK |
| bitaqa | 3 | 2 | 3 | 0 | 0.0% | OK |
| jalsa | 3 | 2 | 3 | 0 | 0.0% | OK |
| midad | 3 | 2 | 3 | 0 | 0.0% | OK |
| riy | 3 | 2 | 3 | 0 | 0.0% | OK |
| taqee | 3 | 1 | 3 | 0 | 0.0% | OK |
| miftah | 2 | 1 | 2 | 0 | 0.0% | OK |
| animal-signals | 2 | 1 | 2 | 0 | 0.0% | OK |
| munaqqi | 2 | 1 | 2 | 0 | 0.0% | OK |
| murattib | 2 | 1 | 2 | 0 | 0.0% | OK |
| mutajaddid | 2 | 1 | 2 | 0 | 0.0% | OK |
| nawba | 2 | 1 | 2 | 0 | 0.0% | OK |
| sijil | 2 | 1 | 2 | 0 | 0.0% | OK |
| taebia | 2 | 1 | 2 | 0 | 0.0% | OK |
| yawmiya | 2 | 1 | 2 | 0 | 0.0% | OK |
| jobs-daily | 1 | 0 | 1 | 0 | 0.0% | OK |
| carrefour-basket-d4m7 | 1 | 0 | 1 | 0 | 0.0% | OK |
| monthly-food-basket | 1 | 0 | 1 | 0 | 0.0% | OK |
| tafshan | 1 | 0 | 1 | 0 | 0.0% | OK |

**10616 pages across 30 sites; 2 deeper than two clicks (0.0%).**

## The two that are real

- **video-downloader: `/video-downloader/extension/popup.html`.** An extension popup is not a
  page a reader opens. The fix is to take it out of the sitemap, not to link it.
- **yt-channel-plan-k7q4x: `/yt-channel-plan-k7q4x/names/`.** The site root carries no hrefs at
  all. This site is a working document (channel names, publishing plan) and is being deindexed
  rather than linked: out of the sitemap index, out of robots.txt, into noindex-sites.txt.

## What this means

The structure was sound from the start: 10,614 pages, 2 deeper than two clicks, and both are
pages that should not be in a sitemap at all. The measurement was the defect, not the sites.
