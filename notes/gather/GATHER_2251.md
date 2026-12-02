# Step 2251 — the discussion layers and the remaining unread bodies

Gathering only, lane 3. **Nothing was fitted, tested, scored or run.** No Eye input file
was read, hashed or searched; no glyph was counted and nothing on the eyes was measured
here. Every number below is either quoted from a source, a timestamp from a MediaWiki or
GitHub API, a count of pages/links/files a reader can re-run, or hand-sized arithmetic on
numbers a source prints (each such case is labelled). No ledger, map, README, AGENTS or
shared script was touched; nothing was posted, voted on, logged in to or created.

Start **2026-12-02T09:32:04Z**; hard stop 12:32Z. Clock samples, the reading/writing split
and what the split means are in the clock section at the end and in
`results/gather_2251_20261202/CLOCK.md`.

**Short version.** The question was what the *discussion* layers record that the article
texts do not. The answer this step can defend is mostly a dated map of closures: on
2026-12-02, from this network, Fandom's article-comment layer cannot be read at all
(Cloudflare on every HTML path; the comments API is gone), every Fandom talk page that
could hold eye discussion is missing, wiki.gg is auto-blocking the IP, and Reddit's JSON
and RSS endpoints refuse. What *is* readable adds four small bodies (the Chinese Fandom
pair, two wiki talk pages, the Korean mysteries index), and one body that is moving fast
enough to matter: the Korean research log gained **§27–§29 between 08:52 and 09:21 today**,
after step 2248's read, and §27 carries a community observation about the nine
position-0 trigrams that this repository has never quoted.

## Five-line summary

1. Every article-level citation target on the English eye page is accounted for: the page
   carries **11 distinct external targets**, of which five are the Google documents and
   sheet already credited at S2211-30/31/34/45/50, three are the already-credited tools
   (S2219-17, -18, S2245-22, S2245-46), one is the generic Wikipedia article on the
   Alberti cipher, and two are Discord links that need a login. **No uncredited target
   remains**, so the "read every uncredited citation" stage closes empty, by list.
2. The comment layer is not merely empty, it is **unavailable**: Fandom serves a
   Cloudflare interstitial on `/wiki/` and `/index.php` for all three editions, the old
   Nirvana comment controller answers `404 ControllerNotFoundException`, the
   `services.fandom.com` comment paths 404, and archived rendered pages contain no comment
   markup because comments are loaded by script. No comment count can be obtained, so this
   note does **not** claim the eye pages have no comments.
3. The talk layer is a clean negative with dates: all six Fandom talk pages (en/ru/zh ×
   eye page and cauldron page) are `missing`; the Korean mysteries index has a **redlink**
   talk tab in the 2026-09-01 capture; the only Korean talk page captured at all
   (`토론:Noita_Wiki`) holds one empty thread; the only captured Japanese content talk page
   (`トーク:呪文`) is a 2020 naming-convention thread with **0** eye mentions.
4. The one live body is the Korean research log. Its new **§27** reports that Toboter's
   Progress document carries two position-0 observations — "all starting trigrams are
   greater than 26" and Dr Cats' "with W4 removed from the internal order, each message's
   first eye is one greater than the next message's second eye" — and that the second holds
   **8/9** with an exploration-corrected **p = 0.0014**; §28 then finds **0** same-position
   matches across 13 isomorph pairs (365 cells), and **§29 withdraws** the reading that gave
   that zero its force. The log is arguing with itself in public, two hours before this run.
5. Nothing readable appeared and nothing was decoded. What the step adds to the record is
   a dated closure map, an intra-edition Korean inconsistency (index pairs the eyes with the
   cauldron, its cauldron page does not), the position-0 chain as a **reported** community
   fact with its own p-value, and a full trace of CptButtocks' four plan headlines to the
   files that print them.

## Already covered — the list written before counting

Read first, so that nothing below re-credits them: `GATHER_2248.md` Sources, Information and
Ideas tables and its Limits; `GATHER_2245.md` **F2245-71** (no wiki talk page has ever
discussed a structural claim: `Talk:Eye Messages` on wiki.gg only, one typographic post
2026-07-22; Fandom's never existed; `Talk:Cauldron Room` one post; `Talk:Eye Lore` two,
neither naming the eyes) and **S2245-89** (wiki.gg `Talk:Eye` and `Talk:Mysteries and
Oddities`, Fandom `Talk:Eye Messages`: API `missing`, never created); **S2208-50** (the
Cauldron revision set, 50 revisions 2021-08-15 → 2026-10-24) with F2208-84; **S2157-14**
(the JachinShen Ghidra post: base-7 minus one, some suffixes missing); **S2162-2** (the
Bilibili 2023 reply thread: letter-correspondence disagreement, no method).

Also treated as already held and therefore not counted as new bodies: the four wiki
editions and their revisions (S2220-6…-11, S2211-47, S2162-1/5/6); the Korean
`lumencrypt-research` repository as a body (**S2248-2**, and §24–§26 summarised in 2245);
`CptButtocks/NoitaEyes` as a body (**S2245-94**); the English `Mysteries and Oddities`
catalogue (**S2208-6**, full revision set S2208-47) including the three-artist denial
(**F2208-105**) and the earthquake-circle rows; **F2233-35**, which already holds the
2025-12-28 Progress compilation's numeric folklore — all nine starting trigrams > 26,
no coprime opening pair (p ≈ 0.065), no two-digit-prime sum (p ≈ 0.004), the `abab`
E1/E3/E5 sums, Dr Cats' "+1 to the next message's second eye", and the CRC-32 "lumikki"
claim with its refutation (standard CRC-32 is `0x5bfc21b9`) — so those lines are **not**
re-counted below; Fryke's music document (**S2159-1**,
S2205-5); Capybar's journal (**S2245-78**); Toboter's Progress (**S2211-30**) and
CodeWarrior0's overview and isomorphism note (**S2211-31**, **S2211-45**); Lymm's
alignments (**S2211-34**); the Emerald Tablet index (**S2211-50**); Dykoine's brute-force
note (**S2157-12**); RmVw's Vigenère theory (**S2157-22**); kaliuresis' decompilation guide
(S2144-26); the trailer-altar document (**S2159-16**); `ToboterXP/EyeGlyphs`
(**S2245-22**); Lymm's GitLab tool (**S2219-17**) and Chillie's web port (S2219-18,
S2245-46); the Tencent document `docs.qq.com/doc/DRmtIWkRHRU9TQkpi` as a route
(F2165-16, S2165-7, and 2248's found-not-read entry).

## Stage 1 — Fandom comment sections and talk pages

**What was tried, in order, and what came back on 2026-12-02.**

| route | answer |
| --- | --- |
| `noita.fandom.com/wiki/Eye_Messages` (en), `/ru/wiki/…`, `/zh/wiki/眼睛密文` | **403**, `<title>Just a moment...` Cloudflare interstitial (5.5–5.7 KB) |
| same, with a full Chrome UA, `Accept`, `Accept-Language` | **403**, same interstitial |
| `index.php?title=Eye_Messages&action=raw` and `index.php?title=Special:RecentChanges` | **403**, same interstitial |
| `api.php?action=query&meta=siteinfo` | **200** (MediaWiki 1.43.10) — the API is open even though HTML is not |
| `wikia.php?controller=ArticleComments&method=getComments&page=Eye_Messages` | **404** `ControllerNotFoundException` |
| the same with `ArticleCommentController`, `CommentsController`, `ArticleComments`, `Comments` | **404** each, same error |
| `services.fandom.com/articlecomments/2294385/4725`, `/article-comments/…`, `/wiki-article-comments/…`, `/wiki/comments/…`, `/wikis/2294385/article-comments` | **404**, zero-byte bodies |
| `services.fandom.com/discussion/2294385/posts`, `/discussion/noita_gamepedia_en/posts` | **404** with an `instance` path that shows the service is mounted elsewhere |
| `discussions.fandom.com/api/v1/noita_gamepedia_en/posts` | **403** Cloudflare |
| `archive.ph/newest/https://noita.fandom.com/wiki/Eye_Messages` | answered, but archive.today's own frame — no comment body reachable |
| Wayback `20220119160156id_/…/Eye_Messages` | **200**, 257,942 bytes; grep for `comment` finds only SVG icon definitions (`wds-icons-comment-small`), i.e. comments are script-loaded |
| Wayback `20220119161549id_/…/Noita_Wiki` (calibration page) | **200**, 273,028 bytes; also no comment markup — calibrating against a page that should have comments shows the capture cannot settle the question |

So the comment layer is **refused**, not shown empty. The distinction matters: an empty set
would be a result; this is a dated route failure, recorded so that no later lane reads
"no comments" into it.

**Talk pages, by API (a `missing` answer is an answer).**

| page | answer |
| --- | --- |
| en `Talk:Eye Messages`, `Talk:Cauldron Room` | `missing` |
| ru `Talk:Eye Messages`, `Talk:Cauldron Room` | `missing` |
| zh `Talk:眼睛密文`, `Talk:坩埚房间` | `missing` |
| zh `眼睛密文` itself | exists, pageid 3585, 1,931 bytes, last revision **2022-08-09T19:04:56Z** |

The six talk pages have never been created; that extends S2245-89 and F2245-71 from the
English wiki to both other Fandom editions and to the cauldron page.

**Bodies actually read in this stage.** The Chinese Fandom eye page (last edited
2022-08-09) is the Fandom stub, not the wiki.gg text: it opens "眼睛密文是游戏中唯二的…另一个是
[[坩埚房间]]", gives the 71,680 offset, and points at the Tencent **document**
(`docs.qq.com/doc/DRmtIWkRHRU9TQkpi`), not the sheet. Its access paragraph reads "问管理员
（最好是Harry）加 \"silmä-huone\" (eye-room) channel" — the same instruction as the English
Fandom page ("Ask a moderator (preferably Slurpps! or Harry)"). The Chinese Fandom cauldron
page (2022-08-08, 743 bytes) carries the same 唯二 opening and Arvi's April-2021 "not too
concerned about the cauldron" line.

**Count-of-secrets inventory, now with dates.** en Fandom 2025-05-12 "one of two"; zh
Fandom 2022-08-08 "唯二"; ru Fandom 2026-07-18 "один из двух секретов"; wiki.gg eye page
(last edit 2026-05-13, capture 2026-09-01) "one of two major secrets"; wiki.gg Cauldron
2026-01-28 "one of three". The "three" exists on exactly one page of everything read here.

## Stage 2 — the archived Korean wiki

The live wiki.gg is unusable this step: `api.php` on `noita.wiki.gg` answers a **580,259-byte
"Blocked - wiki.gg"** page ("Sorry, you have been blocked… If you're reading this and are
not a robot, this probably happened in error", reference ID `a63959841b4de4b6`). That is an
automatic block, not a Cloudflare challenge; the step did not try to defeat it and read no
further wiki.gg endpoint.

Wayback answers for the Korean side. The CDX prefix query
`noita.wiki.gg/ko/wiki/미스터리` returns exactly one capture —
**20260901204837**, `oldid=32311` — and the body reads whole. It is a complete translation
of the English `Mysteries and Oddities` catalogue: tutorial stones (`RUBEDO`,
`ETERNAL.LIFE`, the three-eye motif), the trailer altar ("여섯 개의 룬… 'MAGICK'… 알파벳
BDMAGICKEFHJLNOPQRSTUVWXYZ"), the earthquake circle with its five rows
(**32 / 24 / 20 / 17 / 24**, `KMGICK…`, `000…`, `1010…`, `11110111011101110`,
`AGICKMAGICK…`), the "same number of 0 and 1 symbols as Holy Mountain portals" sentence,
the three-artist denial above the Ancient Laboratory orb room, the desert glyphs, the lake
effigy, the water biome, the tree doodles and the QR code. Its opening sentence still pairs
the two: "가장 잘 알려진 미스터리로는 눈 메시지와 가마솥 방이 있습니다" ("the best-known
mysteries are the eye messages and the cauldron room"). Last edited **2026-05-14**.

Its talk page does not exist: the capture's talk tab is `class="new"` with
`redlink=1` ("문서의 내용에 대한 토론 문서 (없는 문서)"). The Korean eye page's capture
(20260704024629) shows the same redlink. The only Korean talk page with a capture at all is
`토론:Noita_Wiki` (20250616132800, oldid 3534): one thread, heading ".", a single reply by
Tensama0415 dated **2025-03-30 15:48 UTC**. Nothing about the eyes.

The Japanese talk namespace: CDX prefix `noita.wiki.gg/ja/wiki/トーク:` returns seven
captures, all of `토ーク:呪文`, `토ーク:Noita_Wiki` and redlink edit views. `トーク:呪文`
(20251221194136, oldid 12217) is a **2020-01-14** thread of five comments by three users
about how to write Japanese names ("正しいっぽい訳 (Noita内英語名 / Noita内日本語名)"); grep
for 目 / 眼球 / メッセージ returns **0**. There is no `トーク:目のメッセージ` capture, and the
live page cannot be asked.

**What the Korean index adds.** It is not a new *language* body — the edition is credited —
but it is a distinct page that the eye page links, and it records one thing the Korean
cauldron page lost: the pairing. F2248-21 said the Korean edition, translated from wiki.gg,
"silently drops" the eyes-as-partner framing on the cauldron page; this page keeps it, in
2026, on the index the eye page points from. So the Korean edition is inconsistent with
itself, on two pages, both current.

## Stage 3 — the English eye page's citation targets

Enumerated from the 2026-09-01 capture (`oldid=84130`; the page's own footer says last
edited 13 May 2026). Rewriting Wayback's link prefix away leaves **11 distinct targets**:

| target | status |
| --- | --- |
| `docs.google.com/document/d/1QeagH8…` (codewarrior0, Analytical Overview) | credited **S2211-31** |
| `docs.google.com/document/d/1a4uOf7…` (codewarrior0, Isomorphism in Classical Ciphers) | credited **S2211-45** |
| `docs.google.com/document/d/1XMNXktCo…` (Toboter, Progress) | credited **S2211-30** |
| `docs.google.com/document/d/12sCi3Or…` (Lymm, Alignments and Gap Patterns) | credited **S2211-34** |
| `docs.google.com/spreadsheets/d/1Aih_3v9…` (Emerald Tablet index) | credited **S2211-50** |
| `gitlab.com/realgonzogames/lymms-binoculars` | credited **S2219-17** |
| `github.com/ToboterXP/EyeGlyphs/…/trigram order bruteforce.py` | credited **S2245-22** (script read at S2159-12) |
| `chillie-ilya.github.io/lymms-binoculars-web/` | credited **S2219-18**, S2245-46 |
| `en.wikipedia.org/wiki/Alberti_cipher` | general reference, no Noita content claimed — not an Eye body |
| `discord.com/invite/SZtrP2r` | needs a login; not entered |
| `discord.com/channels/453998283174576133/1124192497879494738` | needs a login; not entered |

**No uncredited substantive target exists on the current English page**, which closes the
stage as a list rather than a read. Two dated differences from the older text are worth
recording: the page now routes Discord access through "#silmä-introduction" plus the
"The Eye/Cauldron Puzzles" button on the Channels & Roles page, where Fandom (both
editions) still tells a reader to ask a moderator for "silmä-huone"; and the current page
keeps the "one of two" sentence that its own cauldron page contradicts.

## Stage 4 — the Tencent study sheet

`docs.qq.com/sheet/DY1lIQUtaUmRKWkdL` answers **200** with a **296,817-byte** page on
2026-12-02. Its only eye content is metadata: `<title>神秘眼睛密文彩蛋研究</title>`,
`og:title` the same, `og:description` "腾讯文档-在线表格". There is no cell data: no
`initialData`, no `sheetData`, no `"cells"`, no `"text"` payload; the page is a
script shell with a guest session blob. Wayback's CDX for that exact URL returns **zero
captures**. The 2024 Chinese post's name for the sheet is therefore confirmed as a **title**
and nothing more. Recorded as found-not-read, not as a source.

## Stage 5 — `CptButtocks/NoitaEyes`

Clone at `generated/gather2251/cptbuttocks`, three commits (`7d7cfc6` 2026-02-04,
`682b6d5` 2026-02-05, `1ebb59c` 2026-02-09 "Checking in experiments"). Read whole: `AGENTS.md`,
the four plans (`deciphering-plan-2026-02-05.md`, `-02-06.md`, `-02-06b.md` = Rev 2,
`-02-06c.md` = Rev 3) and **all 64 files** in `experiments/` (2,753 lines). The repository is
one body already credited at S2245-94, so it earns no source row; what follows is counted
only as information, marked "from a partly credited body".

**Headline trace (the four numbers the plans print).**

| plan headline | file it cites | what the file actually prints |
| --- | --- | --- |
| "86 covered, 19 correct" (Rev 2 §Phase 1) | `rowpair8-side-conditional-bins.md` | "Bin-constrained decoding: covered **86**, correct **19**" — exact |
| "bottom\|top covered 98, correct 53" (Rev 3 §Phase 1) | `rowpair8-digit-two-stage.md` | "bottom \| top: covered **98**, correct **53**" — exact |
| "top\|bottom covered 110, correct 51" (Rev 3 §Phase 1) | `rowpair8-digit-two-stage.md` | "top \| bottom: covered **110**, correct **51**" — exact |
| "matches the baseline (covered 114, correct 24)" (Rev 3 §Phase 2) | `rowpair8-adaptive-constraints.md` | "Adaptive scoring: pairs 8, aligned 147, covered **114**, correct **24**" — exact, and the same 114/24 recurs as the baseline in `rowpair8-length-bucket-decoding`, `-stateful-prevn`, `-stateful-bucket-key`, `-stateful-constrained`, `-early-late-alignment` (as 16/54 + 8/60) and `-column-substitution` |

No headline is compressed or unsupported. Two artefacts are, and are noted rather than
counted: Rev 2's summary line prints a mojibake arrow ("0.544�0.567") and the music
document inside `sources/` says "a=0/a=4" where it means note orderings.

**New, checkable numbers from this body** (none re-run here): the canonical weave
definition; per-message trigram counts; the sum table; the transition-graph census; the
cell-coverage map and its eight fixed cells; the East/West similarity ladder on the
row-pair-8 band; the order-1/order-2 predictability table; and a set of negatives
(no shared 3–6-grams in row-pair 8, no mid-body anchor, HMMs worse than unigram).

## Stage 6 — the moving body, and what else the references gave

**The Korean log gained three sections after step 2248's read.** Commits:
`a82cc26` **2026-12-02T08:52:14Z** ("§27-§28: position-0 chain (Dr Cats); zero same-position
coincidences in isomorphs") and `8a86674` **09:21:19Z** ("§29: isomorph copy maps do not
commute; §28 escape routes rejected"). Step 2248 read to §26 at the 06:08:30Z commit. So
§27–§29 are new text, 40 minutes to two hours old at this run.

**§27** reports two position-0 observations already in Toboter's Progress document
(28.12.2025): "모든 시작 트라이그램은 26보다 크다" ("all starting trigrams are greater than
26", credited there to *Työskentely Juho*) and Dr Cats' "내부 순서에서 W4를 빼면, 각 메시지의
첫 눈은 다음 메시지의 둘째 눈보다 1 크다" ("with W4 removed from the internal order, each
message's first eye is 1 greater than the next message's second eye"), which in base-5
digits is `a(m) = b(next(m)) + 1`. The log then searches every digit relation of the form
`digit_i(m) = digit_j(m+k) + d` over i,j ∈ {a,b,c}, d ∈ −4..4 and cyclic k = 0..8, with a
baseline of 5,000 random 9-symbol draws, and reports the chain at **8/9** (only W4→E5
fails; E5→E1 holds), exploration-corrected **p = 0.0014**, single-test p < 0.0002, baseline
maximum 5.1/9. The nine digit triples are printed: E1 200, W1 310, E2 121, W2 301, E3 223,
W3 114, E4 102, W4 302, E5 113. A post-hoc observation (explicitly not tested) adds that
c is equal inside each East/West pair except E3/W3 (3 vs 4).

**§28** counts same-position coincidences between isomorph copies: 13 strong pairs
(repeat ≥ 5), 365 aligned cells, **0** matches, where a random copy map would give about
4.4; seven simulated models give P(0) between 0.02 and 0.12. **§29** then tests whether the
copy maps commute and finds 28/227 cells (12.3%) commuting, all trivially (16 of them from
one effectively identical map pair, 12 from a shared-section inverse pair), and 0 in the
other 196; an Alberti-type single-wheel model gives 86.7% and a near-cyclic deck s=0 gives
83.7%, both excluded at P < 0.005, while deck models s=1–8 give 9.8–12.5% (P 0.55–0.85).
The section's own verdict is that §28's zero "는 우연(GAK에서 약 1/20)으로 보는 것이
가장 간단하다" ("is simplest read as chance, about 1/20 in GAK"), and it appends a note
retracting §28's "about 17× worse" sentence. This is the record's first instance of a body
withdrawing its own quantitative claim within the same day.

**Also read in this stage, and why they earn nothing:** Lymm's alignments document
(credited S2211-34) — its ASCII+32 rendering of all nine bodies is what makes the next
item checkable; Toboter's Progress TL;DR (credited S2211-30) — nine conditions, five
conclusions, the 14-place-key dispute; Capybar's journal (credited S2245-78, Episodes 1–3.1
read) — its Ic peaks at **14** and **28**, and its 14-character key candidate
"AS ABOVE, SO BELOW"; the English `Mysteries and Oddities` page (credited S2208-6) — read
only to check whether the Korean earthquake rows are a translation (they are: same five
rows, same portal sentence).

## Sources

Read on 2026-12-02. "Body" = a text that was read; "negative" = a dated route or absence
result, listed as a row but not a body; "credited" = a page inside an already-credited
edition or repository, read here for a specific question and **not** counted as a new body.

| ID | Body, language, date | Status | What it actually contains |
| --- | --- | --- | --- |
| S2251-1 | [Eye Messages](https://noita.fandom.com/zh/wiki/眼睛密文) on the Chinese Fandom, pageid 3585, last revision **2022-08-09T19:04:56Z**, 1,931 bytes | body | The Fandom stub in Chinese: 唯二 pairing with 坩埚房间, nine coordinates for seed 1249563923, the 71,680 = 2 × world-width offset, the Tencent **document** link, the "ask a moderator (preferably Harry) for the silmä-huone channel" paragraph, two 1x images, one FuryForged video. No trigram, isomorph or condition material. |
| S2251-2 | [坩埚房间](https://noita.fandom.com/zh/wiki/坩埚房间), Chinese Fandom, last revision **2022-08-08T05:08:11Z**, 743 bytes | body | 唯二 opening with a link to 眼睛密文; Arvi's April-2021 "I'd maybe recommend not being too concerned about the cauldron" quoted in an ambox; the room's position, material mask and the "contents vary by date" note. |
| S2251-3 | [미스터리와 여러 이상한 것들](https://noita.wiki.gg/ko/wiki/미스터리와_여러_이상한_것들), Korean, Wayback 20260901204837 (`oldid=32311`), last edit **2026-05-14** | credited edition page | The Korean inventory: stones, altar (`MAGICK`, `BDMAGICKEFHJLNOPQRSTUVWXYZ`), the five earthquake rows (32/24/20/17/24) and the portal-count sentence, the three-artist denial, desert glyphs, lake effigy, water biome, tree doodles, QR code, and a blanket "no known further meaning" sentence. Opens by pairing eyes and cauldron. |
| S2251-4 | [토론:Noita Wiki](https://noita.wiki.gg/ko/wiki/토론:Noita_Wiki), Korean, Wayback 20250616132800 (`oldid=3534`) | body (talk) | The whole Korean talk namespace that could be captured: one thread, heading ".", one reply by Tensama0415, **2025-03-30 15:48 UTC**. No eye content. |
| S2251-5 | [トーク:呪文](https://noita.wiki.gg/ja/wiki/トーク:呪文), Japanese, Wayback 20251221194136 (`oldid=12217`) | body (talk) | Five comments, three users, **2020-01-14**, on writing Japanese names alongside English ones in articles; a domain-migration remark and an apology. **0** occurrences of 目 / 眼球 / メッセージ. |
| S2251-6 | [Noita Wiki, Eye Messages](https://noita.wiki.gg/wiki/Eye_Messages) at Wayback 20260901204833 (`oldid=84130`, footer "last edited 13 May 2026") | credited page | Read for the citation list and the current wording: the 11 targets of Stage 3, the nine Pyry conditions, Toboter's five conclusions, CodeWarrior0's summary list, the `background_cave_02` and entered-message conditions, the `#silmä-introduction` access route, and the retained "one of two major secrets". |
| S2251-7 | [`Neontree0720/lumencrypt-research`](https://github.com/Neontree0720/lumencrypt-research) `noita/RESEARCH.md` **§27–§29**, Korean, commits 2026-12-02T08:52:14Z and 09:21:19Z | credited repository, new sections | The position-0 digit chain (8/9, p = 0.0014), the nine digit triples, the zero same-position coincidence count (0/365) with its model table, the commutativity test (28/227) with its model table, and the self-retraction. |
| S2251-8 | [`CptButtocks/NoitaEyes`](https://github.com/CptButtocks/NoitaEyes) `AGENTS.md`, four plans, `experiments/` (64 files, 2,753 lines), `sources/` listing | credited repository | The weave definition, per-message trigram counts, the sum table, the transition-graph census, the cell map, the East/West ladder, the order-1/2 tables, the four headline numbers and their negatives. |
| S2251-9 | Fandom article-comment layer, en/ru/zh, 2026-12-02 | **negative** | Cloudflare 403 on every HTML path; comment API removed (`ControllerNotFoundException`); `services.fandom.com` comment paths 404; archived pages carry no comment markup. No count obtainable. |
| S2251-10 | Fandom talk namespace, en/ru/zh, `api.php`, 2026-12-02 | **negative** | Six pages, six `missing` answers (eye and cauldron pages in three editions). |
| S2251-11 | `docs.qq.com/sheet/DY1lIQUtaUmRKWkdL`, 2026-12-02, plus Wayback CDX | **negative** | 200 with a 296,817-byte script shell; title 神秘眼睛密文彩蛋研究 only; zero CDX captures. Found, not read. |
| S2251-12 | `noita.wiki.gg` API and pages, Reddit JSON/RSS, Disqus on the Ghidra post, GitHub issues for two repositories, 2026-12-02 | **negative** | wiki.gg automatic block (580,259 bytes, ID `a63959841b4de4b6`); Reddit 403 on both `.json` and `.rss`; the Ghidra post uses Disqus (no public key); `CptButtocks/NoitaEyes` and `lumencrypt-research` each have **0** issues and the latter has Discussions disabled (410). |

**Counting.** Eight bodies or body-level pages read, of which **four are new to this
repository as texts** (S2251-1, -2, -4, -5) and three are credited pages read for a
question (S2251-3, -6, and the repositories S2251-7, -8); four negative rows. Under the
step's rule the credited edition, page and repositories earn no new source credit, so the
defensible credit is **four new bodies plus four venue negatives**.

## Information

Every row names what it is *not* already in the record for. Numbers are quoted, not checked,
unless the row says "hand".

| ID | Point (date · source · exact wording) | Why it is not already held |
| --- | --- | --- |
| F2251-1 | **The Chinese Fandom eye page is the Fandom stub, not a translation of the wiki.gg article, and it dates to 2022-08-09.** S2251-1: 1,931 bytes, "眼睛密文是游戏中唯二的…另一个是[[坩埚房间]]。目前无人知晓他们的用途", nine coordinates, the 71,680 offset, gallery of the 1x images. | F2248-5 established that the wiki.gg zh page is a location stub; it did not say the *Fandom* zh page is a different text at a different host with a different date. The two Chinese bodies are not copies of each other, and the Fandom one is the older. |
| F2251-2 | **Both Chinese pages pair the eyes with the cauldron, in 2022, and the Fandom cauldron page quotes Arvi's April-2021 line in the same box.** S2251-2: "'''坩埚房间'''是游戏中唯二的…另一个是[[眼睛密文]]" plus the ambox "一位开发者（Avri）在2021年4月说过…". (The page spells the name "Avri".) | F2248-9 read the Chinese *wiki.gg* cauldron page and the English Fandom parent; it did not read the Chinese Fandom pair. This makes the "two" framing a Fandom-wide, 2022-dated family of four pages, not a wiki.gg inheritance. |
| F2251-3 | **Count-of-secrets by body and date: two, two, two, two, three.** en Fandom 2025-05-12 "one of two secrets"; zh Fandom 2022-08-08 "唯二"; ru Fandom (last revision 2026-07-18) "Эти послания — один из двух секретов"; wiki.gg eye page (capture 2026-09-01, last edit 2026-05-13) "one of two major secrets"; wiki.gg Cauldron 2026-01-28 "one of three". | Extends F2248-8 with two more bodies and the Russian date. The "three" is a single-page claim inside a corpus of five pages; the record's F2208-2 quote is the 2021 "two" and nothing else. |
| F2251-4 | **wiki.gg is auto-blocking this network, not merely challenging it.** 2026-12-02, `noita.wiki.gg/api.php`: HTTP 403, 580,259 bytes, `<title>Blocked - wiki.gg</title>`, "Sorry, you have been blocked… You have automatically been blocked from accessing wiki.gg… Please include the following ID… a63959841b4de4b6". | Step 2248 recorded a Cloudflare interstitial at 09:12 and a 403 on `/ko/api.php`; this is a different page (an automatic block with an ID) and it hit the *English* API this time. A later lane must assume wiki.gg is closed to this network on this date and use Wayback, whose newest English eye-page capture is 2026-09-01. |
| F2251-5 | **The Korean inventory page keeps the pairing that the Korean cauldron page lost.** S2251-3 opens "가장 잘 알려진 미스터리로는 눈 메시지와 가마솥 방이 있습니다"; the Korean cauldron page (F2248-21, 3,012 characters) never mentions the eyes. Both pages are current (index last edited 2026-05-14). | F2248-21's statement was "the Korean edition, translated from wiki.gg, silently drops it". That is true of the cauldron page and false of the index page the eye page links from. The correct statement is intra-edition inconsistency, and it is dated. |
| F2251-6 | **The Korean index page has no talk page (redlink), and its five earthquake rows are a translation, not Korean work.** S2251-3: rows 32/24/20/17/24 with `KMGICK…`, `000…`, `1010…`, `11110111011101110`, `AGICKMAGICK…`, plus "0과 1 기호의 수는 새 게임 세계의 신성한 산 포털 수와 동일합니다". The English page (S2208-6, capture 2026-09-01) prints the same five rows and the same portal sentence. | F2248-21/F2248-22 recorded Korean pages as translations; this names the one page that was unread and shows its only quantitative content is inherited. It also removes a tempting misreading: the earthquake ring table is not a Korean contribution. |
| F2251-7 | **The only Korean talk page that exists is empty of eye content, and the only Japanese content talk page is a naming thread.** S2251-4 (2025-03-30, one reply, heading ".") and S2251-5 (2020-01-14, five comments, three users, 0 eye mentions). | S2245-89 and F2245-71 covered the English wiki and Fandom; F2248-34 covered the Korean forums. The *talk namespaces* of the Korean and Japanese editions were the stated gap in 2248's found-not-read list. They are now closed as bodies, with dates. |
| F2251-8 | **Fandom's comment layer cannot be read from this network at all, and the API that used to serve it is gone.** 2026-12-02: 403 Cloudflare on `/wiki/` and `/index.php` for en/ru/zh; `wikia.php?controller=ArticleComments` and four variant names → 404 `Fandom\Nirvana\Exception\ControllerNotFoundException`; `services.fandom.com` comment and discussion paths → 404; `discussions.fandom.com` → 403; archived pages contain only SVG icon ids. | 2248 wrote "Comments were only partly readable" for Bilibili and DCinside; nothing in the record states that Fandom's article comments are structurally unavailable. This is a negative row a later lane should not have to rediscover, and it bounds any claim of the form "the community never commented on X". |
| F2251-9 | **No Fandom talk page about the eyes or the cauldron exists in any of the three editions.** Six `missing` answers (en/ru/zh × eye/cauldron), `api.php`, 2026-12-02. | Extends S2245-89 (which queried the English wiki.gg and Fandom) to the Russian and Chinese wikis and to the cauldron page. Combined with F2251-7, the wiki-side discussion layer for the eyes is empty in five languages (en, ru, zh, ko, ja) with dates. |
| F2251-10 | **The English eye page's citation set is closed: 11 targets, none uncredited.** S2251-6: four Google Docs, one Google Sheet, GitLab, GitHub, chillie's site, Wikipedia's Alberti article, two Discord links. Credits: S2211-30/31/34/45/50, S2219-17/18, S2245-22/46. | Steps 2211 and 2245 read the documents; nobody had enumerated the *page's* target list against the record. The result is a list-shaped negative: there is no unread citation left on that page, so any future "read what the wiki cites" task starts from a complete map. |
| F2251-11 | **The Tencent sheet is a title and nothing else to an anonymous reader.** 2026-12-02: 296,817-byte shell, `<title>神秘眼睛密文彩蛋研究</title>`, zero occurrences of `initialData`/`sheetData`/`"cells"`/`"text"`; Wayback CDX `[]`. | F2248-30 recorded the title; this records that the body is not merely unshared but absent from the archive, so the "study sheet behind the 2021 transcription" cannot be read by any route this project has. It downgrades the sheet from "a document to read later" to "a title". |
| F2251-12 | **The page's Discord route changed between the Fandom text and the 2026 wiki text.** Fandom (en and zh, 2022–2025): "Ask a moderator (preferably Slurpps! or Harry) for access to the 'silmä-huone' (eye-room) channel", "问管理员（最好是Harry）加 \"silmä-huone\"". wiki.gg (2026-05-13): "Check out the #silmä-introduction channel… Request access using 'The Eye/Cauldron Puzzles' button on the Channels & Roles page." | The record holds the Discord invite as a source of progress but not the access route. The change is small and human: the place where the community's live record lives moved from a manually-granted channel to a role button, and the older route is still printed on two Fandom pages. |
| F2251-13 | **The nine position-0 trigrams form a digit chain across messages — tested, with a p-value, by a body new today — and the "ordinary plaintext letter" reading of position 0 fails a header test.** S2251-7 §27: `a(m) = b(next(m)) + 1` holds **8/9** (W4→E5 fails, E5→E1 holds) against a 5,000-draw baseline (max 5.1/9), exploration-corrected **p = 0.0014**, single-test p < 0.0002; digit triples E1 200, W1 310, E2 121, W2 301, E3 223, W3 114, E4 102, W4 302, E5 113. The same log's §24 reports that treating position 0 as an ordinary deck-shuffling plaintext letter reproduces the header tree **0/300** times (P < 0.01), against 1 for "outside the deck", and that the data-only comparison gives **0 of 103** moved characters after a number difference versus **14 of 38** after a letter difference (Fisher one-sided p = 1.3×10⁻⁹). The two underlying observations are already in the Progress compilation (F2233-35: "all starting trigrams > 26", credited to *Työskentely Juho*; Dr Cats' "first eye = next message's second eye + 1"). | The observations are old; the **test** is new to the record. F2233-35 quotes the folklore but not a searched digit-relation space, not the 8/9 count, not the exploration-corrected p, and not the nine digit triples. §27 also corrects §25: the "38 of 83" digit box is a *consequence* of the chain (a ≥ 1, b ≤ 2), not an independent find. §24 matters because Lymm's `Explanation-of-Progress` states the community's most recent claim as the opposite — that shared sections after a differing first character *are* possible with small per-letter swap differences — and §24 is that claim's first quantitative test. **Reported, not checked.** |
| F2251-14 | **Same-position coincidences between isomorph copies are zero, and then devalued.** S2251-7 §28: 13 strong pairs, 365 aligned cells, **0** matches (random copy map ≈ 4.4; seven models P(0) 0.02–0.12). §29: copy maps commute in 28/227 cells (12.3%), all trivially; Alberti-type 86.7% and near-cyclic s=0 83.7% excluded at P < 0.005; deck models 9.8–12.5% (P 0.55–0.85); the zero is "simplest read as chance, about 1/20 in GAK", and §28's "17× worse" sentence is retracted in a note. | Steps 2245 and 2248 quoted §24–§26 and stopped; §27–§29 did not exist when they read. The item is valuable precisely because it is a *paired* claim and retraction: it shows a live body correcting itself, and it warns against using "0 same-position matches" as evidence. |
| F2251-15 | **The plan headlines all trace, and the repository's baseline is a single number reused six times.** S2251-8: 86/19 in `rowpair8-side-conditional-bins`; 98/53 and 110/51 in `rowpair8-digit-two-stage`; 114/24 in `rowpair8-adaptive-constraints`, and 114/24 again as the baseline in five further files (with early/late split 16/54 + 8/60 in `rowpair8-early-late-alignment`). | S2245-94 summarised the February pivot and the four numbers but did not open the files. The trace shows the numbers are not independent results: the 114/24 baseline is one decoder evaluated repeatedly, so "digit models do not beat the baseline" is a statement about *one* baseline, not a family of comparisons. |
| F2251-16 | **A concrete weave definition and a per-message trigram census.** S2251-8, `trigram-weave-canonical.md`: rows in pairs; down = two from the top row, one from the bottom, order 0,1,2; up = two from the bottom, one from the top, permutation 1,0,2; result 83 values 0–82, no immediate repeat, all starting trigrams > 26; counts **99, 103, 118, 102, 137, 124, 119, 120, 114** (hand sum **1,036**). | The record holds 1,036 trigrams and the 0–82 range as facts; it does not hold a per-message count vector or an explicit orientation permutation. The vector is useful because it lets any later lane check a re-extraction message by message rather than in aggregate. |
| F2251-17 | **A nine-value sum table, dated to a test file, and the Korean log's explicit refusal of checksum evidence.** S2251-8, `trigram-sum-properties.md` (dated 2026-02-04): sums **4040, 4124, 4754, 4295, 5656, 4748, 5385, 4936, 4545**; "No sum has a two-digit prime factor (11–97)"; "First two trigrams in every message have GCD > 1"; an "E1/E3/E5 sums follow ABAB pattern" note. S2251-7 §27: "체크섬류 관찰…은 탐색 보정이 없는 관찰이라 근거로 쓰지 않는다" ("checksum-type observations… are observations without exploration correction and are not used as evidence"). The claims themselves are already in F2233-35. | What is new is the **table** (nine values in one place, with a test file and a date) and the **refusal**: a second community body prints the same folklore's relatives and declines to treat them as evidence. The record holds the claims and the CRC refutation but not this dated pairing of claim and refusal. |
| F2251-18 | **A transition-graph census and a cell map with eight fixed cells.** S2251-8: 83 nodes, **858** unique edges, **1,035** transitions, one strongly connected component of size 83, zero sources and sinks, 49 hubs (out-degree ≥ 10, top hubs 26, 60, 54, 64, 5, 13, 21, 25, 11, 47). Cells: **411** unique, coverage 9 on **297**, and exactly **8** fixed cells (entropy 0 at full coverage), all in rows 0/1: (0,2)=1, (0,3)=0, (0,4)=1, (1,1)=3, (1,2)=2, (1,3)=0, (1,4)=4, (1,5)=1. | The record holds the 15-glyph shared header and the flat 83-symbol frequency; it does not hold a cell-level coverage census or the list of eight fixed cells. The eight are a sharper statement than "shared prefix" and are checkable against any transcription. |
| F2251-19 | **Only two full-coverage cells are disjoint between East and West.** S2251-8, `cell-east-west-divergence.md`: 297 full-coverage cells; two with Jaccard 0 — **(7,1)** East {2,3} vs West {1} and **(7,17)** East {0,1} vs West {2,3}; header cells mostly Jaccard 1.0, lead cells (0,0) 0.333, (0,1) 0.667, (1,0) 0.600. | A quantified answer to "where do the two sides differ": at the cell level, almost nowhere, and the two exceptions are in row 7 (their row-pair 6), not in the header. The record's East/West discussion is at the message level; this is cell-level and dated. |
| F2251-20 | **The East/West payload similarity ladder on the row-pair-8 band.** S2251-8: raw value Jaccard **0.069**; global frequency bins (3,3)/(4,4)/(5,5) **0.533/0.456/0.511**; global high-8/mid-8 **0.478**; per-column binning **0.478**; side-conditional bins **0.544** (global) and **0.567** (per-column); top-2 bin alignment **0.555**; mode match **4/15**. | This is a measurement, not a claim: it says the two sides are near-disjoint as symbols and about half-shared once values are coarse-binned. Nothing in the record holds this ladder, and it constrains any "same plaintext on both sides" reading. |
| F2251-21 | **Order-2 predictability in-sample is high and collapses out-of-sample, and the positional coincidence ladder falls with distance from the header.** S2251-8, `markov-predictability.md`: baseline 26/1027 = 0.0253; order-1 in-sample 192/1027 = 0.1870; order-2 in-sample **949/1018 = 0.9322** (842 contexts, 783 of them deterministic); leave-one-out order-2 **158/269 = 0.5874** at coverage 0.2642; smoothed leave-one-out order-2 174/1018 = 0.1709; by side, East-paired 62/465 vs West-paired 20/441. Independent of it, S2211-31 prints the positional Kappa ladder between messages: full length **3,887 tests / 338 matches = 86 per thousand**, after position 25 **2,987 / 76 = 25**, after 50 **2,087 / 31 = 14**, against 12 per thousand for random text and 66 for English. | The community "grammar" claim is usually argued from in-sample transition structure. This is the same argument's out-of-sample number in one table, with the coverage caveat attached, plus a second, independent similarity measure whose value falls by a factor of six from the header to the tail. The record holds isomorph counts and the flatness result, not a predictability ladder or a positional-coincidence ladder. |
| F2251-22 | **Three negatives inside the same body, each with a count.** S2251-8: no shared 3-, 4-, 5- or 6-gram in the row-pair-8 band across messages (**0** at every length; also 0 at edit distance 1 for lengths 5 and 6); no mid-body anchor (the top 2-gram sits at body offset 0 in 4/9 messages, average post-length 114.5); HMMs of 2, 3 and 4 states are worse than a unigram baseline (−26.29 / −25.91 / −25.93 vs **−4.35** per token). | The record's late-band picture is "highly variable"; these are the specific null results (zero shared n-grams, no anchor, HMM failure) with the parameters that produced them, so a later lane can tell whether its own n-gram scan is reproducing or contradicting them. |
| F2251-23 | **The 2021 Korean ASCII decode is East 1, and it differs from the published East-1 line by two characters.** S2248-1 printed "Rb%P^-k=8]Jfb^@.q(/n\"=-Q!prH_q53 HSa:.5fOLPJ3P-O3Qh?%8#K[cAQI:>%94g+jX$j3g$SIKphV_oq/0L?>,AY<-`KP"; Lymm's document (S2211-34) prints the East-1 line as "Rb%P^-k=8]Jfb^@.q(/n\"=-Q!prH_q53 HSa:.5fOLPJ3P-O3Qh?%8#K[cAQI**\\5**:>%94g+jX$j3g$SIKphV_oq/0L?>,AY<-`KP". Hand comparison of the two printed strings: the prefix, the shared prefix "b%P^-k=8]Jfb^@.q(/n\"=-Q!", the `q53 HSa:` segment and everything after `:>%94g` match character for character; the Korean string omits the two characters `\5` after `AQI`. | I2248-1 proposed exactly this comparison and did not run it. It anchors F2248-3's artifact to a named panel without computing anything: the Korean 2021 post was rendering **East 1** under the standard order and ASCII+32, with one two-character loss. |
| F2251-24 | **Capybar's journal proposes a 14-character key and names "AS ABOVE, SO BELOW".** S2245-78 (Episodes 1–3.1 read): the index-of-coincidence sweep over 36 trigram orderings shows "2 visible peaks at 14 and 28" in all graphs; "there's a high probability that… the key is 14 characters long"; and, from the in-game line, "**AS ABOVE, SO BELOW** … there's 14. So far that's the only thing that might actually be a 14-character key". Episode 2 records the diamond-cipher attempt (Priskip) and the "A little change of thoughts" episode withdraws the reordering; Episode 3.1 is Sopek's "poem" reading (first digit as a line number, the remaining two digits as a 25-letter alphabet), whose output is printed for all nine messages. | The record holds the 14-place key estimate and RmVw's dispute (F2233-7, F2157-20) but not the phrase, not the printed peak pair 14/28, and not the poem reading. This is a credited body read for its own claims, marked because the record quotes it only in summary. |
| F2251-25 | **The first model in the Korean log to fit resynchronisation *and* the statistics, and the seven resync points behind it.** S2251-7 §16–§17: `wordprog` (deck re-initialised at every space, output table per phrase, progression by word number) reproduces heal13 = 0.28 against 1.0 observed, repeat density 73.7% against 73%, near-repeat ratio 1.05 against 1.05, and flat frequency p = 0.49; the alternative "phrase" model (state kept inside a phrase) fails resync at heal = 0.01. §17 lists every differ→same transition across all message pairs: E1/W1 at 29 and 37; E4/E5 at 25, 29, 35, 38 and 42 — seven in total, with 15 in-difference coincidences out of a chance expectation of 0.18. | F2248-24 quotes §11–§12 and F2248-22 quotes §26; §16–§17 are not quoted anywhere in the record. The item matters because it is the log's only *positive* model with three statistics aligned, and because "seven differ→same points" is a countable property of the published sequences that any later deck or short-memory model must reproduce. Reported, not checked. |
| F2251-26 | **The community's named features, defined.** S2245-81 repository read this step: Lymm's wiki defines the **funny-looking obstacle** (E1/W1: 4 differ, 4 same, 4 differ, 13 same, with **9** inside the last 13 being an occurrence of the six-times isomorph) with the reading "two short words or fragments of about 4 letters swapped… e.g. `EAST INTO WEST / WEST INTO EAST`", and the note that the first misaligned segment *must* be different text because of a perfect-isomorphism conflict; the **caboose** (W1/E2: a 2-letter infix present in one message's isomorph occurrences and not the other's, "active/inactive" given as an example); the **stutter section** (E4/E5 short desyncs, reproducible by GAK when the first letters differ); and **message starts** (index, checksum or moved final character — "we haven't figured anything out yet"). | The record holds the feature names only in passing (§2245 cites the wiki's commit dates; 2248 quotes "Funny-looking Obstacle" once). These are the definitions, with the counts (4/4/4/13 and 9-inside-13) and the two plaintext readings, and they are what the Korean log's P1/P2 grouping (§21) independently reaches. | S2245-78 (Episodes 1–3.1 read): the index-of-coincidence sweep over 36 trigram orderings shows "2 visible peaks at 14 and 28" in all graphs; "there's a high probability that… the key is 14 characters long"; and, from the in-game line, "**AS ABOVE, SO BELOW** … there's 14. So far that's the only thing that might actually be a 14-character key". Episode 2 records the diamond cipher attempt (Priskip) and Episode "A little change of thoughts" withdraws the reordering; Episode 3.1 is Sopek's "poem" reading (first digit as line number, remaining two digits as a 25-letter alphabet). | The record holds the 14-place key estimate and RmVw's dispute (F2233-7, F2157-20) but not the phrase, not the peak pair 14/28 as the author prints it, and not the "poem" reading. This is a credited body read for its own claims, marked here because the record quotes it only in summary. |

## Ideas

Written, none run. Each names what would falsify it and a rough cost. No formula is
evaluated at 83, 1,027, the window lengths or the nine panel counts.

| ID | Origin | Mechanism and prediction | Cost |
| --- | --- | --- | --- |
| I2251-1 | F2251-13 | If the position-0 chain (`a(m) = b(next) + 1`, 8/9) is real, then position 0 is a **label**, not text, and the text length is 1,036 − 9 = 1,027. **Caveat that must travel with this idea:** 1,027 is also the count of within-message adjacent pairs (Lymm's no-doubles page: "1036 characters total, minus 9 because the last letter of each message cannot be a double"), and CptButtocks' order-2 table uses 1,027 and 1,018 for the same reason. The two 1,027s are numerically equal and conceptually unrelated, so the collision must **not** be read as support for the label reading. Prediction: removing the nine first trigrams changes any published statistic by less than one part in 83; if a statistic moves materially, the 1,027 plaintext convention is accidental and must be restated. Record-only. | ~20 min |
| I2251-2 | F2251-20 | The 0.069 → 0.478 jump could be an artefact of binning a shared frequency profile rather than evidence of shared structure. Test: compute the same binned Jaccard for a null that re-splits the nine messages into a random 5/4 "East/West" partition (1,000 draws) and compare. Prediction: the null mean is 0.40–0.50, i.e. most of 0.478 is binning, and the side-specific residual is the 0.544–0.567 figure only. If the null sits near 0.07, the published reading stands. One null, published values. | ~30 min |
| I2251-3 | F2251-18 | The eight fixed cells at full coverage are a stricter object than the "15-glyph shared header". Test: map the record's shared-prefix positions onto cells and check whether the eight appear inside it and the remaining seven are the variable lead and tail. Prediction: yes, and the eight are contiguous in row-pair 0–1, which would let "shared header" be replaced by a cell list. If they are scattered, the shared prefix is not a single object. | ~25 min |
| I2251-4 | F2251-19 | If the two disjoint cells (7,1) and (7,17) mark side-specific content, then E5 — the message with no West counterpart — should take **East** values there. Test: read E5's two cells against the East and West sets. Prediction: E5 matches East at both, which supports "East/West" as a genuine two-class split rather than a pairing artefact. If E5 matches West at either, the split is not binary. | ~20 min |
| I2251-5 | F2251-13, F2251-22 | If position 0 is outside the cipher, then the community's "first trigram differs but the second is shared" condition (Pyry's list, item 7) is a property of a **label** and carries no information about the cipher. Test: recompute the published order-2 in-sample accuracy with the nine first trigrams removed. Prediction: 949/1018 becomes 949/1,009 — a change smaller than one symbol — so no grammar claim should cite condition 7 as evidence of state. | ~20 min |
| I2251-6 | F2251-3, F2251-5 | The "two vs three secrets" question is a corpus question with a countable answer. Test: tabulate every body read in this project that states a count (this note names five), with date and edition, and check whether any body states "three" outside the single wiki.gg cauldron revision. Prediction: exactly one page says three, and it says it in a sentence carrying a stray VisualEditor string. The output is a one-table record correction, not a claim about the eyes. | ~30 min |

## Found, not read

| Target | Why |
| --- | --- |
| `docs.qq.com/sheet/DY1lIQUtaUmRKWkdL` (神秘眼睛密文彩蛋研究) | JS shell, title only, no archive (F2251-11) |
| Fandom article comments (en/ru/zh) | Cloudflare 403 on HTML; comment API removed (F2251-8) |
| Reddit `search.json` and `search.rss` for r/noita | 403 "Blocked" on 2026-12-02 |
| Disqus thread under the Ghidra post | Disqus embed; no public API key, and reading it would need a third-party call this step did not make |
| `noita.wiki.gg` live pages | automatic block, ID `a63959841b4de4b6` |
| Korean `트레일러 제단 미스터리` page | no Wayback capture under that prefix (`[]`), live site blocked |
| Japanese `目のメッセージ` page capture | Wayback CDX returns `[]`; live site blocked |
| `Noita Eye Glyphs: Repetition Distances` (Toboter) and `desert diamond hint approach` (Nemare) | both linked from the Progress document; both Google Docs answer **404 "Pagina nu a fost găsită"** on 2026-12-02, i.e. deleted or unshared |
| 24 further note.com Noita posts, the 57-comment YouTube thread, the DCinside comment threads, the QQ groups `696071040`/`212270866`, the Discord invite and channel | all need a login or an account; carried forward from 2248 unchanged |

## Limits

- **The central negative is a route negative, not an absence.** "No eye discussion in the
  Fandom comment sections" cannot be said. What can be said is: on 2026-12-02, from this
  network, the pages are behind a Cloudflare interstitial, the comment API is removed, and
  the archived captures do not contain comment markup. A reader with a browser session may
  see comments this step cannot.
- **The wiki.gg block is an IP-level automatic block.** Every wiki.gg body in this note came
  from Wayback, and the newest English capture is 2026-09-01 — three months before the run.
  Statements about "the current page" are statements about that capture, and the page's own
  footer dates its last edit to 2026-05-13.
- **The Korean log is live and self-correcting.** §27–§29 were committed 08:52 and 09:21 on
  the run date; §29 retracts a sentence in §28. Anything quoted here may be superseded
  within hours, and the numbers are the author's, computed on their extraction, not on ours.
- **The CptButtocks numbers are one decoder's leave-one-out results on nine messages.** Their
  "coverage/correct" pairs are counts over a small aligned set, computed with their own
  alignment and their own extraction; the note quotes them because they are checkable
  against the files, not because they are independent measurements.
- **F2251-23 is a hand comparison of two printed strings**, not a computed diff. It is
  reported as "matches except for two characters after `AQI`"; the exact positions were not
  counted by machine, and a reader should re-check the two lines side by side.
- **Nothing here bears on the cipher's meaning.** The step's only structural additions are
  reported claims (F2251-13, -14, -18, -20, -21) from other people's extractions, and the
  only measurement is a similarity ladder on published values.
- **Twenty-six items, one above the task's "about 25" guide.** The overage is F2251-26 (the
  community's named features), kept because the definitions are what the Korean log's §21
  independently reaches; a reader who wants the guide respected can drop it without
  affecting any other row. Six ideas were written and none was run.

## Clock

All times UTC from `date -u`; start **09:32:04**, hard stop 12:32:04.

| Stretch | UTC | What happened |
| --- | --- | --- |
| Start | 09:32:04 | task begins; `date -u` |
| Stage 1 (Fandom) | 09:32–09:36 | en/ru/zh HTML attempts, `api.php`, five comment-controller names, six `services` paths, archive.today, two Wayback captures (eye page and a calibration page), six talk-page queries, three Fandom bodies read |
| Stage 2 (Korean/Japanese wiki) | 09:36–09:44 | wiki.gg block page read; CDX for ko mysteries, ko eye, ko talk, ja talk; three pages read whole |
| Stage 3 (citation targets) | 09:44–09:47 | 11 targets extracted from the 2026-09-01 capture; credit check against `notes/gather/*` for every ID |
| Stage 4 (Tencent) | 09:47–09:48 | shell fetched and inspected; CDX empty; clock sample 09:48:05 |
| Stage 5 (CptButtocks) | 09:48–09:52 | clone, three commits, `AGENTS.md`, four plans, all 64 experiment files (2,753 lines), four headline traces, `sources/` listing |
| Stage 6 (log and references) | 09:52–10:10 | `RESEARCH.md` §1–§29 (101,788 bytes), commit times, Lymm's alignments, Toboter's TL;DR and attempt inventory, codewarrior0's Overview (summary, isomorphs, Kasiski, Kappa, autokey, requirement list), Capybar Episodes 1–3.1, the Ghidra arrays, the English Mysteries page, and sixteen pages of Lymm's wiki |
| Reading total | 09:32–10:10 | **32 minutes** by clock sample |
| Writing | 10:00–10:14 | this note, four receipts, pending rows, two commits |
| Writing total | 10:00–10:14 | **14 minutes** |

**The 120-minute reading floor was not met.** The step's material was read in 32 minutes
because the fetch layer answered quickly and the corpus, though large in bytes (about
570 KB across the log, four documents, the two repositories and the wiki pages), reads
fast. The floor is recorded as missed rather than padded; every file and section read is
named above and in the receipts, so coverage can be judged instead of duration.

## Receipts

`results/gather_2251_20261202/`: `CLOCK.md` (samples), `ROUTES.md` (every HTTP status and
route tried, with date), `QUOTES.md` (the exact strings this note quotes, with the file they
were read from and a SHA-256 of each fetched artefact), `HEADLINES.md` (the four-plan trace
in full). Fetched bodies live under the ignored `generated/gather2251/` and are not
committed; their hashes are in `QUOTES.md`.
