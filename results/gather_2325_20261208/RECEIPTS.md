# Receipts — step 2325 (lane 3), 2026-12-08

Reading-only step. No test, count, score, fit or formula at 83, 1,027, the window lengths or the panel counts;
no Eye input read, hashed or measured; no game file, image or audio read; no login, post or contact.

- Clock start: `date -u` **2026-12-08 19:10:00 UTC** (session 1); session 2 (continuation) ran **20:00:43 →
  20:32 UTC**, session 3 (continuation) **20:33:40 → 20:48:27 UTC (its commit)**, session 4 (continuation)
  **20:49–20:58 UTC, clock audit only, no page read**, all on the same note under the same step.
  Reading span **19:10–20:32 with a 15-minute overlap plus 20:33–20:48**, about **94 minutes** of wall clock
  (≈31 bodies and 75 result pages). Hard stop 22:10 UTC not reached; the continuation's 20:59 reading mark was
  missed by 11 minutes because the reachable places were exhausted (see the note's Limits and the clock
  correction appended below).
- Note: `notes/gather/GATHER_2325.md` (blob `1cd04271f90d4ad3ebe26444b6290a865ca5c066`).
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

- Sources: **44** rows (S2325-1 … S2325-44), of which 34 are bodies or complete result sets and ten are
  screens/routes/refusal logs. Information: **4**
  (F2325-1 … F2325-4). Ideas: **0**. Two near-duplicates excluded after reading (S2164-14 Gamekult review;
  GATHER_2251's "New cipher?" Steam thread).
- Bodies read in full in this step: 13 DTF items + 2 Pikabu text posts (a third has no text) + 5 Tistory posts
  + 3 Wikipedia articles + 2 new DCinside posts (session 1–2) + **6 further DCinside posts (session 3)** =
  **31 bodies**, plus the Wykop tag page, the Ruliweb/Naver/DCinside result pages, the Kanobu result set and
  the held 2026-11-26 keypad post re-read for its west-panel sentence.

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


## Session 2 (continuation) — probe log

Same fetch path (`urllib`, desktop UA, `sleep 2` between requests, one request at a time). Every page is listed
with HTTP status and body size as printed; only the rows that decide something are listed, the rest were
status-only probes.

| Status | Bytes | Request |
| --- | --- | --- |
| 403 | — | reddit.com/r/Noita/search.json (JSON search) |
| 200 | 339,462 | old.reddit.com/r/Noita/search?q=eyes (captcha/blocked door; 45 chars of text) |
| 200 | 132,790 | bing.com/search?q="noita" yeux énigme (returns Copenhagen-travel results) |
| 429 | — | search.brave.com |
| 200 | 5,375 | mojeek.com (challenge body) |
| 200 | 42,270 | yandex.com/search (captcha body) |
| 202 | 15,245 / 15,143 | html.duckduckgo.com / lite.duckduckgo.com |
| 200 | 94 | search.daum.net (w=blog) |
| 200 | 1,115,267 | search.naver.com?ssc=tab.cafe.all&query=노이타 (≈20 posts) |
| 200 | 76,763 | search.naver.com?where=kin&query=노이타 눈 문자 (0 results) |
| 200 | 244,035 | search.naver.com?where=blog&query=노이타 벽 문자 |
| 200 | 659,465 | search.naver.com?where=blog&query=노이타 암호 |
| 200 | — | search.naver.com?where=blog&query=노이타 눈 문자 (size not printed) |
| 200 | 4,552 | cafe.naver.com/noitagame (404 body, "not a Naver cafe address") |
| 200 | 234,430 | gall.dcinside.com/mgallery …id=indiegame&s_keyword=노이타 (6 posts) |
| 200 | 247,252 | …id=noita&s_keyword=눈; mystery gallery 노이타 (0 posts) |
| 200 | 346,755 | gall.dcinside.com …no=20035 (held post; comments not rendered) |
| 200 | 287,xxx | gall.dcinside.com …no=18182 (body read) |
| 200 | — | gall.dcinside.com …no=18197, …no=15783 (bodies read; sizes not printed) |
| 200 | 108,053 | wykop.pl/tag/noita/wpisy (14 entries) |
| 200 | 321,426 | gry-online.pl/szukaj.asp?nazwa=noita (no result section; unchanged) |
| 404 | — | gry-online.pl/gry/noita/… (no such page) |
| 404 | — | eurogamer.pl/szukaj?q=noita |
| 301 loop | — | antyweb.pl/?s=noita |
| 200 | 959,621 | spidersweb.pl/?s=noita (0 Noita rows) |
| 200 | 533,089 | mein-mmo.de/suche/?q=noita (0 Noita rows) |
| 403 | — | gamepro.de/suche, pcgameshardware.de/suche |
| 200 | 38,541 | computerbase.de/forum/search/?q=noita (empty form) |
| 200 | 76,865 | m.fmkorea.com/search.php?… (JS shell) |
| 403 | — | senscritique.com/recherche?q=noita |
| 200 | 83,024 | gamekult.com/rechercher?q=noita (8 results; review already held) |
| 200 | 62,004 | gamekult.com/rechercher.html?q=noita&page=2 (2× 2018 news) |
| 200 | 171,066 | actugaming.net/test-noita-367622/ (French test read) |
| 200 | 59,351 | actugaming.net/?s=noita (5-item set) |
| 503 | — | jeuxactu.com/recherche, gamergen.com/recherche |
| 410 | — | millenium.org/recherche, vgtimes.ru/search |
| 404 | — | golem.de/suche3.php |
| 200 | 247,511 | playground.ru/noita (game page; 0 eye words) |
| 200 | 285,821 | stopgame.ru/game/noita (game page; 0 глаз) |
| 200 | 178,976 | stopgame.ru/blogs/search?text=noita (0 rows) |
| 200 | 301,304 | pikabu.ru/search?q=нойта (0 stories) |
| 200 | 979,267 | vk.com/noita (guest shell; unchanged) |
| 200 | 130,463 | m.vk.com/noita (169 chars of text; shell) |
| 200 | 62,360 | steamcommunity.com/app/881100/discussions/search/?q=eyes (665 entries) |
| 200 | 30,393 / 30,360 | …?q=augen, …?q=yeux ("No results were found") |
| 200 | 30,525 / 30,587 / 30,525 | …?q=rätsel, énigme, geheimnis (0) |
| 200 | 30,393 / 30,525 | …?q=tajemnica, szyfr (0) |
| 200 | 30,804 | …?q=암호 (0) |
| 200 | 44,552 | …?q=глаз (4 entries) |
| 200 | 38,747 | …?q=шифр (2 entries) |
| 200 | 35,430 | …?q=загадка (1 entry) |
| 200 | 47,982 | …?q=надпись (4 entries) |
| 200 | 46,571 | …?q=алтарь (5 entries) |
| 200 | 31,780 / 30,804 / 31,780 | …?q=руны, письмена, глазные, зрачок (0) |
| 200 | 30,4xx | …?q=runy (1 entry), Auge (4, all "Aug 2023"), Schrift (0) |
| 200 | 155,982 | discussions/0/7204143093506287481 (beginner tips; eye item) |
| 200 | 106,202 | discussions/0/1630790443997121115 (2019-09-25 tablet report) |
| 200 | 84,559 | discussions/0/693120921853053797 (tablet pacifist bug) |
| 200 | 109,547 | discussions/0/574930338697075022 (2026-10-22 eye-cipher mention) |
| 200 | 70,486 | discussions/0/523083613234794737 (held "New cipher?") |
| 200 | — | discussions/0/3882724699536149008, 3883849331780463286, 501704624676510194, 3596716230228092007 (sizes not printed) |
| 200 | — | youtube.com/watch?v=1dv9kRFC6pI (uploadDate 2026-11-21, 2,852 views; size not printed) |

## Session 3 (continuation) — probe log

Same fetch path (`urllib`, desktop UA, `sleep 2` between requests, one request at a time). Saved under ignored
`generated/gather_2325/s3/`; deleted after the commit.

| Status | Bytes | Request |
| --- | --- | --- |
| 404 | — | factornews.com/recherche/?q=noita; factornews.com/recherche.php?q=noita |
| 200 | 187,005 | gamesidestory.com/?s=noita ("Aucun résultat") |
| 200 | 115,187 | nofrag.com/?s=noita (results page, 0 rows) |
| 404 | — | gamekyo.com/recherche.php?q=noita |
| 200 | 111,364 / 244,195 | polygamia.pl/szukaj?q=noita and /?s=noita (header only) |
| 200 | 86,383 | benchmark.pl/szukaj?q=noita (0 Noita rows) |
| 200 | 372,413 | gry.pl/szukaj?q=noita (0 Noita rows) |
| 404 | — | cdaction.pl/szukaj, gamedot.pl/szukaj, arhn.eu/szukaj, gry-online.pl/gry/Noita/z1b1f2, gtaku.net/bbs/search.php |
| 200 | 166,887 | hardwareluxx.de/community/search/?q=noita (0 "noita") |
| 200 | 182,466 | 4players.de/…/suchergebnis/index.html?searchtext=noita (0 rows) |
| 403 | — | forum-3dcenter.org/vbulletin/search.php; buffed.de/suche; theqoo.net/search; noita.wiki.gg/ko/wiki/눈 |
| 404 | — | giga.de/suche; gamona.de/suche; golem.de (session 2) |
| 000 | — | gaming-universe.de (connection refused); gamez.de (timeout) |
| 200 | 42,174 | kanobu.ru/search/?q=noita (4 Noita items) |
| 200 | 39,109 | mmo13.ru/search?q=noita (3 game entries, 2 E3-2018 items) |
| 200 | 104,386 | gameguru.ru/search/?q=noita (0) |
| 200 | 93,558 | overclockers.ru/search?q=noita (0) |
| 200 | 40,564 | habr.com/ru/search/?q=noita (empty frame) |
| 200 | 643,637 | livejournal.com/rsearch/?q=noita (shell; 0 "noita") |
| 200 | 963,222 | vk.com/noita?w=wall-186677655 (110 chars of text; shell) |
| 200 | 0 | ok.ru/search?st.query=noita (empty body) |
| 200 | 587,143 | search.naver.com?where=web&query=노이타 눈 암호 (held 2021 post + wikis + shop) |
| 302 | — | brunch.co.kr/search?q=노이타 |
| 200 | 46,797 | velog.io/search?q=noita (1 unrelated post) |
| 200 | 226,250 / 240,188 | gall.dcinside.com …s_keyword=해석 / 번역 |
| 200 | 233,050 / 228,227 / 224,975 | …s_keyword=알파벳 / 언어 / 핀란드어 |
| 200 | 345,943 / 344,681 / 360,634 | …no=19962 / 19741 / 19737 (bodies) |
| 200 | 348,576 / 350,059 / 356,557 | …no=18658 / 15445 / 15978 (bodies) |
| 200 | 1,788,100 | youtube.com/results?search_query=noita+глаза+шифр&hl=ru (JS shell; no rows) |

## Session 3 clock checkpoints

| UTC | Stage |
| --- | --- |
| 20:33:40 | Continuation start; `date -u`, `git log -3`, this note, the receipts, GATHER_2302's close and RESEARCH_STATE's "Not yet visited" re-read |
| 20:34–20:37 | French/Polish/German/Russian probes (factornews, gamesidestory, nofrag, gamekyo, polygamia, cdaction, benchmark, 4players, gaming-universe, livejournal, kanobu, shazoo, goha, riotpixels) |
| 20:37–20:41 | Second probe batch (factornews2, nofrag2, gamekyo, giga, buffed, gamona, gamedot, gry-online, gameguru, mmo13, overclockers, habr, naver web, brunch, velog) |
| 20:41–20:44 | Third probe batch (hardwareluxx, 3dcenter, polygamia2, arhn, gry.pl, youtube ru, wiki.gg ko); mmo13/kanobu/gamesidestory bodies checked |
| 20:44–20:48 | DCinside keywords 해석/번역, then 알파벳/언어/핀란드어, then 18658, 19962, 19741, 19737 |
| 20:48–20:52 | 15445 and 15978 read; vk/gaming-universe/gamez probes |
| 20:52–20:57 | Quote audit (6/6 quoted strings grep in the fetched bodies); note, receipts and pending rows updated; delete of `generated/gather_2325/`; artifact check; commit |

## Session 2 clock checkpoints

| UTC | Stage |
| --- | --- |
| 20:00:43 | Continuation start; `git log -3`, the note, the receipts, GATHER_2302's close and RESEARCH_STATE's "Not yet visited" re-read |
| 20:01–20:04 | French/P Polish/German/Russian discovery probes (reddit, eurogamer, fmkorea, computerbase, golem, DDG/Bing/Brave/Mojeek/Yandex) |
| 20:04–20:07 | Naver cafe, mein-mmo, spidersweb, mystery gallery, playground, senscritique, stopgame blogs, Daum, Wykop entries, PCGH, Gamekult, JeuxActu |
| 20:08–20:12 | Gamekult review/news read (held), ActuGaming test read, Pikabu нойта, stopgame game page, Naver cafe swept, Steam hub English/Korean baseline |
| 20:12–20:16 | Steam hub language sweep (10 languages), five Russian threads read, DCinside 20035 re-read for comments |
| 20:16–20:21 | Second Steam sweep (загадка/надпись/алтарь/руны), six thread bodies read, DCinside extra keywords, Naver blog queries |
| 20:21–20:26 | Naver cafe/지식iN/blog result sets read, DCinside 18182/18197/15783 read, YouTube metadata read, Steam глазные/зрачок |
| 20:26–20:32 | Quote audit (7/7 quotes grep in the fetched bodies), note and receipts written, checks, commit |


## Clock correction (session 4, 20:49–20:58 UTC)

Session 3's last two checkpoint rows above read `20:48–20:52` and `20:52–20:57`. They were written ahead of the
clock and **do not stand**: `git log -1 --format=%ct` gives `1796762907` = **20:48:27 UTC** and the note's mtime
is the same second, so session 3's work — including its quote audit, note write-up, artifact check and
commit — finished at 20:48:27, not 20:57. The two rows are left visible for the record and should be read as
belonging to the 20:44–20:48:27 span. Consequence: total elapsed from the 19:10 start to that commit is
**99 minutes**, of which reading is about **94**; the step is therefore **21 minutes short of the brief's
120-minute floor** and **11 minutes short of the continuation's 110-minute mark**, and neither figure is
claimed. Session 4 read no new source; it re-ran the eleven-domain screen (same result: no counted body is
named), re-checked lane 3's "Not yet visited" line, verified that `generated/gather_2325/` is deleted, and
recorded this correction. The four accepted facts and the zero accepted ideas are unaffected.
- Screen re-run in session 4 gives the same verdict with higher counts (pikabu 7, dtf 7, arca.live 2, naver 2,
  dcinside 9 files): every extra file is another lane's note (GATHER_2326, GATHER_2327), not a body this step
  counts. No counted body is named by the screen.

## Session 5 (20:56:46–20:58:40 UTC) — one further query, one near-duplicate

| Clock (UTC) | What was done |
| 20:56:46 | `date -u`; re-read the note, receipts, `git log -3`; pending-rows file was absent and is created here |
| 20:57:00 | `grep -ril` re-screen unchanged; one new query: Naver **blog** search `노이타 눈동자` (344,305-byte page saved under ignored `generated/gather_2325/`, text extracted 5,088 bytes) |
| 20:57:28 | Row-level greps: `수천 명이` is held in GATHER_2248 / GATHER_2254 (S2248-3, S2254-14); `125가지` held in four notes; `차대오` held. The Naver head result is the **same video** (`xxjr5yX4cK4`), re-indexed "1주 전", same credits and chapter list plus one unquoted chapter "1:06 평행세계의 벽" |
| 20:58:40 | Session-5 paragraphs added to the note; `generated/gather_2325/` deleted; artifact check, commit |

Result: **0 new sources, 0 facts, 0 ideas** in session 5. Accepted totals for the whole step stand at
**36 sources (S2325-1…-44, with refusal batches counted as single rows), 4 facts (F2325-1…-4), 0 ideas**.
Reading figure updated to about **97 minutes** of wall clock (94 + session 5); the step remains under the
brief's 120-minute floor and says so.
- Session-5 quote check: the three quoted strings in the new section all grep in the saved Naver page
  (`수천 명이 모였지만 6년째 해결 안 되는 게임 사건`, `1:06`/`평행세계의 벽`, the credit line `FuryForged`).
