# lastmod: does the page support it?

Measured 26 Dec 2026 on all 30 sites. For each sitemap: how many locs, how many carry a
`lastmod`, how many distinct dates those lastmods use, and whether the page itself states a
date (JSON-LD `dateModified`, `article:modified_time`, or `<time datetime>`). A single
`lastmod` date across every page of a site, with no page stating a date, is a build date.

| site | locs | lastmod | distinct dates | pages checked | pages with their own date | lastmod matches | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| qannas-books | 9251 | 9251 | 1 | 200 | 0 | 0 | BUILD DATE |
| asafractions | 535 | 535 | 7 | 535 | 535 | 535 | backed by the page |
| yes999-coupons | 209 | 209 | 23 | 209 | 209 | 209 | backed by the page |
| qannas-dropservice | 177 | 177 | 1 | 177 | 0 | 0 | BUILD DATE |
| qannas-aljadeed | 161 | 161 | 25 | 161 | 137 | 137 | partly backed |
| kanz-express | 157 | 157 | 1 | 157 | 0 | 0 | BUILD DATE |
| qarenly | 43 | 0 | 0 | 43 | 0 | 0 | no lastmod (fine) |
| landing-pages | 35 | 0 | 0 | 35 | 0 | 0 | no lastmod (fine) |
| biksel | 3 | 1 | 1 | 3 | 0 | 0 | BUILD DATE |
| bitaqa | 3 | 3 | 1 | 3 | 0 | 0 | BUILD DATE |
| jalsa | 3 | 0 | 0 | 3 | 0 | 0 | no lastmod (fine) |
| midad | 3 | 3 | 1 | 3 | 0 | 0 | BUILD DATE |
| riy | 3 | 0 | 0 | 3 | 0 | 0 | no lastmod (fine) |
| taqee | 3 | 3 | 1 | 3 | 0 | 0 | BUILD DATE |
| moadalat | 3 | 0 | 0 | 3 | 0 | 0 | no lastmod (fine) |
| animal-signals | 2 | 0 | 0 | 2 | 0 | 0 | no lastmod (fine) |
| munaqqi | 2 | 2 | 1 | 2 | 0 | 0 | BUILD DATE |
| murattib | 2 | 2 | 1 | 2 | 0 | 0 | BUILD DATE |
| mutajaddid | 2 | 2 | 1 | 2 | 0 | 0 | BUILD DATE |
| nawba | 2 | 2 | 1 | 2 | 0 | 0 | BUILD DATE |
| sijil | 2 | 0 | 0 | 2 | 0 | 0 | no lastmod (fine) |
| taebia | 2 | 0 | 0 | 2 | 0 | 0 | no lastmod (fine) |
| video-downloader | 2 | 0 | 0 | 2 | 0 | 0 | no lastmod (fine) |
| yawmiya | 2 | 2 | 1 | 2 | 0 | 0 | BUILD DATE |
| miftah | 2 | 0 | 0 | 2 | 0 | 0 | no lastmod (fine) |
| carrefour-basket-d4m7 | 1 | 0 | 0 | 1 | 0 | 0 | no lastmod (fine) |
| jobs-daily | 1 | 0 | 0 | 1 | 0 | 0 | no lastmod (fine) |
| monthly-food-basket | 1 | 0 | 0 | 1 | 0 | 0 | no lastmod (fine) |
| tafshan | 1 | 0 | 0 | 1 | 0 | 0 | no lastmod (fine) |

**10510 lastmods across the host; 881 are backed by a date the page states, 9629 are not (91.6%).**

## The two shapes

- **Backed (asafractions 535, yes999-coupons 209, qannas-aljadeed 137 of 161):** every page
  states its own date and the sitemap repeats it. This is what lastmod is for.
- **Build date (qannas-books 9,251 of 9,251 on one date, kanz-express 157, qannas-dropservice
  177, and nine small apps):** one date across the whole site, no page states a date. Every
  build says the whole site changed, so lastmod says nothing.

## The rule

A page writes `lastmod` only when the page itself carries a date. No date on the page, no
`lastmod` at all: a missing lastmod costs nothing, a wrong one teaches the crawler that this
site's lastmod cannot be trusted, and that lesson spreads to the pages that are honest.

## Done on 26 Dec 2026

`bitaqa`, `munaqqi`, `murattib`, `mutajaddid`, `nawba`, `taqee`: `lastmod` removed from the
sitemap only, one commit each. Verified live after deploy — every sitemap still answers 200,
every `loc` count is unchanged, every `lastmod` count is 0.

**`lastmod` مش «آخر بناء» — `lastmod` وعد للمستخدم إن الصفحة اتغيّرت. تاريخ واحد على ٩٬٢٥١ صفحة بيقول لجوجل «كلهم اتغيّروا النهاردة» كل يوم، وده بيخلّيه يبطل يثق فى `lastmod` على الموقع كله.**
