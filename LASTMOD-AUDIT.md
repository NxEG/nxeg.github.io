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

## Re-measured the same day, after three offices fixed their own sites

| site | lastmod before | lastmod now | what changed |
| --- | --- | --- | --- |
| qannas-dropservice | 177 | **0** | content hash per page (build dates and the visible "last updated" line ignored), `data/sitemap-state.json`, lastmod only when the hash moves. Proved both ways: a price change gave 4 pages a date, reverting it took them back to zero. |
| kanz-express | 157 | **2** | same idea; the two that remain are the two whose price actually changed, and each carries a visible "آخر تحديث لبيانات الصفحة" line. 157/157 pages answer 200. |
| qannas-aljadeed | 161 | **158** | lastmod dropped from 3 static pages; the 20 that change carry `dateModified` in the page (WebSite/CollectionPage). 158 lastmods, every one backed by the page. |

Host total now: **10,161 lastmods, 902 backed by a date the page states (8.9%), 9,259 not (91.1%)**.

Still unbacked, named: **qannas-books 9,251** (one date across every page, no page states a
date), **biksel 1 · midad 3 · yawmiya 2** (the apps office is working through them), and
**kanz-express 2** which my checker cannot see: it looks for JSON-LD `dateModified`,
`article:modified_time` or `<time datetime>`, and those two state their date in a visible line
instead. Unbacked by my measurement is not the same as unbacked in fact.

## The principle the three offices arrived at independently

**`lastmod` ميتكتبش غير لما المحتوى يتغيّر، ولازم يكون مدعوم بتاريخ جوه الصفحة نفسها. مش «شيل التاريخ» — «خلى التاريخ صادق».**

The method, in the shape all three used:

1. Hash the page's own content, ignoring the build stamp and the "last updated" line itself.
2. Keep the previous hashes in a state file in the repository, so the comparison survives runs.
3. Write `lastmod` only where the hash moved, and only where the page carries a date the reader
   can see or a crawler can read.

That is the difference between deleting a wrong date and making a right one: deleting costs
nothing but gains nothing, while a `lastmod` that moves only when the page moves is worth
trusting.
