# Receipts — step 2330, lane 1, 2026-12-08/09

Reading step. **No test, solver, fit, statistic, glyph count, render, measurement or program of any kind**
was run; no arithmetic at 83, 1,027, a window length or a panel count. No Eye input file was read, hashed
or searched. Nothing was posted, logged in to, contacted, or downloaded that needs a login; no image was
read and no video watched.

Three files:

- `CLOCK.md` — UTC samples, stage brackets and the reading total.
- `FETCHED.tsv` — every page whose text fed the note: source row, URL, capture date, bytes, SHA-256
  (first 16 hex) and read depth.
- `ROUTES.tsv` — one row per blocked route, with the method and the exact outcome.

The captured pages themselves are **not** committed: they sit under `generated/` (ignored) and are
deleted after the note is committed, as the step requires. `FETCHED.tsv` is what a later step needs to
re-open any of them.

## Method notes that belong to a later lane

1. **Steam's `?l=` parameter is a UI language, not a content language.** `?l=turkish` or `?l=brazilian` on
   a thread URL localises the interface only. Two index hits that look like Turkish and Brazilian threads
   ("Go in blind or read wiki? :: Noita Genel Tartışmalar", "[BIG SPOILERS] General secrets thread ::
   Noita Discussões gerais") are English threads under localised chrome. Any future count of "Turkish
   Steam threads" must read the body, not the URL.
2. **Steam's discussion search is a real text search and can be used as a negative control.** The same
   endpoint returns 7 threads for `cipher` while returning zero for twelve Turkish words and eleven
   Portuguese words; the query is echoed in the HTML (`value="göz"`), so an encoding failure is
   distinguishable from an empty result set.
3. **The Steam guide search and the Workshop `Translations` tag are the cheapest census of a language's
   localisation activity.** `guides/?searchText=guia` returns the Portuguese guides; the `Translations`
   tag page lists every translation item with its target language in the title. Turkish has one
   translation and zero guides; Portuguese has two guides and zero translations.
4. **The Turkish and Brazilian long-form forums are Cloudflare-walled to a plain reader and to
   `r.jina.ai`.** `forum.donanimarsivi.com`, `forum.strategyturk.com`, `forum.adrenaline.com.br`,
   `forum.outerspace.com.br` and `www.clubedohardware.com.br` all answer the interstitial; `r.jina.ai`
   returns the same challenge in markdown. Ekşi Sözlük is walled on four host names and has no Wayback
   capture (`/available` → `archived_snapshots: {}`).
5. **Technopat is half-open.** Its thread pages are server-rendered and readable, but its XenForo search
   is not: `/sosyal/search/?q=` returns the empty form and a POST to `/sosyal/ara/search` with the guest
   token is met with Cloudflare. Enumerate its threads through a web index, not through the site.
6. **Donanımhaber's forum search has no public query URL.** Thread pages fetch fine; `/arama`, `/search`
   and `/a/ara` all 404, and the search UI is scripted. Its Noita mentions are only findable through an
   external index.
7. **DuckDuckGo's HTML and Lite endpoints answer a bot wall (`202`) from this host**, and the Steam review
   JSON API (`appreviews?json=1&language=turkish`) redirects to the store page and returns HTML; the
   community review page's `filterLanguage=` parameter is ignored, so Steam user reviews are **not** a
   language-filterable body class here.

## Continuation sitting (from 22:28 UTC)

The step ran a second sitting without re-reading any listed source. It added 31 source rows
(S2330-32 … S2330-62), 64 pages read as new bodies, 0 facts and 0 ideas, and closed the corner on the
same single fact.

Two method notes for a later lane:

8. **Sitemaps are the way around a broken XenForo search.** Technopat's own search is unusable, but its
   `sitemap.php` index (98 files) enumerates every thread URL; grepping the downloaded files found the
   complete Noita corpus (nine threads, all price/hardware) in one pass. Donanımhaber publishes 276
   sitemaps covering its current window, and none carries a Noita URL. The sitemaps were fetched,
   grepped locally and deleted; only the index XML is kept.
9. **Steam's Workshop full-text search matches "supported languages" lists, not body language.** The
   Portuguese query returns English mods that *list* Portuguese; the Turkish query returns the two known
   Turkish projects plus one English mod. A language census must read the body (as in 5b), never the hit.
   Steam group search needs a sign-in and the review API redirects to the store front, so group boards
   and reviews remain unreadable body classes here.

## Third sitting (22:54–23:04 UTC, 2026-12-08)

Twelve new source rows (S2330-63 … S2330-74), thirteen pages read as new bodies, **0 facts and 0 ideas**;
the corner stays closed on F2330-1. New receipts this sitting: 27 `FETCHED.tsv` rows, 19 `ROUTES.tsv` rows,
and a clock table. Downloads were about 13.9 MB in total and were deleted after the commit.

Four method notes for a later lane:

10. **A patch site's own not-found page is a quotable absence.** Turkce-yama prints "Bulunamadı — Üzgünüz,
    ancak aradığınız burada değil" and counts its catalogue on the same page ("Toplam Yama: 713"), and
    OyunCeviri's `/noita/` is its generic 404. That is a stronger negative than an empty search frame,
    because it shows the site had a page-shaped slot and never filled it.
11. **Steam hubs have a fixed, enumerable forum list.** `app/<id>/discussions/` declares every forum: Noita
    has four (General, Modding, Bug reports, Feedback). The words `Türkçe` and `Português` in that page's
    source are the *interface language menu*. So "no Turkish hub thread" is structural, not a search miss —
    check the forum list before sweeping a hub in another language.
12. **YouTube search pages expose the description text, which makes a re-read easy to miss.** A watch page
    ranked during a fresh query can already be in `FETCHED.tsv` from an earlier sweep. Grep the receipt file
    for the video id before counting a description; the third sitting dropped two descriptions this way.
13. **Brazilian fan-translation publishers answer `/traducao/<game>/` with their index, not a 404.** GameVício
    served its full translation list for a game it never translated, so the census has to grep the index
    rather than trust the status code.

## Fourth sitting (2026-12-08, 23:08:39–23:15:35 UTC)

Ten further rows were appended to `FETCHED.tsv` groups S2330-75 … S2330-86 and twelve to `ROUTES.tsv`.
**No prose body was found in that sitting**: it entered the third Steam word set, GitLab, three portal
searches, the two remaining dictionary headings, the root Portuguese Fandom edition, the code-host layer,
two more forum hosts and the Portuguese fan-translation layer, and every one returned a result page, a front
page, a 404, a refusal or a wall. One method note belongs to later lanes: Steam's discussion search folds
accents, so the Turkish `sır` returns 34 English posts matching *sir* — a non-zero hit count in that
endpoint does not mean in-language content.

## Fifth sitting (2026-12-08, 23:18:11–23:28:23 UTC)

Fifteen further rows (S2330-87 … S2330-101) were appended to `FETCHED.tsv` and six to `ROUTES.tsv`. The
sitting entered two places no earlier one had: the encyclopedias' **log and title layer** and the Steam
Workshop tag's **depth**. It reads Portuguese and Turkish Wikipedia far enough to finish both word
footprints whole (8/8 Turkish, 11/11 Portuguese) and adds four method notes for later lanes:

14. **Ask the encyclopedia's database, not a search index.** `logevents`, `intitle:` across namespaces,
    `list=backlinks` and `insource:` in talk/project space are exact and quotable: here, no page titled
    *Noita* was ever deleted, no page in either edition has the word in its title, and exactly one page per
    edition links the game's redlink (`Steam Awards`; `Sanat ve eğlencede simya`). `leprefix` is refused
    ("prefixsearchdisabled … Miser Mode"), so `intitle:` stands in for it.
15. **A gzip body plus a byte-level grep manufactures a false negative.** Eight Steam search pages looked
    like 5.8 kB HTML zeros; decompressed, each said "You've made too many requests recently". Always pass
    `--compressed` (and a cookie jar) before reading a zero as a zero.
16. **A tag page's depth is testable in one fetch.** The Workshop `Translations` tag's pages 2–4 render with
    an empty item grid, so page 1's thirty items are the whole tag; a "first page only" census is complete.
17. **Steam group pages are not a text class.** `/groups/noita` returns chrome plus a script-rendered body,
    and guessed in-language slugs answer "Steam Community :: Error"; with the sign-in-walled group *search*,
    the group layer holds no in-language text.
18. **Finish a word set rather than declaring it complete.** One Turkish query in the fifth sitting wrote a
    zero-byte body and was correctly *not* counted as a zero; the sixth sitting re-ran it (and added the last
    Portuguese word, `glifos`). Both answer "No results were found for your search terms." — the Turkish set
    is 4 of 4 zeros, the Portuguese 9 of 9. A word set is only closed when every member has a body.
19. **Read the step's own floor from the clock, not from the task's hope.** The step's record states about
    106 minutes of wall clock and about 80 minutes of reading across six sittings, short of the 120-minute
    floor, because every reachable in-language body was read in the first two sittings and the rest were
    walls; the shortfall is recorded rather than padded with re-reads.
