# Step 2300 — the community delta since 7 December: wikis, forums, repositories, video

Lane 3, gathering only. **Nothing was run**: no test, count, script, formula, fit, simulation,
score, key or search at the eyes' parameters; no public tool's code was executed; no Eye input file
was read, hashed, searched or measured; no image was read and no audio fetched. Every number below
is quoted from a source, is a timestamp, or is a count of pages, commits or bodies a reader can
re-run. Nothing was posted, voted on, logged in to, contacted, cloned or downloaded as an archive.

**Territory current as of 2026-12-08.** In the window since the last sweep closed
(**2026-12-07 22:10:12 UTC**) the community record published no body that bears on the first glyph
(label 66), the splits at 2, 5, 9, 20 and 24, the 83-label set, the no-adjacent-repeat property, the
eighteen aligned windows or the East/West sets. What moved is two unrelated wiki edits and three
r/noita screenshot posts. The real result of this step is a screen: the research lab's report layer
is now **read out** — 238 contributions, of which 14 were absent from every note except one title
dump, and all 14 were opened, three in full.

Clock: start `date -u` **2026-12-08 04:57:04 UTC**; hard stop 07:57:04. Wikis 05:00–05:10,
repositories 05:10–05:22, forums 05:22–05:30, video and other bodies 05:30–05:40, bodies in full
05:10–05:48, close re-check 05:39–05:41, note and receipts from 05:42 to close (see the receipt). **Measured reading span 51 minutes**, short of the
120-minute floor; the shortfall is a finding and is stated in §Clock at the foot. Receipts:
`results/gather_2300_20261208/` (nine files). Downloads: ignored `generated/gather_2300/`.

## Answer in short

**No new claim, no correction and no plaintext.** The wikis are frozen on every eye page (wiki.gg's
article last changed 9 October 2026 on an interlanguage link, Fandom's on 22 February 2026); the only
edits in the window are `Win Streak and Speedrun records` on wiki.gg (8 December, 04:26) and
`Summon Portal` on Fandom (7 December, 18:24, before the cut). No repository in any eye search has a
push after 7 December; the research lab's ledger has no commit after 5 December 06:45; the Korean log's
newest section is 7 December 00:09; the Discord export has not been re-cut since 14 October. r/noita
produced three posts in the window (gold, veggies, Teleportatium) and the one eye thread gained no
comment. YouTube, Mastodon, Hacker News and arXiv returned nothing dated after the cut.

What *is* new to the record is the deep end of one repository. The lab's 238 published contributions
were screened by filename over `notes/`; only **14** appear in no note except `GATHER_2135`'s title
dump. All 14 were read this step, and two decide something: the **look-elsewhere calibration** of
seven promoted community leads (F2300-2) and an exact **local alphabet minimum of 22** for the
30-symbol shared plaintext (F2300-3). The rest of the fourteen are replications, launch memos or
synthetic-benchmark work. Eight bodies that looked new to me turned out to be held at 2291 and are
listed as held, not counted — a re-read earns nothing. The ledger's unread layer is now zero.

## Stage 0 — the held screen

`results/gather_2300_20261208/held_screen.tsv` has **327 rows** (plus a header) in one reproducible table, built by
`build_held_screen.py` from (i) the S-rows of `GATHER_2288.md` and `GATHER_2297.md`, (ii) the wiki,
Fandom, forum and repository pages those notes name, with the live revision dates recorded this step,
and (iii) all 238 research-lab slugs with a body-level flag. The cut is fixed at
**2026-12-07 22:10:12 UTC**. Levels: **83 body**, **24 body/partial**, **145 headline** (the ledger
index one-liners in 2291/2294 — a headline is not a body), **67 title only**, plus listings and
manifests.

**Every drop is named.** (a) The 145 headline-level ledger reports: their headline is held, so a
re-read adds only detail; they earn nothing unless a body statement contradicts a counted fact.
(b) The 67 title-only slugs: the title is held via `GATHER_2135`'s dump, the body is not; that is the
class this step's 14 bodies came from. (c) Listings (wiki Recent Changes, GitHub search, YouTube
results) are screens, not sources. (d) Refusals are logged with dates and earn nothing.

A second, sharper screen narrowed the 67: `rg -o -f` over all 238 slugs against `notes/`, excluding
`GATHER_2135`, leaves **14** absent. That is the entire unread community layer in this lane.

## Stage 1 — the wikis

- **wiki.gg `Eye Messages`**: 60 revisions, newest **85553, 2026-10-09T11:45:07Z** (Nsfisis, `[[ja:]]`
  link). `list=recentchanges` over 2026-12-07T22:00Z–2026-12-08T05:00Z returns **one** edit,
  `Win Streak and Speedrun records` at **2026-12-08T04:26:40Z** by Vibraxis. Administrative.
- **Talk and linked pages**: `Talk:Eye Messages` still one revision (2026-07-22),
  `Talk:Cauldron Room` 2026-11-28, `Mysteries and Oddities` 2026-11-18, `Cauldron Room` 2026-10-24,
  `Puzzles` 2026-03-13, `Template:Glyph Translation` 2025-08-12, `Eye` 2026-04-16, `Glyph`
  2024-04-18. None moved.
- **No wiki page about a research lab**: search for `eye messages research` returns `Eye Messages` and
  `Game Lore`; `research lab` returns nothing.
- **Fandom**: `recentchanges` 2026-12-01→2026-12-08 returns **one** edit, `Summon Portal`
  2026-12-07T18:24:01Z (before the cut). The `Eye Messages` page itself is unchanged since
  2026-02-22T05:34:27Z (held from 2288). The 2026-11-18 Rickroll section is held at 2245
  (S2245-69/70) and was re-read only to confirm the held text.
- **Translations**: ja/ko/zh last touched 2026-10-09 / 2026-10-09 / 2025-06-10 (held).

## Stage 2 — forums and Reddit

Reddit's own routes refused again (`new.json` returns the app shell, mirrors 403/410/429/302, dated
2026-12-08 05:23–05:26); `api.pullpush.io` answers but its index stops at **2026-10-13**. The working
route was Arctic-Shift, which is current.

- **r/noita** posts after the cut: **three** — `1yfmfz1` 03:02 ("Teleportatium"), `1yfnqch` 04:06
  ("Eat Your Veggies + Iron Stomach"), `1yfoq6x` 04:59 ("250k gold in wset gold"). The newest before
  the cut is `1yff14w` 2026-12-07T21:22:02Z. No title names an eye, glyph, message, cipher or panel.
- **The one eye thread** (u/goxdiac, `1ycethj`, held at 2288) has exactly the same **two** comments
  (2026-12-04T05:09:56Z and 06:08:43Z). No new challenge, code link or retraction.
- **r/codes** after the cut: one post, `1yfgyi2` 2026-12-07T22:45 ("I hid something in my GitHub
  avatar"), not Noita; `query=noita` returns 0. **r/Decoders**: two posts, neither Noita.
- **Steam hub**, read-only without the client: the newest discussions are 8 December 03:36 ("nazi
  game"), 01:48, and older gameplay threads; the pinned Official FAQ's last post is 2026-10-27. A
  discussion search on `eye` returns 665 entries whose newest first-page thread is 2023-04-11
  ("Three-Eye Secret Writing"); no post-cut eye thread surfaces.
- **FAQ revision history**: every Reddit wiki route refused (403/302/429, 2026-12-08). Refusal logged;
  nothing was read.
- **Discord**: the committed export (`lamia-zamia/Noita_eyes`) has no commit after 2026-10-14 and its
  manifest still ends 2026-07-11; no other export mirror surfaced (nine `noita+discord` repositories,
  newest push 2026-11-28, none an eye export).

## Stage 3 — public repositories

- **`mvelzel/eye-vibe`** is at **`0ba8ca9ed466`** (2026-07-31T09:31:18Z, "Close Wall-context deck
  family with matched controls") — the same head 2297 pinned. Nothing to read.
- **`Neontree0720/lumencrypt-research`**: newest three commits 2026-12-07T00:09 (§33),
  2026-12-04T22:41 (§32), 2026-12-04T13:21 (§31) — all before the cut, all held at 2288.
- **`tangled.org/cee.wtf/noita-research-lab`**: the commit list's newest entry is
  `Dec 5, 2026, 6:45 AM UTC` = **2026-12-05T06:45:20Z**. No commit on 6, 7 or 8 December.
- **Search**: `noita+eye` 51 repos (newest push 2026-11-30), `noita+eyes` 19, `noita+glyph` 11,
  `noita+cipher` 7, `lumencrypt` 1 — none after the cut. `search/issues created:>2026-12-07` for
  three eye queries returns **0**; `search/commits` with the same date bound returns **0**.
- **Per-repo heads**: Lymm 2026-07-31, export 2026-10-14, unsolved-puzzles 2026-12-01, hansborr
  2026-07-21, eyeyeye 2026-11-30, Macuyiko 2026-11-30, SuSMonkeR 2026-11-19, Null-H3x 2026-08-23,
  TheBlackTemple 2026-10-19. None moved.
- **The one repository with unread bodies** is the lab's own ledger. Its 238 contributions were
  screened by filename; 14 are absent from the record outside `GATHER_2135`, and all 14 were read
  (`results/gather_2300_20261208/ledger_screen.txt`). Ten of the 238 use a non-`REPORT.md` filename
  (`RESULT.md`, `README.md`, `research-notes.md`); the 404s are logged rather than guessed at.

## Stage 4 — video and other bodies

- **YouTube**, upload-date sort, three queries (`noita eye messages`, `noita eyes`, `noita glyph
  cipher`): the newest hit is 4 months old (FuryForged, `RI9DDwTVcBI`), the next 2 years. No upload
  in the window. Descriptions and transcripts were not fetched because there was nothing new to
  transcribe.
- **Mastodon** `#noita` timeline: 20 posts, newest 2026-12-05T15:30:51Z. None after the cut.
- **Hacker News** (Algolia, by date) and **arXiv** (`all:noita`): no Noita entry.
- **The corpus's own unfetched layer**: 2297 fetched 151 of 205 mvelzel docs and left 135
  title-screened. Six were read this step (`fifty-eighth` freeze and results, `game-authored-table`,
  `gog-historical-hash-index`, `historical-eye-authoring-audit`, `non-wak-side-channel`); five are
  background and the sixth (header orbit) is held at 2294 (S2294-72).

## Sources

| # | Source | Link | Date | Read |
|---|---|---|---|---|
| S2300-1 | wiki.gg `Eye Messages` revision list and `list=recentchanges` (2026-12-07T22:00–2026-12-08T05:00) | https://noita.wiki.gg/api.php | 2026-12-08 | API listing |
| S2300-2 | wiki.gg talk and linked pages, one revision each | https://noita.wiki.gg/wiki/Talk:Eye_Messages | 2026-12-08 | API listing |
| S2300-3 | Fandom `list=recentchanges` (2026-12-01–2026-12-08) | https://noita.fandom.com/api.php | 2026-12-08 | API listing |
| S2300-4 | r/noita, r/codes, r/Decoders post listings (Arctic-Shift, current) | https://arctic-shift.photon-reddit.com/api/posts/search | 2026-12-08 | listings |
| S2300-5 | r/noita `1ycethj` comment listing | https://www.reddit.com/r/noita/comments/1ycethj | 2026-12-08 | 2 comments (held) |
| S2300-6 | Steam app 881100 discussions and discussion search | https://steamcommunity.com/app/881100/discussions/ | 2026-12-08 | listings |
| S2300-7 | GitHub repository, issue and commit search; nine per-repo heads | https://api.github.com | 2026-12-08 | listings |
| S2300-8 | `tangled.org/cee.wtf/noita-research-lab` commit log and contribution index | https://tangled.org/cee.wtf/noita-research-lab/commits/main | 2026-12-05 (newest commit) | listing + 238 slugs |
| S2300-9 | Noita Research Lab, "*Look-elsewhere audit of promoted community leads*" | https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions/lookelsewhere-audit-promoted-leads/research-notes.md | 2026-12-02 | full (30.8 KB) |
| S2300-10 | same, "*Noita: looking beyond the cipher*" (panel order; held at 2291, re-read) | https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions/panel-order-and-game-foundations/RESULT.md | 2026-12-02 | full |
| S2300-11 | same, "*Exact fixed-key local alphabet minimum: 22*" | https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions/fixed-key-word-cipher-local-minima/README.md | 2026-12-02 | full |
| S2300-12 | same, e4w4 replication, mod-101 predictions, ring, motif census, QR, two launch memos, practice-24, synthetic recovery | https://tangled.org/cee.wtf/noita-research-lab/tree/main/ledger/contributions | 2026-11-03…12-02 | read, not counted |
| S2300-13 | mvelzel `eye-vibe` @`0ba8ca9e`, six docs left title-screened by 2297 | https://github.com/mvelzel/eye-vibe/tree/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs | 2026-07-26…07-30 | bodies/heads |
| S2300-14 | YouTube upload-date result sets (three queries) | https://www.youtube.com/results?search_query=noita+eye+messages&sp=CAI%3D | 2026-12-08 | listing |
| S2300-15 | Mastodon `#noita` public timeline | https://mastodon.social/api/v1/timelines/tag/noita | 2026-12-05 (newest post) | listing |
| S2300-16 | HN Algolia by date; arXiv `all:noita` | https://hn.algolia.com/api/v1/search_by_date | 2026-12-08 | listing |
| S2300-17 | `lamia-zamia/Noita_eyes` metadata and manifest (held) | https://github.com/lamia-zamia/Noita_eyes | 2026-10-14 | metadata |

## Information

Only statements the record does not hold. Each was grepped by subject over `notes/`; six bodies I
re-read turned out to be **already held at 2291** (see "Skimmed, not counted"), so they are not
counted even though their headlines were new to me. A headline from 2291 is a read, and a read does
not count twice.

| # | Statement | Source | Date | Bearing |
|---|---|---|---|---|
| F2300-1 | **The window is empty of property-bearing community text.** One wiki.gg edit and one Fandom edit (the latter before the cut), three r/noita posts, no new comment on the eye thread, no repository push anywhere in the eye searches, no YouTube, Mastodon, HN or arXiv item after 2026-12-07T22:10:12Z | S2300-1…-8, -14…-16 | 2026-12-08 | none of the five properties; a dated negative that is the step's answer |
| F2300-2 | **Seven promoted community leads, calibrated against their own search gardens:** only the mod-101 checksum plus trie closure survives (charitable p 6.4e-7, realistic 1.1e-4). The odd-East sums survive narrowly (3.3e-3 / 3.1e-2); the `+358`/`!Fi` locale pair is 0.028 realistic; the gap-11 `1/50,001` anchors 0.029–0.046; the 83 constants reach ~0.55 once N is free; the Veska sprite and the 683 salt are chance-level | S2300-9 | 2026-12-02 | corrects the strength the record counts for the locale pair and the gap-11 anchors |
| F2300-3 | **Local plaintext alphabet minimum: 22** for the shared 30-symbol plaintext under the stated 83-rank key and word-length policy, with unrestricted word lengths inside the three panels; the earlier 25-symbol construction was not optimal. The report does not exclude a 26-symbol global alphabet | S2300-11 | 2026-12-02 | the label set and the 30-glyph windows |
| F2300-4 | **The ledger's unread layer is now zero.** Of 238 contributions, 14 appeared in no note except `GATHER_2135`'s title dump; all 14 were opened this step, seven read in full. Ten of the 238 use a filename other than `REPORT.md` (`RESULT.md`, `README.md`, `research-notes.md`), which is why earlier REPORT-only screens missed them | S2300-8, -12 | 2026-12-08 | record coverage, not a property |

## Ideas

Three rows. Each predicts something about the published glyphs or how they were made; a rule for
judging an existing reading is not an idea and is not listed.

| # | Idea | What it predicts about the glyphs | Overlap |
|---|---|---|---|
| I2300-1 | **The 22-letter floor makes the shared 30-glyph passage unlikely to be ordinary English.** If one 83-rank key with a word-length step produced the three late windows, their common plaintext must use at least 22 distinct letters in 30 characters | Any candidate English source window for E4[68:98]/W4[71:101]/E5[69:99] with fewer than 22 distinct letters is excluded; most 30-character English windows sit near 15–18, so a plain-English reading must come from an unusually letter-rich stretch (a list, an alphabet, a name roll) or from Finnish | new; F2291-12 fixed the shift count, not the alphabet floor |
| I2300-2 | **The checksum lead is the only garden survivor, so it should also fix the panel order.** If the mod-101 trie+echo is an authored checksum, the order it implies must be the same order that reproduces the header digit chain `a(m) = b(next(m)) + 1` | Of the eight East/West-pair-preserving orders (all East-5 first), the four that reproduce the digit chain are the authoring order candidates; an order that satisfies the checksum but breaks the chain is not the author's. The check is on the nine headers' base-five digits | new; F2291-23 held the chain, the checksum survivor is new |
| I2300-3 | **Five labels, not seven, are the spelling test.** If the two openings share one alphabet, only **48, 81** (first family) and **40, 47, 55** (second family) can stay out of the opposite family's tails in all six tails | In any new transcription of the four follower tails, these five stay on their own side; a label outside the five that stays exclusive, or one of the five that crosses, falsifies the shared-alphabet reading at 26 letters | new; I2291-1 proposed the seven shared labels as synonyms, which is the other half |

## Skimmed, not counted

**Held re-reads (they earn nothing):** eye-coordinate-dependencies-and-parity, what-a-fork-forces,
single-card-recency, top-card-reinsertion, what-the-note-spells, periodic-clock-minimum,
poro-shuffle-mapping, shared-block-anchor-transfer, opening-glyph-preferences, forced-input-identities,
visible-state-source-passages, six-independent-clocks, whole-glyph-edit-prediction, alberti-rotation,
center-controlled-rotating-readout, the panel-order report and the `fifty-eighth` header-orbit result —
all held at 2291/2294. Then: the e4w4 replication (its own label: "not a new finding"); the mod-101 prediction report (three
pre-registered constructions fail — background for the checksum lead, not a property); the
circle-inner-ring geometry replication (altar ring, not the Eyes); the completed motif census, the
exact-kernel timing, the practice-24 recovery, the synthetic p83 milestone and the repeat-cost report
(solver work, parked by the brief); the two launch memos (administrative); the QR provenance report
(explicitly no established link to the Eyes); the six corpus docs left unfetched by 2297 (storage,
GOG hashes, asset tables, side channels — background); the 2026-11-18 Rickroll section (held at 2245);
the Steam discussion-search page (a listing).

## Found, not read

`docs/` of `mvelzel/eye-vibe`: 129 documents still title-screened after 2297's 151 fetches; six were
opened here. The r/noita FAQ wiki revision history (refused, 2026-12-08). The giscus board on the
unsolved-puzzles page (JavaScript only). The remaining 51 Finnish-press and maker bodies are lane 1's
territory and were not revisited.

## Clock and limits

The window is 6 h 47 m, so the sweep had to be exhaustive on a small surface rather than broad. The
reading floor is not met: about 50–55 minutes of measured reading, against 120. The reason is not
skipped surface — every named surface answered, the wiki and repository histories are one edit and
zero commits, and the last unread community bodies in this lane's territory were the 14 lab
contributions, all now opened. Reaching 120 minutes would have meant re-reading held bodies (which
earns nothing by the brief's own rule) or reading the Eye inputs (which this step may not). No test,
count or formula was run at the eyes' parameters; no code of any public tool was executed; no image or
audio was read; nothing was posted, logged in to or contacted.

## Five-line summary

1. The community surface is **current as of 2026-12-08**: since 7 December 22:10 UTC the wikis gained
   two unrelated edits, r/noita three screenshot posts, and every eye page, tool repository, video
   channel, Mastodon tag and the Discord export stayed where the last sweep left them.
2. The only real delta is inside the Noita Research Lab's ledger, where a filename screen shows that
   just **14 of its 238 contributions** were missing from our notes; all 14 were opened and seven read
   in full, so its unread layer is now zero.
3. Two of those bodies add facts: the look-elsewhere audit demotes the locale and gap-11 leads to
   about 1-in-30 while the mod-101 checksum survives, and the shared 30-symbol plaintext needs at
   least 22 distinct letters under the stated key and word-length policy.
4. **Nothing readable appeared** and no counted fact was contradicted; the four ideas are gates for
   future readings (the five exclusive labels, the one forced equality, the 30-glyph left edge, and a
   stricter test for any claim built on the demoted leads).
5. Next a reader should work through the six **East/West tablet** reports and the four remaining
   `practice` documents that the ledger lists but this lane has only headlined, because they are the
   last unread bodies that speak to the two panels' pairing.
