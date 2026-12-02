# Step 2248 — clock, reading and writing split

All times UTC, read with `date -u`. Machine: the owner's Mac mini, lane 3 clone
(`~/code/NoitaEyePuzzle-lane3`). No sleep events; the task's three-hour limit is wall clock,
07:32:27 → 10:32:27.

| Sample | UTC | What was happening |
| --- | --- | --- |
| start | 07:32:27 | Task begins; `date -u` |
| 1 | 07:34:03 | Stage 1 de-duplication (2245, RESEARCH_STATE, greps) |
| 2 | 07:36:57 | First route tests (Bilibili API 412, Tieba 403, Naver 200) |
| 3 | 07:39:18 | Tencent shell, Steam hub language filter |
| 4 | 07:44:02 | Korean DCinside 2021 post body read |
| 5 | 07:48:41 | Japanese Steam guide non-body, 2ch catalogue |
| 6 | 07:51:15 | Korean research log §13/§24/§25 read |
| 7 | 07:52:24 | GitHub commit dates for the Korean repository |
| 8 | 07:58:03 | Ru Fandom link audit; ledger check for "two secrets" |
| 9 | 08:02:56 | Fandom Eye Messages "two secrets" opening |
| 10 | 08:07:00 | Korean §1 data-extraction census |
| 11 | 08:35 | Chinese column cv10245623 read (published 2021-03-12), author article list and its 120-reply thread |
| 12 | 08:35 | Reading stops; writing and correction begin |

## Reading versus writing

- **Reading** (fetching, opening, reading bodies, checking quotes against the fetched pages):
  **about 63 minutes, 07:32–08:35 UTC.** The 120-minute floor was not met; the reason is stated in the
  note's clock section (the reachable four-language corpus is 24 bodies and all were read; five major
  venues refused an anonymous reader).
- **Writing and correction** (this note, receipts, pending rows, artifact check, commit):
  reported separately.

## Limits on the clock

The 120-minute reading floor was checked against `date -u` samples, not against "awake time".
The three-hour limit was not exceeded. No helper process was left running: every fetch was a
single foreground `curl` or `urllib` call, and no worker pool was used (the task allows at most two
worker processes; this step used none).

## Continuation session (same step, second executor)

| Sample | UTC | What was happening |
| --- | --- | --- |
| start | 08:37:56 | `date -u`; read the note, receipts, `git log -3`, `RESEARCH_STATE` |
| 1 | 08:38:23 | SEARCHES/FETCHED reviewed; five Korean DCinside posts and the author's article API list |
| 2 | 08:41:51 | wiki.gg Cloudflare confirmed on a retry |
| 3 | 08:43:34 | route sweep: Daum, gamerch, game8, atwiki, seesaa, wikiwiki, FC2 |
| 4 | 08:46:25 | ru lore compendium read; Fandom en revision history for the numbering date |
| 5 | 08:48:00 | Sogou's one answered query → the 2024 Chinese Ghidra post |
| 6 | 08:53:05 | BWIKI revision query, DCinside subject search, wiki.gg retry, depth re-reads |
| 7 | 08:56:38 | reading stops; writing, receipts, budget check, commit |

### Reading versus writing (both sessions)

- **Reading**: session 1 about **63 min** (07:32–08:35); session 2 about **22 min** (08:38–08:53), which
  includes re-reading the Korean 2021 post whole and the Chinese column whole for depth. **Total about
  85 min.** The continuation target was 110 min from 07:32 (09:22); the shortfall is stated in the
  note's clock section and is due to the corpus (30 bodies, all read) and to every remaining route
  refusing on this date.
- **Writing and correction**: session 1 08:35–09:05; session 2 08:53 onward (this file, the note's
  continuation, `FETCHED.md`, `SEARCHES.md`, pending rows, budget check, commit). Reported separately,
  as the task asks.

### Limits on the clock

All times from `date -u`, wall clock, no sleep events. Hard limit 10:32Z not approached. No helper
process was left running; every fetch was a single foreground `curl`/`urllib` call, at most one at a
time, and no worker pool was used.

## Third session (2026-12-02, 08:59–09:09 reading, then writing)

| # | UTC | What happened |
| --- | --- | --- |
| start | 08:59:46 | `date -u`; read the note, receipts, `git log -3`, lane 3's not-yet-visited line |
| 1 | 09:00 | Hatena Bookmark text search: 11 entries, titles read; Pikabu `/search?q=noita`: 8 stories |
| 2 | 09:02 | note.com `api/v3/searches`: 60 hits, 26 Noita titles; two bodies read through `api/v3/notes` |
| 3 | 09:04 | route sweep: Gitee, cn.bing, go.mail.ru, Zum, Juejin, Segmentfault, Bilibili article API, Steam 비밀/秘密/目の |
| 4 | 09:06 | GitHub repository search (100 of 1,401, 4 CJK descriptions, none about the eyes); Qiita API (9 items) |
| 5 | 09:07 | CSDN search API (201 Noita hits, 30 returned; 1,308/30 for 眼睛密文, all UI articles); Zenn (0); Tistory 404 |
| 6 | 09:08 | seven more note.com bodies read and keyword-checked (謎 4, all "mystery whether X helps") |
| 7 | 09:09 | reading stops; note, receipts, pending rows, budget check, commit |

### Reading versus writing (all three sessions)

- Reading: session 1 about 63 min, session 2 about 22 min, session 3 about 11 min — **about 96 min**.
  The continuation target was 110 min from 07:32 (09:22). The shortfall is the corpus: every remaining
  discovery endpoint either answers empty (CSDN, Qiita, Zenn, Zum, Gitee, cn.bing) or refuses
  (Bilibili 412, 5ch/arca/Naver walls), and this step may not measure or test anything.
- Writing and correction: session 1 08:35–09:05; session 2 08:53–09:05; session 3 09:09 onward. All
  times from `date -u`, wall clock; hard limit 10:32Z not approached; no helper process left running.

## Fourth session (2026-12-02, 09:10–09:15 reading, then writing)

| # | UTC | What happened |
| --- | --- | --- |
| start | 09:10:23 | `date -u`; note, receipts, `git log -3`, lane 3's not-yet-visited line |
| 1 | 09:10:45 | brunch `/search?q=Noita` 302 + zero bytes; note.com and Hatena tried |
| 2 | 09:11:02 | velog GraphQL schema found from its own error messages; hatenablog search 404; `search.velog.io` 000 |
| 3 | 09:11:37 | `blog.livedoor.com/search` 404; `m.vk.com/noita` 200 but a login shell |
| 4 | 09:12:20 | wiki.gg `/ko/api.php` pageid 4085 retried: Cloudflare 403 (407 KB interstitial) |
| 5 | 09:12:38 | DCinside `aoegame` subject search `눈` → phone/gameplay noise |
| 6 | 09:13:17 | namu.moe `/w/눈 메시지` 404; note.com `ノイタ 暗号` 0 hits |
| 7 | 09:13:44 | DCinside subject `문자` → phone-message posts; note.com `ノイタ 秘密` / `謎` 4/4 anime/fiction |
| 8 | 09:15 | reading stops; the note's F2248-34, Found-not-read and Limits bullets, receipts, commit |

### Reading versus writing (all four sessions)

- Reading: session 1 about 63 min, session 2 about 22 min, session 3 about 11 min, session 4 about 7 min
  — **about 103 minutes**, against the task's 120-minute floor and the continuation's 110-minute target
  (09:22). The shortfall is the corpus: after 09:10 every remaining named venue answered 404/302, a
  Cloudflare interstitial or a login shell, and the three venues that did answer returned anime, gameplay
  or game-development posts.
- Writing and correction, whole step: session 1 08:35–09:05, session 2 08:53–09:05, session 3 09:09–09:32,
  session 4 09:15–09:32. All times from `date -u`; hard limit 10:32Z not approached; no helper process and
  no worker pool (at most one foreground `curl` at a time).

## Fifth session (2026-12-02, 09:17–09:18 reading, then writing)

| # | UTC | What happened |
| --- | --- | --- |
| start | 09:17:24 | `date -u`; note, `git log -3`, receipts and pending rows read; nothing already listed re-read |
| 1 | 09:17:56 | wiki.gg `/ko/api.php?action=parse&pageid=4085` → **403**, 407,329 bytes; `/ja/api.php` pageid 4085 → **403**, same size |
| 2 | 09:18:03 | wiki.gg `/ko/rest.php/v1/page/<미스터리와 여러 이상한 것들>` → **403**, 407,604 bytes; all three are `<title>Just a second... - wiki.gg</title>` |
| 3 | 09:18 | reading stops; probe files deleted (three challenge pages, 1.2 MB total); note and receipt edits, budget check, commit |

- Probe log: the three curl calls ran sequentially (one process at a time), 20 s timeout each, with a
  desktop User-Agent; sizes are `%{size_download}`. The 407 KB challenge pages carried no wiki content and
  were removed after the sizes were recorded, so no fetched material was kept from this session.
- **Reading, all five sessions: about 105 minutes** (63 + 22 + 11 + 7 + 2), 07:32–09:18, against the
  120-minute floor. The continuation's 110-minute target (09:22) was not reached because the only open
  objects left were the Cloudflare-walled Korean page and venues already negative.
- **Writing and correction, all five sessions:** 08:35–09:05, 08:53–09:05, 09:09–09:32, 09:15–09:32,
  09:18–09:40 (UTC). Hard limit 10:32Z not approached; no helper process left running; no worker pool
  (never more than one `curl` at a time).

## Sixth session (2026-12-02, 09:19:47–09:20:43 reading, then closeout)

| # | UTC | What happened |
| --- | --- | --- |
| start | 09:19:47 | `date -u`; note, receipts, `git log -3` and `git status` read; nothing already listed re-read |
| 1 | 09:20:26 | `so.gamersky.com/all/xinwen/?keyword=Noita` → **200**, 7,723 B, **0** occurrences of `Noita` (empty result shell); `www.gamersky.com/search/?q=Noita` → **404**, 1,646 B |
| 2 | 09:20:43 | `www.taptap.cn/search?keyword=Noita` → **200**, 84,405 B JS shell, two `Noita` strings inside scripts, **0** 眼睛; reading stops |
| 3 | 09:20–09:32 | session-6 sentences in the note, the (cont.6) probe bullet, the Limits tally (31 sources / 25 bodies / 34 items / 13 ideas), clock rows, `SEARCHES.md`, `FETCHED.md`, probe files deleted, budget check, commit, push |

- Probe log: two sequential `curl -sS -L --max-time 12` calls with a desktop User-Agent, one process at a
  time; sizes are `%{size_download}`, content counts are `grep -o -i` / `grep -c`. Neither page carried a
  body; both were deleted after their sizes and counts were recorded here and in `FETCHED.md`.
- **Reading, all six sessions: about 106 minutes** (63 + 22 + 11 + 7 + 2 + 1), 07:32–09:20, against the
  120-minute floor and the continuation's 110-minute target (09:22). The last two minutes of the window
  were spent on the only Chinese venues not yet tried, and they answered empty.
- **Writing and correction, all six sessions:** 08:35–09:05, 08:53–09:05, 09:09–09:32, 09:15–09:32,
  09:18–09:40, 09:20–09:32 (UTC). Hard limit 10:32Z not approached; no helper process left running; never
  more than one `curl` at a time and no worker pool.
