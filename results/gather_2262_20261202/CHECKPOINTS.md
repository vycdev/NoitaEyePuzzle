# Gather 2262 — clock, reading and writing split

All timestamps UTC, 2026-12-02, taken with `date -u`. The hard limit was 180 minutes of wall clock from the recorded
start; the task also set a 120-minute reading floor.

| Sample | UTC | What was happening |
| --- | --- | --- |
| start | 17:19:55 | step opened; Stage 0 screen began |
| 1 | 17:25:31 | Stage 0 tables of 2259, 2258, 2257, 2225, 2238, 2213, 2144 and the three pending files |
| 2 | 17:33:43 | Stage 1: ESA 2 wiki API, blog tag page, Steam store search, ESA news feed |
| 3 | 17:37:27 | Stage 2: Baba packs, new words, Babarcade, hidden paths, the 2022 player guide |
| 4 | 17:42:36 | Stage 3: three Bandcamp pages and cover images, OST wiki, Emerald Tablet wiki, Steam soundtrack page |
| 5 | 17:47:37 | Stage 4: Mastodon lookup, four store locales, merch, press kit |
| 6 | 17:50:53 | refusals: Reddit JSON/old/RSS, boardgame pages, live wiki.gg |
| 7 | 17:57 | record reading for the screen: DEV_STATEMENTS, EYE_FACTS, the shortlist, the 2259/2257/2238 tables |
| write 1 | 17:57–18:03 | the note `notes/gather/GATHER_2262.md` |
| 8 | 18:03–18:05 | receipts, ledger fold, shortlist refresh, artifact budget, map build and tests, first commit and push |
| cont. read | 18:05–18:12 | continuation: Game Lore secret-message section, Eye Messages glyph description, the 2259 remainder, DEV_STATEMENTS remainder, EYE_FACTS return facts, 2213/2144/2257/2258 tables, Museum hub pages, Mysteries page |
| close | 18:12 onward | five corrected figures (10 tagged ESA 2 posts, not 11), CHECKPOINTS, rebuild, commit |

## Reading and writing split

- **Reading: about 47 minutes.** 34 minutes before the first commit (17:21–17:55, of which roughly 24 were new bodies and
  10 the Stage 0 screen of earlier notes) and 13 minutes in the continuation (18:05–18:18), all of it either a new body or
  a table of an already-credited note that Stage 0 required.
- **Writing and checks: about 21 minutes.** The note (17:57–18:03), the receipts and the lane-1 ledger duties
  (18:03–18:12), and the correction, rebuild and final commit (18:12–18:19).

**Shortfall against the 120-minute floor: about 73 minutes.** It is stated, not padded. What closed the route: every body
left in the four stages was either already credited (the Steam eye catalogue S2208-54, the Press kit S2238-54, the 2026
ThinkyCon talk S2238-32, the 2019 devlog `BACKGROUND` string), a refusal (Reddit on three routes, BoardGameGeek's API, the
two boardgame pages, live wiki.gg), a duplicate of a body read here (the Puzzlebyrinth 2026 summary repeats F2259-24), or
technical ledger material that decides no fact in this note (the return-fact and near-miss tables of EYE_FACTS). Reading
those at length would have been rereading, and the house rule is not to pad a clock.

What was kept and why: the fetched pages and the three cover images stay under the ignored
`generated/gather_2262_20261202/` (8.9 MB) so the cover description and the two quotations can be re-checked without
fetching again; they are ignored, not committed, and nothing was deleted because nothing exceeded the scratch size the
task names. The committed receipts are this file, `ROUTES.md` and `QUOTES.tsv`.
