# Click depth from the root page, all 30 sites

Measured 26 Dec 2026 against each site's own sitemap. Universe = the URLs in that sitemap.
Click 1 = unique universe pages linked from the site root. Click 2 = also those linked from
those pages. Deeper = in the sitemap but not reachable in two clicks.

| site | pages | click 1 | click 2 | deeper | deeper % | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| qannas-dropservice | 176 | 42 | 43 | 133 | 75.6% | FAIL |
| yes999-coupons | 209 | 33 | 139 | 70 | 33.5% | FAIL |
| biksel | 3 | 0 | 1 | 2 | 66.7% | FAIL |
| landing-pages | 36 | 34 | 35 | 1 | 2.8% | FAIL |
| video-downloader | 3 | 1 | 2 | 1 | 33.3% | FAIL |
| yt-channel-plan-k7q4x | 2 | 0 | 1 | 1 | 50.0% | FAIL |
| qannas-books | 9251 | 59 | 9251 | 0 | 0.0% | OK |
| asafractions | 535 | 51 | 535 | 0 | 0.0% | OK |
| qannas-aljadeed | 161 | 160 | 161 | 0 | 0.0% | OK |
| kanz-express | 157 | 9 | 157 | 0 | 0.0% | OK |
| qarenly | 43 | 42 | 43 | 0 | 0.0% | OK |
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

**10616 pages across 30 sites; 208 of them (2.0%) are deeper than two clicks from the root.**

## The two that matter

- **qannas-dropservice: 133 of 176 deeper (75.6%).** The root links 42 category pages and
  each category links about 6 offers, so the offers sit at three clicks. There is no offer
  index: `/qannas-dropservice/offer/` answers 404.
- **yes999-coupons: 70 of 209 deeper (33.5%).** The English blog index `/yes999-coupons/en/blog/`
  answers 200 and links 241 blog URLs, but neither the root nor `/en/` links it. The whole
  English blog is orphaned from the page a reader starts on.

## What the rest look like

- biksel 2 of 3 and yt-channel-plan-k7q4x 1 of 2 are tiny sites whose privacy or licence page
  is not linked from their own root; the same shape, small enough to fix in a line.
- landing-pages 1 of 36 and video-downloader 1 of 3: one page each, worth naming but not a
  structure problem.
- qannas-books is clean at 9,251 pages: every book is two clicks from the root since the 25
  category pages were linked from the root page on 26 Dec 2026.
