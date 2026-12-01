# Step 2215 — exact queries and the gaps they left

## Arctic Shift post enumeration (r/noita, 2021-01-01 to 2024-12-31)

Base request, one per (window, term):

```
https://arctic-shift.photon-reddit.com/api/posts/search
  ?subreddit=noita&title=TERM&after=START&before=END&limit=100&sort=asc
```

Terms: `eye`, `eyes`, `glyph`, `rune`, `cipher`, `decode`.
Windows: `2021-01-01:2021-07-01`, `2021-07-01:2022-01-01`, `2022-01-01:2022-07-01`, `2022-07-01:2023-01-01`, `2023-01-01:2023-07-01`, `2023-07-01:2024-01-01`, `2024-01-01:2024-07-01`, `2024-07-01:2025-01-01`.

48 requests. What the API rejects and what it accepts, established before the run:

- `query=eye` (full-text) returns `{"data":null,"error":"Timeout. Maybe slow down a bit"}` even for a two-month window.
- `after`+`before` without `sort` also times out; `sort=asc` makes the same window succeed.
- Year-long windows time out; half-year windows usually succeed.
- A 20–30 second gap was used between requests. Single-id lookups (`/api/posts/ids?ids=…`) and comment lookups (`/api/comments/search?link_id=…`) always worked and were also spaced.

Outcome of the first pass (finished 2026-12-01 14:44:21 UTC): 22 of 48 windows and terms returned data; **26 returned "Timeout"**. The 26, verbatim:

```
2021-01-01 glyph, 2021-01-01 rune, 2021-07-01 cipher, 2021-07-01 decode,
2022-01-01 cipher, 2022-01-01 decode, 2022-01-01 eye, 2022-01-01 eyes,
2022-01-01 glyph, 2022-01-01 rune,
2022-07-01 eye, 2023-01-01 decode, 2023-01-01 rune,
2023-07-01 eye, 2023-07-01 glyph, 2023-07-01 rune,
2024-01-01 decode, 2024-01-01 eyes, 2024-01-01 glyph, 2024-01-01 rune,
2024-07-01 cipher, 2024-07-01 decode, 2024-07-01 eye, 2024-07-01 eyes,
2024-07-01 glyph, 2024-07-01 rune
```

The worst consequence is the whole of `2022-01-01:2022-07-01`, where all six terms failed, so the first half of 2022 was not enumerated in the first pass. `2021-01-01 eye` failed in the enumeration but succeeded in an earlier probe, so that list is available. A second pass (`retry_arctic.sh`) retries exactly the 26 files at 45-second spacing with up to three attempts each. Final result of that second pass (it finished at 15:48 UTC with `RETRYDONE`): 35 of the 48 windows ended with data and **13 remain timed out** — `2021-01-01 rune`, `2021-07-01 cipher`, `2021-07-01 decode`, `2022-01-01 decode`, `2022-01-01 eye`, `2022-01-01 eyes`, `2022-01-01 glyph`, `2022-07-01 eye`, `2023-01-01 rune`, `2023-07-01 eye`, `2024-01-01 eyes`, `2024-07-01 cipher`, `2024-07-01 glyph`. Of those, only `2022-01-01 eye`/`eyes`/`glyph` and `2022-07-01 eye` cover a whole missing half-year; the rest are single terms whose sibling terms did return data. Earlier readings: `2021-01-01 eye` (third try), `2021-01-01 glyph` (third try) and `2022-01-01 cipher` and `2022-01-01 rune` (second and third tries) were recovered; `2021-01-01 rune`, `2022-01-01 decode`, `2022-01-01 eye`, `2022-01-01 eyes`, `2022-01-01 glyph` and `2022-07-01 eye` failed all three attempts and remain gaps. The recovered 2022 first-half windows returned two posts in total, both unrelated. The rest of the retry was still running at the close of the reading window; whatever it recovered is recorded in the checkpoint file, and nothing recovered after the close is asserted in the note.

Every returned record's **title** was read; bodies and comment trees were fetched only for posts whose title could plausibly concern the Eye Messages. Titles about the Evil Eye item, the All-Seeing Eye perk, the Three-Eye boss, the "eye room" spell shop or ordinary run reports were not opened.

## Comment lookups

```
https://arctic-shift.photon-reddit.com/api/comments/search?link_id=POSTID&limit=100&sort=asc
```

Used for `m0o3kx`, `mp4jov`, `lxgs6w`, `l4fm92`, `mgy3kj`, `ojqfpj`, `on07rx`, `orijrc`, `qw4hg8`, `p3pk2u`, `zqjvuf`, `yy4f1h`, `zlgi0r`, `yaqjuk`, `10c3cbb`, `109yxet`, `11ka6fs`, `11b7xie`, `16la9q9`, `17aa7ce`, `1blzv9s`, `191mmxz`, `1ad8n26`, `10a7rh9`, `wdiuo3`, `qatyjp`. `yaqjuk`, `17aa7ce`, `1blzv9s` and `11cd19s` each timed out and were retried.

Comment **body** search (`body=TERM`) was probed and is too expensive at this subreddit's volume: six-month and one-month windows both returned "Timeout" for `trigrams`, and a successful one-month window (`2021-05-01:2021-06-01`) returned an empty list. Comment-level enumeration across 48 months was therefore not attempted; instead the full comment tree was read for every post whose title concerned the panels. This is the method's main limitation: a comment that discusses the eyes under an unrelated post title would not be caught.

## Wiki

```
https://noita.wiki.gg/api.php?action=query&prop=revisions&titles=Eye%20Messages&rvlimit=100&rvdir=newer&rvprop=timestamp|user|comment|size|ids
https://noita.wiki.gg/api.php?action=query&prop=revisions&titles=Talk:Eye%20Messages&rvlimit=100&rvdir=newer
https://noita.fandom.com/api.php?action=query&prop=revisions&titles=Eye%20Messages&rvlimit=50&rvdir=newer&rvprop=timestamp|user|comment|size|ids
https://noita.fandom.com/api.php?action=parse&oldid=25063&prop=wikitext
https://noita.fandom.com/api.php?action=parse&oldid=27768&prop=wikitext
```

The wiki.gg list endpoint answered twice; every later wiki.gg request (`api.php?action=parse&oldid=…`, `w/index.php?oldid=…&action=raw`, with and without a descriptive user agent) returned a Cloudflare interstitial whose title is "Just a moment...". Fandom's API answered throughout.

## Steam

```
https://steamcommunity.com/app/881100/discussions/search/?q=eye+glyphs
https://steamcommunity.com/app/881100/discussions/search/?q=cipher
https://steamcommunity.com/app/881100/guides/?searchText=eye&browsefilter=trend&browsesort=textsearch
https://steamcommunity.com/app/881100/discussions/0/THREADID/
```

All rendered server-side; no Wayback copy was needed. Four search-result threads fall outside 2021–2024 (`523083613234794737` 2025-02, `1630790506915417172` 2019-09, `595144081821207047` 2025-03, `595145745197212875` 2025-04).

## YouTube

Watch pages fetched with a desktop user agent; the public comment continuation was read through the page's own unauthenticated `youtubei/v1/next` call (see `yt_comments.py`). Videos: `4lSPZWmmoS8` (2021-03-23), `TdHYTu99GZ4` (2022-12-09), `hXEzoSyQlU4` (2023-01-11), `ctmmguuF1e8` (2024-02-17). Timed-text captions were not used: the caption URL on `q4o8Q252450` returned HTTP 200 with a zero-byte body, the same failure recorded in step 2135. Comment ages are the site's relative display strings ("3 years ago"), converted against the upload date; they are not exact dates.

## Something Awful

```
https://forums.somethingawful.com/showthread.php?threadid=3899511&pagenumber=N
```

Pages 148–218 at two-page steps, plus 150, 155, 165, 170, 175, 180, 185, 190, 195, 200, 205, 210, 215, 220 and 236: 45 pages. The thread has 236 pages and its last page is September 2026. Three-second gaps; every page returned HTML.

## Documents

Google Docs were read through `export?format=txt`. `1MM609dOw8kVSAA6dR4jisFrzznVQSXHye73HdqtbYMY` now contains only "It's not here". `eyesofnoita.com` no longer resolves; the Wayback Machine CDX API lists four captures (2023-01-13, 2023-01-14, 2023-07-22 twice, 2024-08-25) and the 13 January body is gzip-encoded, which had to be decoded before reading.

## Negative routes

- Discord message links in the e-mail document and the timeline: application shell, no text, no account used.
- `desuarchive.org` /vg/ search for `"eye glyph"`: six posts, none about Noita.
