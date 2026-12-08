# GATHER 2325 — the French, Polish, German, Russian and Korean community corner

Lane 3, step 2325, 2026-12-08. **Reading only.** No test, count, score, fit or formula was run at 83, 1,027,
the window lengths or the panel counts; no Eye input file was opened, hashed, searched or measured; no game
file, binary, asset, save or audio was opened; **no image was read** (two Korean posts are image posts and were
recorded as such rather than looked at); the Steam client was not used; nothing was posted, voted on, logged in
to or contacted. Every statement below comes from a public page read on this date. There is no decode attempt
here by design.

Clock: start `date -u` **19:10:00 UTC**; hard stop 22:10 UTC; the brief's reading mark was **21:10 UTC**.
Reading figure: **about 65 minutes of wall-clock reading (19:10–20:15)**, spent on about **25 bodies and 30
result pages** — roughly 20,000 words, which is about 100 minutes at a normal reading pace. That wall figure is
under the brief's 120-minute floor; the shortfall and its cause are in Limits. Checkpoints and the probe log are
in `results/gather_2325_20261208/RECEIPTS.md`.

**Answer in short, first.** The French, Polish and German *community* corners are not readable from this
machine on this date: every forum that carries them answered with a bot wall, a dead host or a client-side
shell, and the Wayback Machine was offline, so no archive route existed. The Russian community layer is
readable but silent on the eyes: all **29** DTF items that mention Noita were enumerated through DTF's public
search API, **13** were read in full and the rest checked at full-text level, and none contains глаз, шифр,
символ or a statement about the wall;
Pikabu's Noita tag carries **3** stories and **0** occurrences of глаз. The Korean layer is readable and holds
**two bodies the record does not**: a **2024-05-11** gallery post titled "I think the eye secret got solved??"
(a solution rumour with no method, no link and a one-line body) and a second **2026-11-26** post in which a
player reports auto-translating the decoded output and getting the word "cat". **Nothing in the corner predicts
anything testable about the published glyphs**; two Information rows were accepted, no Idea row was. The
largest single result is negative and dated: **no French-language Noita body of any kind was readable**, and the
record therefore still holds no French body at all.

## Stage 1 — screen

Control (a), run at 19:11 UTC over `notes/`:

```
for t in jeuxvideo wykop gry-online pikabu dtf vk.com arca.live dcinside ruliweb naver tistory; do
  grep -ril -- "$t" notes/; done
```

| Term | Notes that name it | What they hold | Counting effect |
| --- | --- | --- | --- |
| `jeuxvideo` | **0 notes** | — | New place; nothing held |
| `wykop` | **0 notes** | — | New place; nothing held |
| `gry-online` | GATHER_2302 | A *search route* only ("Gry-Online's search returns no Noita item"), not a body | Excluded; re-probed here |
| `pikabu` | GATHER_2162, 2220, 2248, 2254 (+2 checks) | S2248-17 listicle body; S2248-33 site search | Bodies held; tag page is new |
| `dtf` | GATHER_2157, 2162, 2220, 2248, 2302 | S2220-40's two long reads (3199461, 3704667) | Held bodies excluded; 27 others are new |
| `vk.com` | GATHER_2248 | `m.vk.com/noita` login shell (route) | Wall held; re-probed |
| `arca.live` | GATHER_2248 | Cloudflare challenge (route) | Wall held; re-probed |
| `dcinside` | 2220, 2248, 2251, 2288, W423 (+3 checks) | S2248-1, -16, -27 and the 2026-11-26 keypad post (F2248-23) | Held bodies excluded; four posts are new |
| `ruliweb` | GATHER_2248 | 통합검색 returns no Noita board (route) | Wall held; re-probed |
| `naver` | GATHER_2248 | Blog tab / cafe walls (routes) | Held; re-probed |
| `tistory` | GATHER_2248 | `/search/` 404 (route) | Held; new working search found |

No body this step intends to count is named by the screen; the only named bodies are held ones, which are
excluded. **Control (a) passes.** Control (b) is satisfied place by place in Stage 2 (each named place either
yielded at least one public page or is recorded as dead or walled in one line). Control (c) is the three tables
plus the per-row "what it contains" cells below.

## Stage 2 — place by place

### French

- **jeuxvideo.com** — `www` and `m.` hosts, with a desktop and an iPhone user-agent: **HTTP 403, "Just a
  moment… Enable JavaScript and cookies to continue"**. The forum id is real (`0-3013837` for Noita, found
  through a public search result that quoted the mobile URL), so the place exists and is Cloudflare-gated to
  this reader. No body.
- **CanardPC forum** (`forum.canardpc.com/search?q=noita`) — 200 with an explicit French anti-bot gate: "Afin
  d'éviter les bots IA, vous devez cliquer sur le bouton ci-dessous pour avancer sur le forum". A deliberate
  refusal; not defeated.
- **Gamekult forum search** — 404. **nofrag** — 404.
- **fr.wikipedia, "Noita (jeu vidéo)"** — 200, article read: **0** occurrences of œil, yeux, énigme, secret,
  symbole, glyphe, chiffré or crypte; its sixteen citations are the English and Finnish press already held.
  A route, not a source about the eyes.
- **Blog platforms** — `fr.wordpress.com/tag/noita` has no post; canalblog and over-blog searches return 0
  Noita hits. **Fandom** — 403 on the French, German, Polish and Korean editions tried (no language edition was
  readable).
- **YouTube, French query** (`noita énigme yeux`, `hl=fr`) — the result list is English videos with
  auto-translated French titles (FuryForged, GLoWhNo, Heav); no French-language essay exists to read.
- **Archive route closed** — the Wayback Machine returned "Internet Archive services are temporarily offline"
  for the CDX index, so the one route that could have reached a jv.com topic was unavailable.

**Net: no French body of any kind was readable.** This is the corner's largest negative.

### Polish

- **Wykop #noita tag page** (public, server-rendered) — read. The served posts are gameplay chat: a beginner
  asking how to make the game fun ("jak wejsc w ta gre zeby zaczela sprawiac przyjemnosc?"), replies about
  the learning curve and wands, a streamer plug, a moan about updates. **0** occurrences of tajemnic, zagadk,
  szyfr, krypt or rozwiąz. `wykop.pl/szukaj/noita` is a JS shell (one title line, no results).
- **gry-online** — `/szukaj.asp?nazwa=noita` renders a page with **no result section** (client-side); the forum
  index `www.gry-online.pl/forum/` is public (442 KB) but its title search (POST `SEARCH=noita`,
  `FORM_TYPE=wyszuk`) returns **0** matching threads; `forum.gry-online.pl` does not resolve.
- **Others** — purepc.pl search returns the results *header* with no rows; miastogier, gamezilla, gram.pl,
  gamecaptain and pclab are 404/empty. **pl.wikipedia "Noita"** is the album, not the game.

### German

No German community body was reachable. One line each: **gamestar.de/community** and **gamestar forum** 403
(Cloudflare) / DNS failure; **forum.pcgames.de** 403; **gamezone.de/suche** 403; **4players** search 404;
**forum.gamersglobal.de** does not resolve and `gamersglobal.de/suche` is 404; **spieleforum.de** 403;
**gameswelt.de** search returns 0 Noita hits and its forum host does not resolve; **spieletipps.de** 404.
**de.wikipedia, "Noita (Computerspiel)"** was read as a body: **0** occurrences of Auge, Augen, Geheimnis,
Rätsel, Schrift, Symbol, verschlüssel or Botschaft. The German player-forum layer that 2302 left to this step
therefore does not exist in readable form on this date.

### Russian

- **DTF** — the public search API (`api.dtf.ru/v2.1/search?query=noita`) returns **29** content items; two are
  the held long reads (3199461, 3704667), **13 others were read today** (S2325-1…-13) and the remaining
  fourteen — passing mentions in lists, sale and award notes, a Remedy job essay, a *Who's Lila* review — were
  read at full-text level for the eye words. Every one was scanned for глаз, секрет, загадк, шифр, символ: the
  only hits are the idiom "попасться на глаза", a patch note about "три секретных заклинания", a listicle's
  "секрет" and player tips. No eye statement.
- The substantive one is S2325-1, a 2020-02-04 retelling of **Purho's GDC 2019 technology/design talk**; its
  content (falling-sand history, 64×64 chunks, dirty rects, the drill prototype, the roguelite choice, the
  burning-sign signalling example) is already covered by the held talk (F2238-22) and the 80 Level interview
  (F2144-18), so it counts nothing.
- **Pikabu** — the `Noita` tag page is public and carries **3** Noita stories (a hardcore-roguelike
  recommendation, a fan-art post, one text-less post), all read: **0** occurrences of глаз. The site search
  adds nothing.
- **Walls** — `vk.com/noita` is a 979 KB guest shell with 222 characters of text (JS-only); playground.ru
  search returns no Noita row; `forum.stopgame.ru` search 0; 4pda 403; dzen search a 3 KB shell; Habr's API
  rejected the query (400) and 2248's Habr negative stands. **ru.wikipedia "Noita (игра)"** read: **0**
  occurrences of глаз, секрет, тайна, шифр, символ, письм, загадк.

### Korean

- **arca.live/b/noita**, `?mode=list` and `/r/noita` — **403 Cloudflare challenge on every path**, RSS
  included. Dated wall (2248's wall still stands).
- **DCinside, Noita mini-gallery** — the subject search works with
  `s_type=search_subject_memo&s_keyword=…`, which **corrects 2248's note** that the eye posts are not reachable
  by subject search. Six eye-touchpoint posts exist: **11467** (2021-06-12), **12693** (2022-01-14), **16587**
  (2024-05-11), 19588 (2026-02-08, held S2248-16), 19655 (2026-03-22, held S2248-27) and **20035/20036**
  (2026-11-26; 20035 held as F2248-23). Of these, **16587** and **20036** are new bodies and were read;
  11467 and 12693 are title-only posts with empty bodies and are not counted.
- **Naver blog search** for 노이타 눈 returns only the held 2021 DCinside post, namuwiki and wiki.gg.
  **Tistory's** working search (`/search?keyword=noita`) returns **five** posts, all off-topic (food,
  pets, health, Costco) — the Korean blog layer is silent on the game. **clien** and **inven** searches return
  0 Noita rows. **ruliweb** 통합검색 returns a 2019 launch news item and player chatter, no eye post.
  **namu.wiki** 403; velog and brunch were closed by 2248.

## Sources

| ID | Body | Date | Language | What it contains |
| --- | --- | --- | --- | --- |
| S2325-1 | [DTF, "Технологии и геймдизайн в Noita"](https://dtf.ru/gamedev/99958) | 2020-02-04 | ru | Full body: a retelling of Purho's GDC 2019 talk — QuickBASIC sand prototype, Bloody Zombies (2008), 64×64 chunks with dirty rects and threading, the drill prototype, the move to roguelite, the burning-sign signalling example. No eye or secret vocabulary. |
| S2325-2 | [DTF, "Noita — контролируемый хаос"](https://dtf.ru/id902997/1799819) | 2023-05-08 | ru | Full body: a player's long review-essay on the wand economy and difficulty. One "секрет", in a generic sense. No eyes. |
| S2325-3 | [DTF, "Noita"](https://dtf.ru/games/698568) | 2021-04-09 | ru | Full body: a short recommendation post; notes that "noita" is Finnish for witch. No eyes. |
| S2325-4 | [DTF, "Noita: рогалик-песочница"](https://dtf.ru/games/161585) | 2020-06-29 | ru | Full body: an essay comparing magic systems across games; "на глаза" is the idiom "catch one's eye". No eyes. |
| S2325-5 | [DTF, 1.0 review](https://dtf.ru/games/235468) | 2020-10-24 | ru | Full body: launch review (physics, wands, difficulty). No eyes. |
| S2325-6 | [DTF, 1.0 release news](https://dtf.ru/games/232784) | 2020-10-15 | ru | Full body: release note. No eyes. |
| S2325-7 | [DTF, beginner guide](https://dtf.ru/games/5119001) | 2026-06-09 | ru | Full body: a novice guide (health, wands, healing). No eyes. |
| S2325-8 | [DTF, personal GOTY list](https://dtf.ru/games/5442674) | 2026-11-29 | ru | Full body: a games-of-the-year list; Noita is one entry. No eyes. |
| S2325-9 | [DTF, mod collection longread](https://dtf.ru/games/5158715) | 2026-07-01 | ru | Full body: a mod list with install notes. No eyes. |
| S2325-10 | [DTF, release-date news](https://dtf.ru/games/215948) | 2020-09-22 | ru | Full body: 1.0 date and content note. No eyes. |
| S2325-11 | [DTF, trailer note](https://dtf.ru/games/66765) | 2019-08-29 | ru | Full body: a trailer post. No eyes. |
| S2325-12 | [DTF, Epilogue 2 news](https://dtf.ru/games/2607065) | 2024-04-09 | ru | Full body: the update's contents ("шесть обычных и три секретных заклинания"). No eyes. |
| S2325-13 | [DTF, "Как играть в Noita?"](https://dtf.ru/ask/850226) | 2021-08-31 | ru | Full body: an ask-thread of player tips; one player puts a completionist run at ~200 h "with secrets". No eyes. |
| S2325-14 | [Wykop, #noita tag page](https://wykop.pl/tag/noita) | read 2026-12-08 | pl | The served page's posts: beginner help, learning-curve replies, a streamer plug, an updates complaint. No eye post; 0 tajemnic/zagadk/szyfr. |
| S2325-15 | Tistory search `/search?keyword=noita`, complete 5-post set: [abbayori/313](https://abbayori.tistory.com/313), [cholrangtokki/4630](https://cholrangtokki.tistory.com/4630), [ryunan9903/572890](https://ryunan9903.tistory.com/572890), [scenescience/201](https://scenescience.tistory.com/201), [semi169/465](https://semi169.tistory.com/465) | read 2026-12-08 | ko | Five bodies read: a restaurant review, a cat post, a buffet review, a kidney-health post, a Costco list. None is about Noita; the search is a false match set. |
| S2325-16 | [fr.wikipedia, "Noita (jeu vidéo)"](https://fr.wikipedia.org/wiki/Noita_(jeu_vid%C3%A9o)) | read 2026-12-08 | fr | The French encyclopedia article: development, reception, sixteen citations (English/Finnish press already held). Zero eye vocabulary. |
| S2325-17 | [de.wikipedia, "Noita (Computerspiel)"](https://de.wikipedia.org/wiki/Noita_(Computerspiel)) | read 2026-12-08 | de | The German article: gameplay, development, reception. Zero Auge/Geheimnis/Rätsel/Schrift/Symbol hits. |
| S2325-18 | [ru.wikipedia, "Noita (игра)"](https://ru.wikipedia.org/wiki/Noita_(%D0%B8%D0%B3%D1%80%D0%B0)) | read 2026-12-08 | ru | The Russian article: gameplay, development, reception. Zero глаз/секрет/шифр/символ hits. |
| S2325-19 | [Pikabu, Noita tag](https://pikabu.ru/tag/Noita): [hardcore-roguelike post](https://pikabu.ru/story/khardkornyiy_rogalik_noita_magiya_dinamit_pauchi_nogi_10081626), [fan-art post](https://pikabu.ru/story/nabrosok_po_noita_8908764), [text-less post](https://pikabu.ru/story/noita_7764808) | read 2026-12-08 | ru | Two text bodies (a wand-constructor recommendation; a fan-art post describing the pixel simulation) and one post with no text. 0 глаз in all three. |
| S2325-20 | [Ruliweb 통합검색, `noita`](https://bbs.ruliweb.com/search?q=noita) | read 2026-12-08 | ko | Search page: a 2019 Early-Access news item and ~20 player posts (wand talk, "noita 해봄?"). No eye post. |
| S2325-21 | [Naver blog search, 노이타 눈](https://search.naver.com/search.naver?where=blog&query=%EB%85%B8%EC%9D%B4%ED%83%80+%EB%88%88) | read 2026-12-08 | ko | Result page: the held 2021 DCinside post, namuwiki's Noita article and wiki.gg's snow entry ("뭉친 눈" = packed snow). No new Korean body. |
| S2325-22 | DCinside Noita gallery subject searches: 눈, 문자, 암호, 비밀, 메시지, 글자, 평행, 해결, 풀렸, 이스터에그, 룬, 히든, 동쪽, 서쪽, 아홉 | read 2026-12-08 | ko | Fifteen result lists. The eye-touchpoint set is six posts; two are new bodies (S2325-23, S2325-24) and two are title-only (11467, 12693). |
| S2325-23 | [DCinside 16587, "눈 비밀 풀렸다는거 같은데??"](https://gall.dcinside.com/mgallery/board/view/?id=noita&no=16587) | 2024-05-11 | ko | Title: "I think the eye secret got solved??"; body, in full: "기대되노" ("looking forward to it"). No method, no link, no screenshot text; comments 0. |
| S2325-24 | [DCinside 20036, "이게 맞나 싶긴 한데…"](https://gall.dcinside.com/mgallery/board/view/?id=noita&no=20036) | 2026-11-26 | ko | A player describes auto-translating a decoded string: "why on earth does a cat come up lol… if that's how it translates it's just funny. Does a cat even appear in this game?" |
| S2325-25 | Route and refusal batch: jeuxvideo.com `www`/`m` forums; forum.canardpc.com; gamekult; fr/de/pl Fandom; namu.wiki; arca.live/b and /r; 4pda; spieleforum; forum.pcgames; gamestar community; gamezone; 4players; gamersglobal forum; gameswelt forum; hfr; pclab; ixbt; stopgame forum; playground; purepc; miastogier; gamezilla; gram.pl; gamecaptain; spieletipps; dzen; post.naver; clien; inven; Steam guide text-search in five languages; YouTube local-language queries; Wayback CDX | 2026-12-08 | — | HTTP statuses and shell sizes are tabulated in `results/gather_2325_20261208/RECEIPTS.md`. No body was obtained from any of these. |

## Information

| ID | Statement | Source | Date | Already covered? |
| --- | --- | --- | --- | --- |
| F2325-1 | **The Korean record has more dated touchpoints than the chain in F2248-23, and its only solution claim is a rumour with no method.** The Noita gallery holds a 2024-05-11 post whose whole body is "기대되노" under the title "눈 비밀 풀렸다는거 같은데??" — "I think the eye secret got solved??" / "looking forward to it". Two earlier posts by the same handle (kazhan) ask the question and get no answer: 11467 (2021-06-12) "그 눈 암호는 아직 안풀렸냐" ("is that eye cipher still unsolved?") and 12693 (2022-01-14) "오랜만에 왔는데 그 눈깔 암호 어떻게됐냐" ("back after a while — what happened with that eye cipher?"). The 2024 post falls **32 days after Epilogue 2** (2024-04-09) and gives no method, link or screenshot text; its comment count is 0 today. | S2325-23; S2325-22 for the two title-only posts | 2026-12-08 | **No.** F2248-23 gives the Korean chain as 2021-03-24 → 2026 video essay → 2026-11-26 keypad post. The 2022 ask, the 2024 solution rumour and the four-year spacing are absent. Limit: Korean 눈 covers both the wall and the Buried Eye, and this post does not say which; S2248-27 already records that the two are not distinguished in Korean. The claim is a rumour, not a reading. |
| F2325-2 | **The 2026 Korean attempt was machine translation of the decoded letters, and it produced nonsense.** A second post on the same day as the held keypad post (20035) reports pressing through with "자동번역" ("auto-translation") while doubting it, and being shown the word "cat": "왜 뜬금없이 고양이가 왜 나오느냐고… 이 게임에 고양이가 애초에 나오긴 하냐?" ("why on earth does a cat come up… does a cat even appear in this game?"). The author states the only thing they know about the game is that it is a roguelike. | S2325-24 | 2026-11-26 (read 2026-12-08) | **No.** F2220-39 and F2248-23 record the keypad → English → Norwegian → "보고싶다" chain from 20035; this is a **different** post, same day, reporting a different translated output ("cat"). Together they show the Korean 2026 attempt was two translation guesses from the same decoded string, not two cipher attempts. |

Fewer than three facts were accepted across the whole corner (two), as the brief allows; nothing was padded in
to reach three.

## Ideas

**No Idea row is accepted.** Neither fact forces a prediction about the published glyphs: F2325-1 dates a
rumour and F2325-2 describes a translation guess, and neither constrains labels, order, windows or sets. The
corner therefore adds no test to the docket.

## Read but not counted

- **The remaining 13 DTF items** in the 29-item Noita set were screened, not read whole: a Remedy job essay, a
  *Who's Lila* review, a *Cinderia* developer post, two "best games" lists, a *Risk of Rain 2* post, a Steam
  sale note, a Valve awards note, an SHKD: ZIMA note and three off-topic asks. Their full-text scans give only
  idiom "глаз" hits ("закрыть глаза", "призыв магического глаза" in another game's description) — background,
  no eye statement.
- **S2325-1's unique detail** — that Purho's 2008 Gamma 256 entry *Bloody Zombies* uses nearly the same sand
  algorithm — is absent from the record but is engine lineage, not an eye property; it decides nothing.
- **Two Korean image posts** touched by the 이스터에그 search — 10945 (2021-05-04, "맵 이거뭐임?", "what is this
  on the map?") and 17342 (2025-01-09, "이거 이스터에그 맞나여>?") — have empty text bodies; their content is
  an image, and images are barred. They are recorded here so a later step does not re-open them by title.
- **14184 (2022-09-06)**, "이 글자 뭐임?" / "이게 그 피 넣으면 빨간색 불 들어오는 그 글자임?" ("what are these
  letters?" / "is this that letter that lights up red when you put blood in it?") is about the in-game rune
  mechanism, not the wall.
- **The dcinside 2021 post (17338062)** stays as 2248 read it; it was not re-read.
- **The five Tistory bodies, three Pikabu posts, the three Wikipedia articles and the Wykop posts** are
  counted as sources for what they contain, but none contains a statement about the eyes, so none feeds a fact.

## Refusals (all dated 2026-12-08)

- **jeuxvideo.com** — HTTP 403 Cloudflare interstitial on `www` and `m`, desktop and mobile user-agents.
- **CanardPC** — an explicit "click to prove you are not an AI bot" gate; not defeated.
- **Fandom** (fr, de, pl, ko) and **namu.wiki** — 403 Cloudflare.
- **arca.live** — Cloudflare challenge on `/b/noita`, `?mode=list` and `/r/noita`.
- **gamestar.de/community**, **forum.pcgames.de**, **gamezone.de**, **spieleforum.de**, **4pda.to** — 403.
- **gry-online forum search**, **Steam guide text search** (five languages), **DTF comment API**, **Habr API**,
  **Tistory old `/search/`**, **Naver Post**, **dzen** — client-side shells, 404/400 or empty result sets.
- **The Wayback Machine** — "Internet Archive services are temporarily offline" (503) for the CDX index; no
  archive route existed for the French forum.
- **DDG, Mojeek and Marginalia** — challenge page or no results; discovery used in-site search only.
- **DCinside comments** — "전체 댓글 0 개" on the new posts; the comment endpoint still refuses guests (2248).

## Five-line plain summary

1. I read the French, Polish, German, Russian and Korean community record for the eye messages and found two
   dated Korean posts our notes do not hold, and no French, Polish or German body at all.
2. Every French forum (jeuxvideo.com, CanardPC, Gamekult) and every German forum (GameStar, PC Games, GameZone,
   Gameswelt, Spieleforum) answered with a bot wall, a dead host or a client-side shell, and the Internet
   Archive was offline, so those three corners are unreadable rather than empty.
3. The Russian layer is readable and silent: all twenty-nine DTF items that mention the game were enumerated
   and thirteen were read in full, three Pikabu stories were opened, and none of them contains a sentence about
   the eyes.
4. Korea gave the step's only new material: a 2024-05-11 post titled "I think the eye secret got solved??"
   with no method, two earlier unanswered asks from 2021 and 2022, and a second 2026-11-26 post where a player
   auto-translated the decoded output and got the word "cat".
5. Nothing in the corner predicts anything about the published glyphs, so no test was added; nothing was
   tested, counted, built or fitted, and no readable text appeared.

## Limits

- **Reading time is about 65 minutes of wall clock (19:10–20:15 UTC), under the brief's 120-minute floor.** The
  shortfall is the corner's small readable size plus the walls above, not a skim: every named place was probed,
  the DTF Noita set was enumerated and its readable items read in full, the DCinside gallery was swept by
  fifteen subject keywords, and the Korean blog layer was closed by a complete five-item result set. What
  remained reachable after that was off-topic one-line posts, restaurant and pet blogs, and 2019 launch news;
  padding with re-reads or title-only items is forbidden, so the step closes here and says so.
- **The Korean "눈" ambiguity is unresolved by the bodies themselves.** F2325-1 is recorded as a rumour about
  "the eye secret" without deciding which eye; 2248's S2248-27 makes the same point for 2026.
- **Two of the six Korean eye posts are title-only** (11467, 12693) and count nothing; their dates are cited
  only inside F2325-1's chain, with the empty bodies stated.
- **The dcinside subject-search correction is procedural, not a fact about the eyes**: `s_type=search_subject_memo`
  reaches the eye posts that 2248 reported as unreachable, so a later lane should search that way rather than
  by gallery numbering alone.
- **No claim about the eye wall's meaning, language, mechanism or solvability** is made or implied. No image,
  audio, game file or Eye input was read. All fetched pages live under ignored `generated/gather_2325/` and are
  deleted once this note is committed; the note and the receipts are the committed record.
