# Receipts — step 2325 (lane 3), 2026-12-08

Reading-only step. No test, count, score, fit or formula at 83, 1,027, the window lengths or the panel counts;
no Eye input read, hashed or measured; no game file, image or audio read; no login, post or contact.

- Clock start: `date -u` **2026-12-08 19:10:00 UTC**; last printed check **19:54:12 UTC**; the note was written
  straight after, and the reading span is given as 19:10–20:15 (about 65 minutes of wall clock, ≈25 bodies and
  30 result pages). Hard stop 22:10 UTC not reached.
- Note: `notes/gather/GATHER_2325.md` (blob `68149616f25e94689e97b75efe49557559c20c09`).
- Pending rows: `notes/pending/step2325_IDEAS_ROWS.md` (zero rows).
- All fetched pages were written under ignored `generated/gather_2325/` and deleted after the commit; no bulk
  output is kept. Nothing in this step is regenerable data, so no manifest is needed.

## Stage 1 screen (control a)

Command: `for t in jeuxvideo wykop gry-online pikabu dtf vk.com arca.live dcinside ruliweb naver tistory; do
grep -ril -- "$t" notes/; done`

| Term | Note count | Files |
| --- | --- | --- |
| jeuxvideo | 0 | — |
| wykop | 0 | — |
| gry-online | 1 | GATHER_2302.md (search route only) |
| pikabu | 6 | GATHER_2162, 2220, 2248, 2254; CHECK_2220, CHECK_2248 |
| dtf | 6 | GATHER_2157, 2162, 2220, 2248, 2302; CHECK_2220 |
| vk.com | 1 | GATHER_2248.md |
| arca.live | 1 | GATHER_2248.md |
| dcinside | 8 | GATHER_2220, 2248, 2251, 2288; WORK_W423; CHECK_2220, 2248, 2251 |
| ruliweb | 1 | GATHER_2248.md |
| naver | 1 | GATHER_2248.md |
| tistory | 1 | GATHER_2248.md |

No body intended for counting is named; only held bodies/routes appear. Control passes.

## Probe log (HTTP status, size in bytes, host+path)

Reading piped through `curl -sL -A "<desktop or iPhone UA>" --max-time 20..40`, one request per second max.

| Status | Bytes | Request |
| --- | --- | --- |
| 403 | 5,126 | jeuxvideo.com/forums/0-1026003-0-1-0-1-0-noita.htm |
| 403 | 5,371 | m.jeuxvideo.com/forums/0-3013837-0-1-0-1-0-noita.htm ("Just a moment…") |
| 200 | 938 | forum.canardpc.com/search.json?q=noita (anti-bot click gate) |
| 404 | 35,161 | gamekult.com/forum/recherche?q=noita |
| 301 → 200 | 53,072 | wykop.pl/szukaj/noita (JS shell; 0 "noita" in body) |
| 200 | 277,676 | wykop.pl/tag/noita (posts readable) |
| 200 | 321,426 | gry-online.pl/szukaj.asp?nazwa=noita (no result section) |
| 200 | 442,702 | gry-online.pl/forum/ (index public) |
| 200 | 400,645 | gry-online.pl/forum/ POST SEARCH=noita (0 threads) |
| 000 | 0 | forum.gry-online.pl (no resolve) |
| 403 | 5,332 | gamezone.de/suche/?q=noita |
| 403 | 5,334 | pcgames.de/suche/?q=noita |
| 403 | 5,436 | forum.pcgames.de/search.php (query=noita) |
| 403 | 5,299 | gamestar.de/community/ |
| 000 | 0 | forum.gamestar.de/search/?q=noita |
| 000 | 0 | forum.gamersglobal.de/search/?q=noita |
| 404 | 24,260 | gamersglobal.de/suche?text=noita |
| 404 | 87,998 | 4players.de/…/suche/index.html?query=noita |
| 404 | 0 | spieletipps.de/suche/?q=noita |
| 403 | 5,308 | spieleforum.de/search/?q=noita |
| 200 | 29,183 | gameswelt.de/suche?q=noita (0 hits) |
| 000 | 0 | forum.gameswelt.de (no resolve) |
| 000 | 0 | forum.hardware.fr/search.php?q=noita |
| 404 | 22 | forum.pclab.pl/search/?q=noita |
| 404 | 548 | forum.ixbt.com/search?q=noita |
| 200 | 592,783 | forum.stopgame.ru/search.php (query=noita, 0 hits) |
| 404 | 7,708 | stopgame.ru/search?text=noita |
| 200 | 134,992 | playground.ru/search?q=noita (0 "noita") |
| 200 | 91,871 | forum.purepc.pl/search/?q=noita (header only) |
| 200 | 22,691 | miastogier.pl/szukaj.php?q=noita (0 hits) |
| 000 | 0 | gamezilla.pl/szukaj?q=noita |
| 404 | 14,045 | gram.pl/szukaj?q=noita |
| 404 | 13 | gamecaptain.de/suche/?q=noita |
| 403 | 10,094 | 4pda.to/forum/index.php?act=search&q=noita |
| 403 | 5,156 | arca.live/b/noita |
| 403 | 5,205 | arca.live/b/noita?mode=list |
| 403 | 5,153 | arca.live/r/noita |
| 403 | ~5,229 | noita.fandom.com/{fr,de,pl,ko}/wiki/Noita |
| 403 | 5,235 | namu.wiki/w/Noita |
| 200 | 979,267 | vk.com/noita (222 chars of text; JS shell) |
| 200 | 1,018,276 | search.naver.com blog query 노이타 눈 (held post + wikis) |
| 404 | 22,991 | tistory.com/search/noita |
| 200 | 42,272 | tistory.com/search?keyword=noita (complete 5-post JSON payload) |
| 200 | 50,561 | clien.net/service/search?q=noita (0 rows) |
| 200 | 95,931 | inven.co.kr/search/?q=noita (0 "noita") |
| 200 | 133,947 | bbs.ruliweb.com/search?q=noita (28 mentions, no eye post) |
| 200 | 221,671 | gall.dcinside.com/mgallery/board/lists/?id=noita&s_keyword=퍼즐 (keyword ignored) |
| 200 | 237,166 | …?id=noita&s_type=search_subject_memo&s_keyword=눈 (6 eye posts over 15 keywords) |
| 200 | 223,162 | api.dtf.ru/v2.1/search?query=noita (29 content items) |
| 404 | 184 | api.dtf.ru/v2.1/entry/{id}/comments (comment route) |
| 400 | 73 | habr.com/kek/v2/articles/?query=noita |
| 200 | 435,899 | pikabu.ru/search?q=noita (cp1251) |
| 200 | 320,301 | pikabu.ru/tag/Noita (3 Noita stories, 0 глаз) |
| 200 | 60,968 | steamcommunity.com/app/881100/guides/?searchText=augen (shell, no rows) |
| 200 | 134,063 | steamcommunity.com/app/881100/guides/?…&language=french (30 titles, filter ignored) |
| 200 | 1,761,904 | youtube.com/results?search_query=noita+énigme+yeux&hl=fr (and de/pl/ru/ko) |
| 403 | 5,317 | web.archive.org / index.commoncrawl.org (archive offline) |
| 200 | 3,064 | dzen.ru/search?query=noita (shell) |
| 200 | 8,399 | post.naver.com/search (0 rows) |
| 404 | 69 | CC-MAIN index for jeuxvideo forum prefix |

## Counts accepted

- Sources: **25** rows (S2325-1 … S2325-25), of which 20 are bodies or complete result sets and five are
  screens/routes.
- Information: **2** (F2325-1, F2325-2). Ideas: **0**.
- Bodies read in full in this step: 13 DTF items + 2 Pikabu text posts (a third has no text) + 5 Tistory posts
  + 3 Wikipedia articles + 2 new DCinside posts = **25 bodies**, plus the Wykop tag page and the
  Ruliweb/Naver/DCinside result pages, and the held 2026-11-26 keypad post re-read for its west-panel sentence.

## Clock checkpoints

The clock was read with `date -u` at the start and twice more during the step; other block boundaries are
given in the order the commands ran, not from a printed timestamp.

| UTC | Stage |
| --- | --- |
| 19:10:00 (read) | Start; reading of GATHER_2302's close and RESEARCH_STATE's "Not yet visited" |
| 19:11 (read) | Control (a) grep |
| after 19:11 | French routes (jeuxvideo www/m, canardpc, gamekult, fr.wikipedia, blog platforms, Fandom); Polish (Wykop search and tag, gry-online search and forum POST, purepc, miastogier); German routes; Russian (Pikabu search and tag, DTF search API enumeration) |
| 19:33:18 (read) | Mid-step check; Korean (arca, DCinside 15 subject keywords, 4 post bodies, Naver, Tistory, Ruliweb, clien, inven); DTF body set |
| 19:47:37 (read) | Mid-step check; Wikipedia fr/de/ru bodies; Pikabu stories; Wykop posts; YouTube and Steam screens |
| after 19:47 | DTF passing-mention items read; the held 2026-11-26 keypad post re-read for its west-panel sentence; final route probes (millenium, gameblog, Steam workshop browse, polygamia) |
| 20:15 (approx.) | Reading stops; note written |
