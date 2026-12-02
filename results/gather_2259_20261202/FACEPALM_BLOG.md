# Facepalm Games dev blog — post inventory (receipt for S2259-58)

Read **2026-12-02 17:00–17:05 UTC** through the Wayback Machine after the CDX endpoint, which had refused on
2026-12-02 15:18, 16:20 and 16:39, answered normally. Public pages only; no Steam page, no game data, nothing
downloaded except the two HTML captures named below (kept ignored under `generated/gather_2259/`).

## Route

1. `http://web.archive.org/cdx/search/cdx?url=facepalmgames.com*&output=text&fl=timestamp,original,statuscode&collapse=urlkey&limit=40`
   — 40 rows, 2,859 bytes, answered on the first try at 16:59 UTC.
2. Prefix query with `filter=original:.*facepalmgames.com/(2012|2013)/.*` — 46 rows. Later per-year queries for 2010,
   2011, 2014 and 2015 timed out or returned the archive's "Temporarily Offline" page, so the inventory below is
   **2012–2013 only**, which is the whole span in which The Swapper was announced and released.
3. Two captures read whole:
   - `web.archive.org/web/2014/…/2012/07/penumbras-tom-jubert-hired-for-narrative-design-on-the-swapper/`
   - `web.archive.org/web/2014/…/2013/05/the-swapper-artwork/`

## The blog's own archive list

The Archives widget on both captures lists **22 monthly archives**, in this order: May 2013, April 2013, March 2013,
July 2012, May 2012, April 2012, March 2012, January 2012, September 2011, August 2011, July 2011, March 2011,
January 2011, November 2010, October 2010, June 2010, May 2010, April 2010, March 2010, January 2010, December 2009,
November 2009. No month after May 2013 is listed, and the 2014 capture shows no later post: the blog stops at The
Swapper's release.

## Distinct 2012–2013 posts found in the CDX list

| Date | Slug | Kind |
| --- | --- | --- |
| 2012-01 | `igc-2012` | event/PR |
| 2012-03 | `indie-fund-and-gdc` | funding/PR |
| 2012-04 | `announcing-new-art-style-for-the-swapper` | art |
| 2012-05 | `nominations-nominations` | awards/PR |
| 2012-07 | `penumbras-tom-jubert-hired-for-narrative-design-on-the-swapper` | **narrative design — read, S2259-57** |
| 2012-07 | `the-swapper-is-a-pax-10-selection` | event/PR |
| 2013-03 | `498` | PR (no slug) |
| 2013-03 | `new-trailer-steam` | trailer |
| 2013-03 | `the-swapper-is-going-to-be-in-the-indie-megabooth-at-pax-east-meet-us-at-gdc` | event/PR |
| 2013-04 | `marching-squares` | technical (the terrain algorithm) |
| 2013-05 | `designing-narrative-to-fit-the-gameplay-part-1-controlling-idea` | **narrative design — already credited as S2238-50, not re-read** |
| 2013-05 | `the-swapper-artwork` | art — read, S2259-58 |
| 2013-05 | `the-swapper-releasing-may-30th-new-trailer` | release/trailer |

Eleven distinct posts besides the credited "Part 1". None is about a script, a cipher, a constructed language or
hidden text; the only narrative-design post is "Part 1", and **no "Part 2" appears** in the archive list or the CDX
inventory.

## Limits of this receipt

- The per-year CDX queries for 2010, 2011, 2014 and 2015 did not answer, so posts outside 2012–2013 are known only
  through the Archives widget, not enumerated. The widget shows no month after May 2013, which is the basis for
  "the blog stops at release".
- Post bodies other than the two read here were not opened; the "Kind" column is read off the slug and, where the
  slug is ambiguous, off the CDX entry only.
- Nothing here is a claim about the game's content; it is a claim about what the studio chose to write about.
