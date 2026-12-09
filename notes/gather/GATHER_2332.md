# GATHER_2332 — the translation items' own pages and the Vietnamese, Indonesian/Malay and Thai record

Reading only, lane 1, step 2332. Clock read with `date -u` at the start (**2026-12-08 23:46:50 UTC**) and at
every stage boundary quoted below. **Nothing was fitted, computed, tested, built or run**: no arithmetic at 83,
1,027, a window length or a panel count; no glyph counted, rendered, measured or compared; no script written
for the puzzle except the throwaway `curl`/`grep`/`sed` plumbing that reads a page into a file (the same
plumbing every gather step uses, kept in the ignored folder and deleted at close). No Eye input file was read,
hashed or searched. Nothing was posted, logged in to, contacted, or downloaded that needs a login; no image was
read and no video watched (video **descriptions** were read, which earlier steps treat as text).

**Corner.** Do the Noita translation items' own pages, or Vietnamese-, Indonesian/Malay- or Thai-language player
bodies, hold a dated, checkable statement naming the eye wall — a claimed reading, the nine panels, a glyph
count, the East/West split — or a statement that the panels sit in the untranslatable image channel; and does
any of it predict something testable about the published glyphs?

**Answer in one line.** No Vietnamese, Indonesian, Malay or Thai body names the wall at all (thirty-seven
in-language hub queries, one article search and one insource search per encyclopedia, the guides' own language
filter, the code hosts, two Pantip threads and one Thai repository: all silent), and the thirty translation
items — whose bodies and **990** comments were read here for the first time — never mention the panels either;
two of them do, however, describe the *inscription* channel from the inside, and that is what this step accepts.

## Controls, run before reading

The brief says the four controls are fixed and all true; one of them is not true as written, and the reason
matters, so it is recorded before anything else.

**(a) Failed as a grep, holds as a fact.** `grep -ril` over `notes/` for the ten strings returns **six files**.
The hits are check-string artefacts, not visits:

- `th.wikipedia` matches the English phrase "bo**th Wikipedia**" in `notes/IDEAS.md:1561` and
  `notes/check/CHECK_2259.md:120`, because in a basic regular expression `.` matches any character. There is no
  Thai Wikipedia body in the record (`grep -F "th.wikipedia" notes/` → 0).
- `gamek` matches **Gamekult**, the French outlet already held as `S2164-14` (`notes/gather/GATHER_2325.md:40`,
  `:87`, `:171`, `:244`; `notes/gather/GATHER_2161.md`; `:2164`; `notes/check/CHECK_2164.md`). The Vietnamese
  outlet GameK is a different domain and appears nowhere.

With `grep -rilF` (fixed strings) all ten return **no** file: `voz.vn` 0, `kaskus` 0, `pantip` 0,
`vi.wikipedia` 0, `id.wikipedia` 0, `th.wikipedia` 0, `gamek` 0, `tinhte` 0, `detik` 0, `kompas` 0. A bare `voz`
hits only `GATHER_2248.md`, the Pikabu word "nevozmozhno" the brief names. The substantive control — that no
Southeast Asian body is in the record — therefore holds, and reading proceeded; the defect is in the check
string, not in the record. This is the one place where a stated control was untrue as written, and it is reported
rather than quietly re-run.

**(b) Holds.** `S2330-26` is the 30-item census; `S2330-35` … `S2330-38` are four English item bodies, none a
translation. No translation item's description or comment appears in `notes/` (`grep -rl` for the item ids
`2709676484`, `2921365704`, `1999805551`, `3163123930` → no file).

**(c) Holds.** `grep -c -i "vietnam\|indonesia\|malay\|thai"` → `GATHER_2325.md` **0**, `GATHER_2328.md` **0**,
`GATHER_2330.md` **2**, and both of those are the language census line "Vietnamese 1" in `S2330-26`. No held hub
sweep used a Vietnamese, Indonesian, Malay or Thai query word.

**(d) Holds.** `notes/pending/step2332_IDEAS_ROWS.md` did not exist.

## Stage 1 — the screen (23:47–00:00 UTC)

The Workshop `Translations` tag was re-opened only to read its **item ids** (31 links: 30 items plus one
repeated card), because `S2330-26` held a census of titles, not ids. That re-open earns nothing and is not in
Table 1. The screen then listed, per place: 30 Workshop items (five Chinese, four Russian, three Japanese, two
Ukrainian, three Finnish/English round trips, one Vietnamese, one Esperanto, one Toki Pona, four pixel-font
items, one Turkish — held — and four that are not translations); the Steam hub's discussion search in three
languages; `voz.vn` and `gamevn` for Vietnamese; `Kaskus` and `lowyat` for Indonesian and Malay; `Pantip` for
Thai; three Wikipedias; the two code hosts; the guides' language filter; and the two video sites. Nothing was
counted at this stage; a link only collected would have gone under "Found, not read", and in the event every
link collected was read.

## Stage 2 — the reading (00:00–00:31 UTC)

### 2a. The thirty translation items, bodies and comments

Every item page was fetched (`sharedfiles/filedetails/?id=…`), its description read in full, and **every**
comment read: the page shows ten, and the rest were paged through the public comment endpoint
(`/comment/PublishedFile_Public/render/<owner>/<id>/?start=…`), which returns the same HTML blocks. The
`total_count` on each item sums to **990** comments; 756 of them are beyond the first page and were read here for
the first time. Four items report zero comments.

What the corpus looks like. The thirty items are thin where translations are old and enormous where one is
popular: "Better Chinese" (`1999805551`, 2020-02-17) carries 438 comments and 386,840 subscriptions, "Russian
translation by Neonomi" (`3163123930`, 2024-02-18) 110 comments and 15,276 subscriptions, the Ukrainian
"Language" item (`2921365704`, 2023-01-21) 77, "ECS法术实验室" (`2927128293`) 37, "English to Finnish to English"
(`2429691944`, 2021-03-19) 36, "Less Inaccuracies" (`2963870452`) 32, the Russian "Community Fixes"
(`1993236486`, 2020-02-09) 31, "Complete English" (`3059530047`, 2023-10-24) 30. The rest are between 0 and 26.

What the corpus contains. The overwhelming majority is gratitude, achievement questions, bug reports about
individual strings and one running joke — the thumbnail of "Better Chinese" is read by dozens of commenters as
the goatse image, in five languages, which is the single most repeated sentence in the whole tag and has nothing
to do with the puzzle. The substantive layer is the *anatomy of the text*: `translation.csv` keys, the pixel
fonts that must be extended glyph by glyph, which strings a pure language pack cannot reach, and the tablets.

**The eye wall is named zero times.** Across 990 comments and 30 descriptions, `grep -i` for `eye`, `глаз`,
`очі`, `око`, `眼睛`/`眼球`/`眼`, `눈`, `目`, `rune`, `рун`, `符文`, `glyph`, `symbol` in five scripts returns no
sentence about the panels. The only eye words are the boss name `Kolmisilmän silmä` (translated as "Глаз
Трёхглазого", "eye of the three-eyed", with a joke reply about "Ноги Трёхглазого", legs of the three-eyed) and a
commenter's sore eyes from a small font. That is the step's cleanest negative: the community that reads this
game's every string for a living never treats the wall as a string. The word itself is in the string tables, but
as other things: the Russian community table (`S2332-33`) carries `item_evil_eye` ("Паха Сильмя", Paha Silmä),
`perk_remove_fog_of_war` ("Всевидящее око", all-seeing eye) and a `statusdesc` lyric that begins "Открывай глаза,
вижу я" / "Open your eyes, I see" — and the wall is not among the keys.

Two comments do describe the *inscription* channel, and they are the facts accepted in Stage 3.

### 2b. The Steam hub, in the three languages

Forty-two queries against `app/881100/discussions/search/?q=` — sixteen Vietnamese, fourteen Indonesian, twelve
Thai — with the accent trap of 2330 in mind, and every non-empty result set was read to confirm its language:

- **Vietnamese.** `mắt` 7 rows, `bí ẩn` 6, everything else zero. The seven are English posts whose text contains
  "mat"/"mats" (alchemy mats, "matted hair"); the six contain "an" and "Bi". `bức tường`, `thông điệp`, `mật mã`,
  `ký hiệu`, `câu đố`, `chữ`, `giải mã`, `bức tranh`, `hình vẽ`, `tường`, `nhân vật`, `bí mật`, `cổ ngữ`,
  `chữ viết` → **"No results were found"**.
- **Indonesian.** `dinding` 1, `sandi` 7, `misteri` 1, `simbol` 1, the rest zero. The four are "I **dind**'t",
  "**sandi**er/sandy", "mistery", "simbols" — English, with one typo in each direction. `mata`, `pesan`,
  `teka-teki`, `kode`, `rahasia`, `dinding batu`, `mata-mata`, `tulisan kuno` → zero.
- **Thai.** All twelve zero, including the two transliterations of the game's name (`โนอิตา`, `โนอิต้า`), which is
  the check that Thai players have not simply written the title in Thai script.

That is the same result 2330 got for Turkish and Portuguese and 2328 for Spanish and Italian, from a completely
disjoint word list: **the hub has never held a post in these languages about anything, let alone the wall.**

### 2c. Vietnam

`vi.wikipedia` has **no article**: the search for the game returns one hit, the "The Steam Awards" page, which
lists `[[Noita (trò chơi điện tử)]]` as a redlink, and `insource:"Noita"` returns two pages — that same awards
page and a 2020s television-series episode list whose interwiki line reads `fi:Luettelo televisiosarjan Siskoni
on noita jaksoista`. There is no game article to read, and what exists says nothing about the game.

`voz.vn` is **Cloudflare-walled**: `/search/?q=noita` returns the "Performing security verification" shell (HTTP
403) directly and through a reader proxy. `gamevn.com`'s search is walled the same way (403). No Vietnamese forum
thread about the game was reachable, and a general web search for a `voz.vn` Noita thread returned only
off-topic gaming threads (a "share good games" megathread, a Dwarf Fortress thread, a game-AI thread).

The **Vietnamese translation item** (`3716720604`, posted 2026-04-29) is the one Vietnamese body in the tag: an
AI-assisted translation of "toàn bộ UI, menu và nội dung chính" with a Vietnamese font, nine comments, all
gratitude plus one offer to contribute corrections. It does not mention any inscription.

The **guides' own language filter** (the `requiredtags[]=Vietnamese` select, not the `?l=` parameter, which only
localises the chrome — the same trap 2330 recorded) returns **no guide at all**, and the free-text guide search
`tieng viet` returns "No items matching your search criteria".

The **code hosts**: GitHub's repository search returns 0 for `noita viet`, `noita tieng viet`, `noita viet hoa`,
`noita việt hóa`; GitLab's project search (`search=noita`, 38 projects over two pages) holds no Vietnamese
project. The only Vietnamese-language Noita body outside Steam is a 2023-09-01 YouTube video, "NOITA - Game dành
cho những người bị thần kinh…", whose description is a subscribe-and-buy request with no content about the game's
writing.

### 2d. Indonesia and Malaysia

`id.wikipedia` and `ms.wikipedia` return **0** for the game and **0** for `insource:"Noita"` — not a mention, not
a redlink, nothing. `Nolla` in either edition is a surname or an unrelated word.

`Kaskus`'s search page is a client-rendered shell: the server HTML carries the query string and no results, and
the site's API (`/api/search`, `/api/search/thread`, `/api/search/post`, `searchv2`, …) answers
`Method Search::index() does not exist` or 404. A search-engine pass over `site:kaskus.co.id noita` returned a
terms page, the Kaskus front page and unrelated threads. `lowyat.net`'s search answers 403; `forum.cari.com.my`
no longer resolves; `indogamers.com/search` is 404. The guides' Indonesian filter returns **no guide**, and
GitHub/GitLab return no Indonesian or Malay Noita repository.

### 2e. Thailand

`th.wikipedia` returns **0** for the game and **0** for `insource:"Noita"`.

`pantip.com`'s own search is server-rendered and does work. `q=noita` returns **2 topics** and both were read in
full through the mobile host (`m.pantip.com/topic/…`, which renders the body the desktop page script-renders):

- `41408052` (3 May 2022): a player asking whether *Dead Cells* 2022 is worth buying, adding "อีกเกมที่สนใจคือ
  noita ภาพคล้าย ๆ dead cell" ("another game I'm interested in is Noita, looks like Dead Cells").
- `39220702` (11 Sep 2019): a clip-maker's "10 อันดับเกมสุดฮิตบน STEAM" list, in which **NOITA is number 8**.

`q=โนอิตา` returns 172 topics that are all fuzzy syllable matches (football, a Nobel Prize, Buddhist sermons);
`q=noita เกม` returns 1 (the 2019 list); `q=noita ภาษาไทย` returns 0. The API endpoints behind Pantip's topic
pages (`/api/forum-service/…`) answer 401 "access denied", so the mobile host is the only route and it was enough
for both topics.

The **Thai translation** is not on the Workshop at all: it is a GitHub repository, `tonnum004/NoitaThai`, created
2026-10-30, with a Thai README, a Thai-language manual and a keyed table. Its manual is the most precise
description of the letter channel met in this step: the game "draws text one codepoint at a time with no
shaping", so Thai vowels and tone marks cannot stack, and the mod pre-renders each consonant-plus-marks cluster
into a Private Use Area glyph; the Latin glyphs are copied from the game's own `font_pixel`, `font_pixel_big` and
`font_pixel_huge` sheets, whose cell heights the script lists. It says nothing about any inscription or panel, and
its 3,790-row table has no key for one.

Thai YouTube has a Noita channel, HQRUS, with Thai-titled videos (2024-10-12, 2024-10-26 read); the descriptions
are "สติหลุด" and a subscribe line. No Thai repository, guide, article or forum thread mentions the wall.

### 2f. References met on the way

Two are worth the row. The **font-modding discussion** on the Japanese pixel-font item
(`/workshop/filedetails/discussion/2087910376/2248931052739574715/`, opened 2020-05-20) has the game's own
**developer** "Häml" explaining that a BMFont XML export matches `data/fonts/font_pixel.xml` and that the font
path is declared in `data/translations/en.xml`, with the wand window at 9 px and entering messages at 16 px. It
is a developer statement about the *text* channel, but it decides no named eye property and the file layout is
already held from `F2232-13`, so it is a source row and not a fact. And the guide `3639118171` "Translating the
Noita alphabet" — the one guide whose title promises a glyph key — turns out to have been **removed from the
community** ("This item has been removed… violates Steam Community & Content Guidelines"); only its first two
paragraphs survive, and its own translations are the held ones (TELEPORT, ETERNAL LIFE, RUBEDO, REFRESHING, SEEK
THE ONE).

## Stage 3 — facts

Two, both from inside the tag, both about the channel in which the game's inscriptions live rather than about the
tablets' content.

**`F2332-1`** — the maintainer of the Chinese "喵体中文（稳定版）" item (`2709676484`), answering a request to
romanise the tablets, **2022-01-22**:

> 这个做不到，因为翡翠石板的界面用的是专门的字体，这种字体没法显示中文，打中文进去只会显示成“???????”
> 而且纯翻译语言包没有权限更改翡翠石板的实现方式，所以我干脆把英文原文显示上去了，显示英文总比不显示好。
> 像黑羽大佬做的那种翻译mod才可以做到中文石板，但咱只是个完全不影响游戏的语言包而已。总不能在石板界面打汉语拼音吧（

("That can't be done: the Emerald Tablet screen uses a dedicated font, and that font cannot display Chinese —
typing Chinese in only shows '???????'. And a pure translation language pack has no permission to change how the
tablet is implemented, so I simply displayed the original English; showing English is better than nothing. Only
a translation *mod* like 黑羽's can make Chinese tablets, but mine is just a language pack that does not touch the
game. I can't very well type Hanyu Pinyin on the tablet screen.")

It bears on **the inscription channel**: the tablet is drawn as characters through a *dedicated* font, whose
glyph coverage is the hard limit on what can appear there, and a language pack cannot change it. Why it matters:
this is the one channel in the game in which glyph-shapes-as-characters is documented by the people who tried to
put other characters into it — and it is not the channel the panels are discussed in.

**`F2332-2`** — the author of the Ukrainian "Ukrainian Language" item (`2921365704`), **2023-02-04**:

> Таблички не перекладаються і мабуть не будуть. […] на них початково показуються руни, а потім вони
> перетворюються в символі і проблема в тому, що вони зроблені шрифтами і їх звісно можна підлаштувати під
> українську, але українських рун неіснує. + треба залишити в якісь табличці англійський алфавіт для того, щоб
> гравець міг розгадувати загадки, що написані не на табличках.

("The tablets are not translated and probably won't be. […] They initially show runes, then they turn into
letters, and the problem is that they are made with fonts — they could of course be adapted for Ukrainian, but
Ukrainian runes don't exist. Plus one of the tablets has to keep the English alphabet so that the player can
solve the puzzles that are written not on the tablets.")

It bears on **the rune channel**: the in-game runes are a font rendering of the Latin alphabet (runes, then
letters), which is why a translator cannot localise them, and the game's non-tablet puzzles depend on the player
being able to make that rune-to-letter step from a real alphabet. Why it matters: it is an independent, dated
statement that the game's inscriptional glyphs are *letters under a font*, which is exactly the mechanism a
panel-as-text hypothesis would need — and the panel is not in it.

Why the rest is struck. The Turkish README's pause-screen sentence is `F2330-1` and this step's Turkish re-read
(`2953553747`, 23 comments) adds nothing to it. The Thai manual's one-codepoint renderer is already the record's
byte-bound font trace (`TYPOGRAPHY_AND_RENDER_TRACE_20261024.md`). The developer's `font_pixel.xml` sentence is
background that decides no named property. The 438-comment Chinese thread's other content (achievements, potion
names, the goatse thumbnail, a racist flame that the commenters themselves close) is inventory or noise. The
Russian "Kolmisilmän silmä" discussion is a boss-name translation, not the wall. The `Less Inaccuracies` mod's
"every note in the world cannot be trusted" is about item descriptions.

## Stage 4 — ideas

**None accepted.** The two facts read together say only that the game's inscriptions are font-rendered letters
with bounded coverage, which is what the record already holds from its own font trace; the obvious inference —
that a wall of 83 labels is not a letter alphabet — is a restatement of a record fact, not a prediction about the
published glyphs, and it would need a count at 83 to say. Grep of `notes/IDEAS.md` for `font`, `rune`, `tablet`
and `inscription` returns the held `I2265-1` (the album ring is a font swap) and `T2262-13` (the font shelf adds
no key); nothing here forces a new test that those do not already cover. `notes/pending/step2332_IDEAS_ROWS.md`
is therefore written with zero rows and nothing was folded: per the brief, the 24-hour fold gate opens
2026-12-09 21:04 UTC and no pending file was deleted.

## Stage 5 — close

**Two accepted facts, so fewer than three: the corner closes.** No Vietnamese, Indonesian, Malay or Thai body
names the wall, in any of the six places the brief ordered, and the thirty translation items — the last unread
bodies of the community-language layer — do not name it either. With 2325, 2327, 2328, 2330 and 2331, the
community-language layer is now **read out**: the remaining lanes are technical literature, not players writing
in their own language.

**Time actually spent reading.** 23:46:50 → 00:38 UTC, about **51 minutes**. That is under the brief's
120-minute floor, and the reason is not a shortcut: the named places were read to exhaustion (30 item bodies and
990 comments, 42 hub queries, five encyclopedias, two code hosts, five forums, two video sites, 90 guide titles),
and the only way to fill the remaining hour would have been to re-open held pages, which the brief's own rule for a
continuation sitting forbids ("if none exists, say so in one line and stop rather than adding a sitting that reads
nothing"). The shortfall is recorded rather than padded.

## Table 1 — sources read (counted)

| # | Source | Date | Lang | Read |
|---|--------|------|------|------|
| S2332-1 | [Workshop `1993236486` Russian Translation Community Fixes](https://steamcommunity.com/sharedfiles/filedetails/?id=1993236486) | 2020-02-09 | ru | Whole description (Tablets named first: "Translation of the Tablets, as well as fixing the translation of some more strings") and all 31 comments; scroll-string bugs, no inscription |
| S2332-2 | [Workshop `1999805551` Better Chinese](https://steamcommunity.com/sharedfiles/filedetails/?id=1999805551) | 2020-02-17 | zh | Whole description and all 438 comments: the tag's largest thread; tablet display bugs, font-size complaints, Wikipedia-name mismatches, a goatse running joke, a racist flame closed by other commenters |
| S2332-3 | [Workshop `2087913207` JP Pixel Font – Layout Ed.](https://steamcommunity.com/sharedfiles/filedetails/?id=2087913207) | 2020-05-07 | ja | Whole description; links its sibling font item; no comments |
| S2332-4 | [Workshop `2429691944` English to Finnish to English](https://steamcommunity.com/sharedfiles/filedetails/?id=2429691944) | 2021-03-19 | en/fi | Whole description and all 36 comments: a deliberate Google-Translate round trip played for jokes ("wand connoisseur is expert in rods") |
| S2332-5 | [Workshop `2546741614` Better Japanese Translation](https://steamcommunity.com/sharedfiles/filedetails/?id=2546741614) | 2021-07-14 | ja | Whole description and all 6 comments; the author notes switching the item to "translation" class and that the Emerald Tablets became readable |
| S2332-6 | [Workshop `2709676484` 喵体中文（稳定版）](https://steamcommunity.com/sharedfiles/filedetails/?id=2709676484) | 2022-01-06 | zh | Whole description and all 25 comments; the dedicated-font statement (F2332-1) and a request for pinyin tablets |
| S2332-7 | [Workshop `2830166694` Toki Pona Translation](https://steamcommunity.com/sharedfiles/filedetails/?id=2830166694) | 2022-07-04 | tok | Whole description (two sentences in Toki Pona and English) and all 21 comments; no inscription |
| S2332-8 | [Workshop `2879719193` 汪体中文](https://steamcommunity.com/sharedfiles/filedetails/?id=2879719193) | 2022-10-25 | zh | Whole description (a Q&A about its relation to 喵体中文) and all 9 comments; a comment written in a substitution toy script, no eye content |
| S2332-9 | [Workshop `2883713512` 自然な日本語 Natural Japanese Translation](https://steamcommunity.com/sharedfiles/filedetails/?id=2883713512) | 2022-11-03 | ja | Whole description (eight numbered policy points) and all 9 comments; §7 romanises the tablets so they can be read as Japanese, and a commenter asks whether the mojibake tablets are fixed |
| S2332-10 | [Workshop `2913544815` Ukrainian UI](https://steamcommunity.com/sharedfiles/filedetails/?id=2913544815) | 2023-01-06 | uk | Whole description and all 10 comments; a Czech/Ukrainian letter debate, no inscription |
| S2332-11 | [Workshop `2921365704` Ukrainian Language](https://steamcommunity.com/sharedfiles/filedetails/?id=2921365704) | 2023-01-21 | uk | Whole description and all 77 comments; the runes-to-letters statement (F2332-2), a Є-glyph argument, and a political flame |
| S2332-12 | [Workshop `2927128293` ECS法术实验室](https://steamcommunity.com/sharedfiles/filedetails/?id=2927128293) | 2023-02-02 | zh | Whole description (one line) and all 37 comments; training-ground bugs, language requests |
| S2332-13 | [Workshop `2953553747` Turkish Translation](https://steamcommunity.com/sharedfiles/filedetails/?id=2953553747) | 2023-03-27 | tr | **Re-read** of the held `S2330-3`; description and 23 comments scanned for an addition to `F2330-1` — none |
| S2332-14 | [Workshop `2963870452` Less Inaccuracies](https://steamcommunity.com/sharedfiles/filedetails/?id=2963870452) | 2023-04-17 | en | Whole description and all 32 comments; an argument about whether the game is cryptic on purpose, about item descriptions only |
| S2332-15 | [Workshop `2970299520` Esperantigo](https://steamcommunity.com/sharedfiles/filedetails/?id=2970299520) | 2023-05-02 | eo | Whole description (one sentence) and all 3 comments, all Esperanto thanks |
| S2332-16 | [Workshop `3059530047` Complete English](https://steamcommunity.com/sharedfiles/filedetails/?id=3059530047) | 2023-10-24 | en | Whole description and all 30 comments; the `common.csv`/`translation.csv` key anatomy explained by the author, no inscription |
| S2332-17 | [Workshop `3163123930` Russian translation by Neonomi](https://steamcommunity.com/sharedfiles/filedetails/?id=3163123930) | 2024-02-18 | ru | Whole description (one line) and all 110 comments: Tablet translation, a long "bolt/shot" argument, "Kolmisilmän silmä" rendered as "Глаз Трёхглазого", no wall |
| S2332-18 | [Workshop `3254991584` Noita[==21:9==]ultrawide](https://steamcommunity.com/sharedfiles/filedetails/?id=3254991584) | 2024-05-26 | en/zh | Whole description and all 9 comments; HUD scaling, not a translation |
| S2332-19 | [Workshop `3263471451` Русский (Google Translate)](https://steamcommunity.com/sharedfiles/filedetails/?id=3263471451) | 2024-07-02 | ru | Whole description and all 9 comments; a joke translation, one comment is a chain of machine-translated nonsense |
| S2332-20 | [Workshop `3275327843` Complete English Translation (With Finnish)](https://steamcommunity.com/sharedfiles/filedetails/?id=3275327843) | 2024-06-25 | en/fi | Whole description and its single comment ("wait….what?") |
| S2332-21 | [Workshop `3323619158` CJK Pixel Font](https://steamcommunity.com/sharedfiles/filedetails/?id=3323619158) | 2024-09-03 | zh/ja/ko | Whole description (one sentence); no comments |
| S2332-22 | [Workshop `3381341629` 日本語翻訳改善MOD](https://steamcommunity.com/sharedfiles/filedetails/?id=3381341629) | 2024-12-09 | ja | Whole description (eight itemised corrections) and both comments; the tablet-garbling question appears here and in `S2332-9` |
| S2332-23 | [Workshop `3446781449` Modded Russian Translation by Neonomi](https://steamcommunity.com/sharedfiles/filedetails/?id=3446781449) | 2025-03-17 | ru | Whole description (three words) and all 26 comments; "АБАДДОН" spam and a lightning/bolt argument |
| S2332-24 | [Workshop `3457095839` Better CJK Pixel Font](https://steamcommunity.com/sharedfiles/filedetails/?id=3457095839) | 2025-04-03 | zh/ja/ko | Whole description and all 3 comments; CJK fonts are not applied by the game, which is why the mod exists |
| S2332-25 | [Workshop `3502321037` Ketchup](https://steamcommunity.com/sharedfiles/filedetails/?id=3502321037) | 2025-06-18 | en | Whole description and both comments; a texture joke, included in the tag but not a translation |
| S2332-26 | [Workshop `3619737665` Catgirl's Chaos Grimoire](https://steamcommunity.com/sharedfiles/filedetails/?id=3619737665) | 2025-12-07 | en/zh | Whole description (a changelog) and all 24 comments; a comment explains that multi-line overlap in the info panel is vanilla code a safe mod cannot change |
| S2332-27 | [Workshop `3641192557` Worse Chinese Translation](https://steamcommunity.com/sharedfiles/filedetails/?id=3641192557) | 2026-01-07 | zh | Whole description (one line: Chinese passed twenty times through Google Translate) and all 3 comments |
| S2332-28 | [Workshop `3706346339` English Enemy Names](https://steamcommunity.com/sharedfiles/filedetails/?id=3706346339) | 2026-04-13 | en | Whole description and all 5 comments; the author reports asking Hempuli whether "Hiisi" may be rendered as "Orcs" |
| S2332-29 | [Workshop `3716720604` Noita cho Người Việt](https://steamcommunity.com/sharedfiles/filedetails/?id=3716720604) | 2026-04-29 | vi | Whole description (UI, menus "và nội dung chính", a Vietnamese font, AI-assisted) and all 9 comments |
| S2332-30 | [Workshop `3850526333` Goki's Things 简体中文汉化](https://steamcommunity.com/sharedfiles/filedetails/?id=3850526333) | 2026-12-04 | zh | Whole description (three lines); no comments |
| S2332-31 | [Workshop `2087910376` JP Pixel Font – Visibility Ed.](https://steamcommunity.com/sharedfiles/filedetails/?id=2087910376) | 2020-05-07 | ja | Whole description and all 5 comments; linked from S2332-3 and links the developer discussion |
| S2332-32 | [Discussion "CJK font integration" on `2087910376`](https://steamcommunity.com/workshop/filedetails/discussion/2087910376/2248931052739574715/) | opened 2020-05-20 | en/ja | All 6 posts; the developer Häml names `data/fonts/font_pixel.xml` and `data/translations/en.xml`, 9 px and 16 px sizes |
| S2332-33 | [ligofff/noita-ru-community-translation README](https://github.com/ligofff/noita-ru-community-translation) | created 2022-10-24 | ru | Whole README (five lines: "Мы перевели текста свитков…"), no inscription |
| S2332-34 | [Damglador/Noita-UA README](https://github.com/Damglador/Noita-UA) | read 2026-12-09 | uk | Whole README: credits, install, thanks to Nolla for translation support; no inscription |
| S2332-35 | [tonnum004/NoitaThai README and README_THAI.txt](https://github.com/tonnum004/NoitaThai) | created 2026-10-30 | th | Both manuals whole: install, PUA cluster glyphs, three font sheets, hand-drawing workflow |
| S2332-36 | [NoitaThai `translation_src.csv`](https://github.com/tonnum004/NoitaThai) | read 2026-12-09 | th | 3,790 rows; `booktitle00` = แผ่นจารึกมรกต (Emerald Tablet); no key refers to a panel, and the only "wall" keys are materials (`mat_wood_wall`, `action_wall_horizontal`) |
| S2332-37 | [NoitaThai `tools/build_thai_font.py`](https://github.com/tonnum004/NoitaThai) | read 2026-12-09 | th | Docstring: "Noita draws text one codepoint at a time with no shaping"; atlas widths, cell heights 11/11/15 |
| S2332-38 | [Workshop full-text search](https://steamcommunity.com/workshop/browse/?appid=881100&searchtext=vi%E1%BB%87t) for `việt`, `bahasa`, `ภาษาไทย`, `indonesia`, `melayu` | read 2026-12-09 | multi | One item for `việt` (S2332-29); **0** for the other four |
| S2332-39 | [Hub discussion search](https://steamcommunity.com/app/881100/discussions/search/?q=m%E1%BA%AFt), Vietnamese set 1 (`mắt`, `bức tường`, `thông điệp`, `mật mã`, `bí ẩn`, `ký hiệu`, `câu đố`) | read 2026-12-09 | vi (query) | 7 and 6 rows for two words, every row English by substring; five words zero |
| S2332-40 | Same endpoint, Vietnamese set 2 (`chữ`, `giải mã`, `bức tranh`, `hình vẽ`, `tường`, `nhân vật`, `bí mật`, `cổ ngữ`, `chữ viết`) | read 2026-12-09 | vi (query) | **0** rows for all nine |
| S2332-41 | Same endpoint, Indonesian set (`mata`, `dinding`, `pesan`, `sandi`, `misteri`, `simbol`, `teka-teki`, `kode`, `rahasia`, `dinding batu`, `mata-mata`, `tulisan kuno`) | read 2026-12-09 | id (query) | Four single-row English substrings ("I didn't", "sandy", "mistery", "simbols"); eight words zero |
| S2332-42 | Same endpoint, Thai set (`ตา`, `กำแพง`, `ข้อความ`, `รหัส`, `ความลับ`, `สัญลักษณ์`, `ปริศนา`, `โนอิตา`, `โนอิต้า`, `ดวงตา`, `ผนัง`, `ตัวอักษร`) | read 2026-12-09 | th (query) | **0** rows for all twelve |
| S2332-43 | [vi.wikipedia](https://vi.wikipedia.org/w/api.php?action=query&list=search&srsearch=Noita) search and `insource:"Noita"` | read 2026-12-09 | vi | No article; one hit "The Steam Awards" with a redlink, one TV episode list with a Finnish interwiki |
| S2332-44 | [voz.vn search](https://voz.vn/search/?q=noita) and a reader proxy | read 2026-12-09 | vi | **Walled**: 403 "Performing security verification" directly and through the proxy |
| S2332-45 | [Steam guides, language filter](https://steamcommunity.com/app/881100/guides/?requiredtags%5B%5D=Vietnamese) for Vietnamese, Thai, Indonesian, plus `searchText=tieng viet` | read 2026-12-09 | multi | **No guide** in any of the three languages; the text search returns no item |
| S2332-46 | [GitHub repository search](https://api.github.com/search/repositories?q=noita+thai) for `noita viet`, `tieng viet`, `viet hoa`, `việt hóa`, `indonesia`, `malay`, `thai`, `terjemahan`, `bahasa`, `localization` | read 2026-12-09 | — | Only `tonnum004/NoitaThai` and `ligofff/…-ru-community-translation`; **0** Vietnamese, Indonesian or Malay repository |
| S2332-47 | [GitLab project search](https://gitlab.com/api/v4/projects?search=noita) (38 projects, two pages) | read 2026-12-09 | — | One Russian mirror, one held eye tool, the build-data mirrors; no Vietnamese, Indonesian, Malay or Thai project |
| S2332-48 | [id.wikipedia](https://id.wikipedia.org/w/api.php?action=query&list=search&srsearch=Noita) and [ms.wikipedia](https://ms.wikipedia.org/w/api.php?action=query&list=search&srsearch=Noita): search and `insource` | read 2026-12-09 | id/ms | **0** hits in both, for both queries; `Nolla` in each is an unrelated surname or word |
| S2332-49 | [Kaskus search](https://www.kaskus.co.id/search?q=noita) and six API paths | read 2026-12-09 | id | Client-rendered shell with no rows; the API answers "Method Search::index() does not exist" or 404 |
| S2332-50 | [Pantip search `noita`](https://pantip.com/search?q=noita) | read 2026-12-09 | th | **2 topics**; both read in full on the mobile host (see S2332-51, -52) |
| S2332-51 | [Pantip `41408052`](https://m.pantip.com/topic/41408052) | 2022-05-03 | th | A Dead Cells purchase question ending "อีกเกมที่สนใจคือ noita ภาพคล้าย ๆ dead cell"; no eye word |
| S2332-52 | [Pantip `39220702`](https://m.pantip.com/topic/39220702) | 2019-09-11 | th | A clip-maker's top-ten Steam list with "8. NOITA"; no eye word |
| S2332-53 | [Pantip search](https://pantip.com/search?q=%E0%B9%82%E0%B8%99%E0%B8%AD%E0%B8%B4%E0%B8%95%E0%B8%B2) `โนอิตา`, `noita เกม`, `noita ภาษาไทย` | read 2026-12-09 | th | 172 fuzzy-syllable hits (all unrelated), 1 (S2332-52), 0 |
| S2332-54 | [Steam guide browse, pages 2–4](https://steamcommunity.com/app/881100/guides/?browsefilter=trend&p=2) | read 2026-12-09 | multi | 90 titles screened: English, Russian, Ukrainian, Spanish, Chinese, Japanese, Portuguese; **no** Vietnamese, Indonesian, Malay or Thai guide |
| S2332-55 | [Guide `3639118171` "Translating the Noita alphabet"](https://steamcommunity.com/sharedfiles/filedetails/?id=3639118171) | posted 4 January, year not shown | en | **Removed** from the community; only the intro and the held translations (TELEPORT, ETERNAL LIFE, RUBEDO, REFRESHING, SEEK THE ONE) are visible |
| S2332-56 | YouTube: [`UfX3hnkQvJQ`](https://www.youtube.com/watch?v=UfX3hnkQvJQ) and two HQRUS Thai videos (`SovW5gSUeCo`, `BvBqqsNTkIw`) | 2023-09-01 / 2024-10-12, 2024-10-26 | vi/th | Descriptions only: a subscribe-and-buy line, and "สติหลุด" — no inscription; no video watched |
| S2332-57 | `lowyat.net` search, `gamevn.com` search, `forum.cari.com.my`, `dek-d.com/search`, `modthai.com` | read 2026-12-09 | ms/vi/th | 403, 403, host gone, 404, empty shell — no body obtained |

## Table 2 — accepted facts

| # | Source | Date read | Statement (original + translation) | Named property / channel | Why it matters |
|---|--------|-----------|-----------------------------------|--------------------------|----------------|
| F2332-1 | S2332-6, comment by 饿啊 | 2022-01-22 | "翡翠石板的界面用的是专门的字体，这种字体没法显示中文，打中文进去只会显示成'???????'…纯翻译语言包没有权限更改翡翠石板的实现方式" — the tablet screen uses a dedicated font that cannot show Chinese (it renders "???????"), and a pure language pack cannot change it | **the inscription channel**: inscriptional text is characters drawn through a dedicated font, and its glyph coverage bounds what can appear; the panels are absent from that channel's discussions | The one place the game draws glyph-shapes as characters is documented from inside by a translator, and it is the tablets, not the panels |
| F2332-2 | S2332-11, comment by Damglador | 2023-02-04 | "на них початково показуються руни, а потім вони перетворюються в символі… вони зроблені шрифтами… треба залишити в якісь табличці англійський алфавит… щоб гравець міг розгадувати загадки, що написані не на табличках" — the tablets show runes, then letters; they are made with fonts; one tablet must keep the Latin alphabet so off-tablet puzzles stay solvable | **the rune channel**: the game's runes are a font rendering of letters, and the non-tablet puzzles rely on the player making that step | An independent, dated statement that runes are letters under a font — the mechanism a panel-as-text hypothesis would need, and the panel is not in it |

## Table 3 — ideas

*(empty: zero accepted, see Stage 4)*

## Routes — zero-hit queries, walls and shells (receipts, not sources)

Opened and produced no body: `voz.vn/search` (403 Cloudflare, direct and through `r.jina.ai`); `gamevn.com/search`
(403); `forum.lowyat.net` search (403); `forum.cari.com.my` (DNS gone); `dek-d.com/search` (404); `modthai.com`
(122-byte shell); `indogamers.com/search` (404); Kaskus `/api/search*` (six paths, error or 404); Pantip
`/api/forum-service/…` (401 "access denied"); `html.duckduckgo.com` and `lite.duckduckgo.com` (202 bot shell);
`yandex.com/search` (script-only page); `searx.be` (parked lander); Steam review API for `vietnamese`, `thai`,
`indonesian` (302 to the store front, no JSON); the Steam hub's rate limiter (HTTP 429 on ten of fifty-two
query attempts, retried later and counted); Steam Workshop `filedetails` 429 after twenty rapid fetches, cleared
after ten minutes and finished at 12 s spacing.

Re-reads that earn nothing: `S2330-26` (the tag census, re-opened for ids only) and `S2330-3` (the Turkish item,
whose 23 comments were checked against `F2330-1` and add nothing).

## Five-line summary

1. I read all thirty Steam Workshop "Translations" items for Noita — their descriptions and all 990 comments —
   looking for anything about the eye wall.
2. None of them mentions the panels: no reading, no count, no East/West split, no statement that the panels are
   an image.
3. Two translators do describe how the game's *tablets* are drawn: one says the tablet screen uses a dedicated
   font that cannot show Chinese and that a language pack cannot change it, the other that the tablets show runes
   and then letters and that one must keep the Latin alphabet so solvable puzzles stay solvable.
4. In Vietnamese, Indonesian, Malay and Thai the record is completely silent: forty-two Steam-hub queries in
   those languages returned nothing in-language, none of the three encyclopedias has an article, no guide is
   tagged in those languages, and the only bodies — a Vietnamese translation item, two incidental Thai forum
   posts and a Thai translation repository — say nothing about the wall.
5. So this corner closes with two facts and no ideas, the inscriptional channel is documented and the panels are
   not in it, and the community-language layer is read out.

## Receipts

`results/gather_2332_20261209/CLOCK.md` (stage timestamps), `RECEIPTS.md` (fetch log: URL, size, SHA-256,
status) and `QUOTES.md` (the two facts, verbatim, with their page and date). The fetched HTML/JSON (19 MB, 162
files) stays under `generated/` only until this note is committed and is then deleted; the hashes in
`RECEIPTS.md` are what remains, because every counted source is a public page a reader can re-open.
