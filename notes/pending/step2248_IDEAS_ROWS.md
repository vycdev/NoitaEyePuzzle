# Step 2248 rows for `notes/IDEAS.md` (lane 3, 2026-12-02)

Gathering only: no test was run, nothing was fitted, no glyph was counted and no Eye input was read.
Full sources, quotations and limits: [GATHER_2248](../gather/GATHER_2248.md).

I read the Chinese-, Japanese-, Korean- and Russian-language record of the Eyes, in the players' own
venues as well as in the four wiki editions. The earliest non-English Eye body turns out to be Chinese: a
Bilibili column of 2021-03-12 with a full nine-panel transcription whose counts match a Korean extraction
five months ago; a 2024-07-20 Chinese Ghidra post then publishes the hard-coded arrays behind the nine
patterns and is the only body in the four languages that cites local sources, while a Korean post of
2021-03-24 and a Russian page that carried a "there is already a solution" claim for five months fill out
the rest. No readable Eye text appeared, and no non-English body supplies a transcription or a measurement
that the English record lacks outright — what it does supply is an earlier date for the direction
numbering, one generator-side byte table, and a placement clause about panels inside walls.

| # | Hypothesis | Result | One numerical line |
| --- | --- | --- | --- |
| 1 | An Eye body exists in Chinese or Korean before the wiki article. | **SIGNAL-grade fact, not a solve**: Bilibili column cv10245623 by 黑羽夜风, published 2021-03-12T05:46:40Z, 44,005 views, full nine-panel transcription; then DCinside 중세게임 갤러리 17338062, 2021-03-24 23:26:18 KST = 14:26 UTC, 11,562 views. Both precede the wiki.gg page (2021-04-04) by 23 and 11 days. It carries the location rules, the engine claim, the trigram→ASCII attempt and a Korean-only "transparent backgrounds count" clause. | 1 body / −11 days |
| 2 | The non-English editions are translations of the current English article. | **NOTHING for content, and false for Chinese**: ja 7,455 and ko 7,520 characters against 12,080 English, but zh is 1,161 characters, never had the cipher sections in 8 revisions, and its only post-2022 edit adds `[[en:Eye Messages]]`. | 3 complete / 1 location-only |
| 3 | Non-English pages cite non-English sources. | **NOTHING**: ja 12 link occurrences over 9 targets, ru 3, zh 4 — every one an English document or a Discord invite; 0 local-language citations; the ja eye page has 0 backlinks on its own wiki. | 0/19 local citations |
| 4 | The eyes are one of exactly two mod-gated secrets. | **Contradicted inside English**: wiki.gg's Eye page still says "one of two" (since 2023-01-14) while its Cauldron page dropped "two" between 2024-11-18 and 2025-03-11 and says "one of three proper secrets" from 2026-01-28; Fandom and the Chinese translation still say two; the Korean translation drops the count; the Japanese wiki has no cauldron page. | 2 → (blank) → 3 |
| 5 | A Russian answer claim died within days. | **No — five months**: the ru Fandom page, created 2026-02-20 with "Также уже есть разгадка … меня не захотели слушать", kept it until 2026-07-18, on the same page that says method-less solution claims should not be believed. | 5 months, not 4 days |
| 6 | The Korean research log is a Korean-language contribution with Korean inputs. | **UNCLEAR, now located**: `Neontree0720/lumencrypt-research`, created 2026-11-30T13:09:54Z, Korean prose, 5 commits to 2026-12-02T06:08:30Z, 0 stars; §13 cites only the English `unsolved-puzzles.github.io`. Its §24–§26 are already in the record through 2245. | 1 report / 0 Korean sources |
| 7 | A pupil-direction census exists. | **UNCLEAR**: the log reports 1,761 eyes in the five east messages (centre 451, up 413, right 384, down 281, left 232), a 1.28×/0.66× skew against uniform; the record holds no census and this step measured nothing. | 1,761 eyes / 5 directions |
| 8 | Korean analysis has tested cipher families with controls. | **UNCLEAR-to-useful**: three dated refutations with plants — global σ + position-linear key (8.2% of 364 checks agree, chance 1.2%, two fixed points), overlapping pairs (CP-SAT UNSAT to k=40 on a 13/49 conflict), fixed-k progressive at A≤35 (no common k; 20/20 plants). | 3 refutations / 364 checks |
| 9 | A repeat-density argument against letter-unit plaintext exists. | **UNCLEAR**: 18 of 23 and 25 of 30 cells distinct; natural-language letter windows reach that density in 0.00–0.13%, syllables 81–93%, words 69–98%; syllable types 1,838 FI / 4,894 EN / 2,634 Noita-EN. | 0.00% at 30 cells |
| 10 | A Chinese transcription exists. | **Yes, and it is the only one**: Bilibili column cv10245623 by 黑羽夜风, edited 2025-07-06, publishes nine row-major digit strings (中=0 上=1 右=2 下=3 左=4) with counts 297/309/354/306/411/372/357/360/342, plus a GCD-of-3 argument, a 10-digit remainder that kills row-triples, and the 83-of-125 count; its counts match the Korean team's extraction five months later exactly. | 9 strings / 0 mismatched counts |
| 11 | Japanese- and Russian-language player discussion exists outside the wikis. | **NOTHING on the open routes**: 0 Ameba posts, 0 note.com posts about the eyes, 11 Japanese Steam guides with no eye content, no Russian eye video on Rutube, no Noita thread on the live 2ch.hk board, Pikabu's Noita listicle without глаз. | 0 bodies / 5 refusals |

Ideas carried forward (written, not run): I2248-1 match the 2021 Korean ASCII string against the nine
published bodies; I2248-2 settle the two-versus-three count from Mod Restrictions and the cauldron
history; I2248-3 price the frequency-comparison proposal with a uniform null; I2248-4 use edition
backlinks as a reach map; I2248-5 state whether the numbering is convention-independent; I2248-6 check
range contiguity under the two readings; I2248-7 recount the 1,761-eye direction census; I2248-8 test the
A=36–41 bracket of the progressive feasibility screen; I2248-9 check the "transparent backgrounds count"
clause against the nine published coordinates.

## Continuation (second session, same step)

Two more sources changed the picture, so four more rows and two more ideas. Everything below is
gathering only: no decode, no measurement, no fit, no Eye input read.

| # | Hypothesis | Result | One numerical line |
| --- | --- | --- | --- |
| 12 | The Chinese record only translates English. | **No — it cites itself**: the 2024-07-20 Ghidra post (jachinshen.github.io) links exactly two sources, both Chinese: the 2021 Bilibili column cv10245623 and the Tencent sheet, which it names 神秘眼睛密文彩蛋研究. Every ja/ko/ru page cites 0 local bodies. | 1 chain / 0 elsewhere |
| 13 | The 0–4 direction numbering is an English wiki convention (ledger dates it 2023-05-20). | **Dated earlier, in Chinese**: the column states 中=0 上=1 右=2 下=3 左=4 on 2021-03-12, two years and two months before Fandom rev 27768. Origin still unknown, because the Progress document's header is a last-edit date. | 2 y 2 m earlier |
| 14 | A non-English body publishes generator-side numbers. | **One does**: nine `eye_group` arrays with byte lengths 112/116/134/116/156/142/135/136/129, base-7 minus one, 5 = line break, −1 = boundary; the arrays are reported incomplete at the tail (Ghidra), and hard-coded, so "no easter egg in the code". | 9 arrays / 1 body |
| 15 | English records where the panels may sit relative to terrain. | **Not in English**: the Korean 2021 post says the messages exist apart from the terrain so may be **inside walls**; wall/terrain appear 0 times in the English Fandom text and in the ja/ko pages. | 0 English mentions |

New ideas (written, not run): **I2248-11** decode the nine published arrays and check that every 5 sits
at a 39-digit row end and every −1 at a boundary (would show the row length is in the data, ~45 min);
**I2248-12** align the blog's arrays 0..8 with the column's 模式1..9 and compare the first 30 values
(would make the Chinese record internally consistent or expose a misordering, ~30 min).

Read this session and not before: the Chinese Ghidra blog, the Russian lore compendium (34,259 chars,
no Eye section), the Chinese BWIKI revision (one 2024-10-29 sync, links stripped), the two Chinese
YouTube re-uploads (no captions), a 2026-03-22 Korean gallery post about the Buried Eye, and the Chinese
author's 60-article list (one eye column). Nothing readable appeared.

## Continuation (third session, 08:59–09:09)

Two rows and one idea were added; the rest of the session's routes answered empty rather than new.
Gathering only: no decode, no measurement, no fit, no Eye input read.

| # | Hypothesis | Result | One numerical line |
| --- | --- | --- | --- |
| 16 | Japanese players have written about Noita outside the wiki. | **They have, and not about the eyes**: note.com returns 60 hits, 26 Noita-titled posts (2020 → 2026-11-20: wand mechanics, Nightmare routes, beginner memos); 9 bodies read whole, keyword counts 謎 4 (all "it is a mystery whether wetness removal helps") / 秘密 0 / 暗号 0 / 眼球 0. Hatena Bookmark: 11 entries total, all review and sale lists. The record previously held no Japanese prose body except a fiction vignette. | 26 titles / 9 bodies / 0 eye posts |
| 17 | The Chinese and Korean developer-blog layers might carry an eye post the English record lacks. | **NOTHING on working APIs**: CSDN returns 201 results for `Noita` (mods, multiplayer sync, seed tools, a Mac guide; none on the eyes) and 1,308 for 眼睛密文, all password-UI articles; Qiita 9 items, all game-dev posts; Zenn 0; GitHub's top 100 `noita` repos include 4 CJK descriptions, none about the eyes. Bilibili's article API stays 412. | 201 / 9 / 0 hits, 0 eye posts |

New idea (written, not run): **I2248-13** — the blog's nine array byte lengths divided into the column's
nine eye counts give 3.003–3.054 bits per eye in all nine groups, and each length sits 0.1–2.5 bytes above
3·count/8; test whether a 3-bit-per-eye base-7 packing with 0–3 bytes of header reproduces all nine
lengths from the published strings (~15–20 min, arithmetic on nine published pairs, no images, no solver).
A fit at ≥4 bits/eye would mean the arrays carry a second per-eye attribute, which changes what
"83 symbols" means.

Nothing readable appeared in this session either. Sources added: S2248-31 (nine note.com bodies);
information: F2248-33 (the Japanese long-form layer exists and is silent); the rest of the session is
recorded as dated negatives and refusals in the note's "Found, not read" and Limits sections.

## Continuation (fourth session, 09:10–09:15)

One venue row, no new source and no new idea. The session asked the Korean and Japanese blog platforms
through their own search endpoints instead of a general engine, which turns three search-engine negatives
into complete-index negatives.

| # | Hypothesis | Result | One numerical line |
| --- | --- | --- | --- |
| 18 | Korean and Japanese blog platforms might carry an eye post that a general engine cannot see. | **NOTHING, body-level**: velog's complete search result for `Noita` is **2** posts, both game-development references (2024-06-10, 2024-08-14); namu.wiki has **no** 눈 메시지 article (404); note.com answers `ノイタ 暗号` 0 and `秘密`/`謎` with 4+4 anime or fiction hits; brunch, Hatena blog search, livedoor blog search and VK refused or served shells; wiki.gg stayed behind Cloudflare. | 2 posts / 0 eye bodies |

Procedural note for a later lane: the Korean Noita posts sit in a general medieval-games DCinside gallery
(`aoegame`) whose **subject search does not index them**, so discovery there must use the recorded post
numbers, not search.

## Continuation (fifth session, 09:17–09:18)

No new source, no item, no idea, and no new hypothesis row. The session spent its two reading minutes on
the only objects the note still listed as open — the Korean wiki.gg page 4085 that a backlink of the eye
page points at — and retried it three ways (`/ko/api.php`, `/ja/api.php` on the same pageid, and
`/ko/rest.php/v1/page/<title>`). All three answered **403** with the same 407 KB Cloudflare interstitial
("Just a second… - wiki.gg"), so the one Korean wiki body that could still matter is **unread**, and it is
unread because of a platform wall rather than because it was skipped. The probe pages were deleted after
their sizes were written down.

For lane 1, nothing changes: the accepted rows are 1–17 above (sessions 1–4) and the carried ideas are
I2248-1..13. The honest headline of the whole step is unchanged: the four-language record is derivative,
the Chinese transcription of 2021-03-12 and the Chinese Ghidra post of 2024-07-20 are its only
non-derivative bodies, and **no readable Eye text appeared in any of the four languages**.

## Continuation (sixth session, 09:20, closeout)

No new source, item or idea. The last two minutes of the reading window went to the two Chinese player
venues the note had not tried — Gamersky's news search (200, 7,723 B, zero `Noita` occurrences) and TapTap's
search (200, 84,405 B JS shell, zero 眼睛) — and both answered empty, which closes the Chinese venue list.

**Final tallies for the step, for the ledger:** 31 logged sources (25 bodies read), 34 information items
F2248-1..34, 13 ideas I2248-1..13 written and none run, reading about 106 minutes of the 120-minute floor
(07:32–09:20), writing and correction about 90 minutes across six sessions. No readable Eye text appeared;
no test, fit, count or measurement was run at any point.
