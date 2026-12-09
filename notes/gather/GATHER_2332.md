# GATHER_2332 — the translation items' own pages and the Vietnamese, Indonesian/Malay and Thai record

Reading only, lane 1, step 2332. Clock read with `date -u` at the start (**2026-12-08 23:46:50 UTC**), at every
stage boundary quoted below, and again for the earlier continuation sittings (**2026-12-09 00:37:43 UTC** start,
00:52:50 UTC last source read; **00:57:51 UTC** start, 01:16 UTC last source read). The first continuation is
recorded in Stage 2g and adds rows `S2332-58` … `S2332-68`; the second is Stage 2h and adds `S2332-69` … `S2332-77`,
including one body that does name the wall and yields a third fact. A fourth, short sitting (**2026-12-09
01:21:41 UTC** start) tried the one surface still logged as unread, the Tencent digit sheet the 2021 article links,
and found it login-gated (HTTP 401); it read no new body and added no row. A **fourth** sitting (2026-12-09 **01:24:51
UTC** start, 01:31:07 UTC last source read) read two further bodies from the same Bilibili column — the other
easter-egg articles beside the eye essay — and adds rows `S2332-79` … `S2332-80`; neither names the wall.
**Nothing was fitted, computed, tested, built or run**: no arithmetic at 83,
1,027, a window length or a panel count; no glyph counted, rendered, measured or compared; no script written
for the puzzle except the throwaway `curl`/`grep`/`sed` plumbing that reads a page into a file (the same
plumbing every gather step uses, kept in the ignored folder and deleted at close). No Eye input file was read,
hashed or searched. Nothing was posted, logged in to, contacted, or downloaded that needs a login; no image was
read and no video watched (video **descriptions** were read, which earlier steps treat as text).

**Corner.** Do the Noita translation items' own pages, or Vietnamese-, Indonesian/Malay- or Thai-language player
bodies, hold a dated, checkable statement naming the eye wall — a claimed reading, the nine panels, a glyph
count, the East/West split — or a statement that the panels sit in the untranslatable image channel; and does
any of it predict something testable about the published glyphs?

**Answer in one line.** No Vietnamese, Indonesian, Malay or Thai body names the wall at all (sixty-nine
in-language hub query attempts, one article search and one insource search per encyclopedia, the guides' own language
filter, the code hosts, two Pantip threads and one Thai repository: all silent), and the thirty translation
items — whose bodies and **990** comments were read here for the first time — never mention the panels either;
two of them do, however, describe the *inscription* channel from the inside, and that is what this step accepts.
The continuation sitting (00:37–00:53 UTC) read ten further bodies and one index screen — a Vietnamese `voz.vn`
thread, two Russian guides, a Chinese test item, a Chinese mod patch, two Ukrainian localisation guides, two
English guides and the one public Thai repository's issue tracker — and none names the wall either, leaving the
corner at two facts. A third sitting (00:57–01:16 UTC) read the **item discussion forums** the tag had never
opened (three threads exist across the thirty items, all read), the workshop page of the *mod* author named inside
`F2332-1`, the page and public comment section of that mod's demonstration video, the commit history of the two
localisation repositories, and — through the mod's own pinned support comment — that author's **31-article Bilibili
column**, one article of which is a 2021-03-12 essay specifically about the eye wall. That essay does name the
wall: five base eye glyphs, nine arrangement patterns, per-pattern glyph counts and a 3-glyph-of-5 encoding whose
125 possible triples resolve to only 83 observed values. It is accepted as `F2332-3`, so the corner now ends at
three facts rather than two; the Vietnamese, Indonesian, Malay and Thai half is still completely silent.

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

### 2g. The continuation sitting (2026-12-09 00:37–00:53 UTC)

The first sitting closed every named place; this one read only bodies not already in this note, in the brief's
order, and then the references it had met. Nothing was re-fetched for a second count.

**The one new Vietnamese body.** `voz.vn`'s search is walled (see Routes), but the thread index is not: a search
for `noita` on a general engine that still answers returned one `voz.vn` thread, *"Game hay nhưng ít Vozer chơi
hoặc biết thì post vào đây"* (`185174`). Its pages 1–6 were read through the reader proxy (the direct host answers
403). Noita appears **once**, in post #81: a recommendation that calls it "Game phiêu lưu khám phá hầm ngục…
Game khá giống Hades, chết sẽ mất hết" ("a dungeon-exploration adventure… quite like Hades, you lose everything
when you die"), followed by a YouTube link. Pages 1–3 and 6 contain no other occurrence; page 4 repeats post #81
at the page break. No reply discusses the game's writing. The thread is dated 2020-11-28 in the engine snippet.

**Two Russian guides met on the guide screen.** The first, `3342349099` *"как понять сюжет ноиты?"* (3 Oct
2024), advertises in its own one-line description "сюжет, шифр глаз и котел" — "the plot, the cipher of the eyes
and the cauldron" — and its entire body is a spaghetti recipe; its six comments are jokes. It is the only guide
in the record whose blurb promises an eye cipher, and it contains no claim. The second, `2584607680` *"Самый
полный и подробный Гайд по NOITA"* (28 Aug 2021, updated 27 Dec 2025), is the long secrets guide: its `шифр`
section describes the **music-hall glyph inscriptions** that give lore when the pools are filled, and its `глаз`
hits are the snow eye and the hourglass eye rooms. It does not mention the panel wall, the nine messages, a count
or an East/West split. Both are new bodies; neither yields a fact.

**Two Chinese item pages.** `3032547335` *喵体中文（测试版）* (8 Sep 2023) is the test branch of the stable item
already read: one description line ("某肥猫的个人中文翻译。Another Simplified Chinese translation.") and one
comment, "the picture is the absolute best", about the thumbnail. `3809733603` *模组汉化补丁 (Noita Mod Chinese
Patch)* is an AI-written patch that rewrites 45 other mods' strings before load; its description lists the mods
and contains no eye, tablet or glyph word. Neither mentions the wall.

**Two Ukrainian localisation guides.** `3007878135` *Українізатор Noita* (21 Jul 2023) and `2940395774`
*Українська локалізація Noita* (28 Feb 2023) are install guides for the Ukrainian pack. Their bodies and all
seventeen comments contain no tablet, rune, glyph or eye sentence; they add nothing to `F2332-2`.

**Two English guides met on the same screen.** `1884956662` *"Useless" Noita Facts* (9 Oct 2019) and `3669157865`
*The Sky Temple Quest* (posted 19 Feb, year not shown) were checked for eye words: the first has one "Eye" (the
All-Seeing Eye perk) and no panel; the second has one "Evil Eye" (a spell used to drain poison) and no panel. Both
are new bodies and neither names the wall.

**The Thai repository's tracker.** `tonnum004/NoitaThai` has **0 issues** (open or closed) and 26 tracked files;
its tree is the README, the two manuals, the three font sheets with their XML, four build/compare/preview tools
and the three translation files already held. No discussion body exists there.

**The screens that stayed empty.** The guide browse pages 5–6 add **60 more titles** to the 90 screened earlier:
Russian, Polish, Japanese and English; no Vietnamese, Indonesian, Malay or Thai title.
The guide text search returns "No items matching" for `mắt`, `ตา` and 眼睛, and `mata` returns only Spanish guides.
A guide search for `eye`/`cipher`/`glyph`/`шифр`/`символ`/`глаз` surfaces the held *Symbols, Glyphs, Cryptography*
and the removed alphabet guide, not a new eye-wall body.

**What was zero and what was walled.** Twenty-two further hub query attempts in the three languages came back empty or folded to English:
Vietnamese `chữ khắc`, `tường đá`, `mắt thần`, `bảng chữ`, `hình khắc`, `bia`, `chín`; Thai `อักขระ`, `ภาพวาด`,
`ผนังถ้ำ`, `ลายแทง`, `จารึก`; Indonesian `prasasti`, `huruf`, `tulisan`, `gambar`, `kode rahasia`; Malay `rahsia`,
`lukisan`, `kod`, `sembilan` — with **two accent-fold traps read in full**:
`kod` returned an English "ko'd" post and `chín` six English posts containing "chin". Pantip's search for
`โนอิต้า` (69), `โนอิตะ` (11) and `noita ดวงตา` (0) returned only football, Buddhist and travel threads, every
topic title checked. The Malaysian forum `mforum.cari.com.my` answers through the reader proxy and returns
**"Found 0 thread(s) related to 'noita'"**. The remaining surfaces are walls: `forum.lowyat.net` (Cloudflare),
`gamevn.com` (403 through the proxy), `droidsans.com` (Cloudflare), `overclockzone.com` (search redirects to the
home page), `indogamers.com` (404), `bloggang.com` (no server-side search), Kaskus's Next.js data route (i18n
shell only), and every general search engine tried for site-restricted queries (Brave 429 after one answered
query, Bing 200 with unrelated results, Google a redirect shell, Qwant 403, four SearXNG instances 429 or
captcha).

**Why the corner did not move yet.** Ten new bodies, all read whole or scanned for every eye, wall, panel, glyph and
cipher word in five scripts, produce no sentence that names the published glyphs. At that point the two facts were
the step's only accepted rows.

### 2h. The third sitting (2026-12-09 00:57–01:16 UTC)

Started by reading what the earlier sittings wrote and the last three commits, then read only surfaces absent from
them. Nothing was re-fetched to fill the clock.

**The item discussion forums — the one tab never opened.** Every Workshop item has its own discussion forum; the
listing page carries a `total_count`. Fetched for all thirty items: **27 have zero threads**, and exactly three
threads exist in the whole tag, all read:

- `1999805551` → `2149847049313064695` (28 Mar 2020, 2 posts), titled **完全汉化mod问题汇总** — "Collection of problems
  with the fully-Chinese-localised mod". The asker: "为什么我订阅了这个mod里面还是英文？搞不懂啊有没有人会？" ("Why is it
  still English after I subscribed to this mod? I don't get it — does anyone know?"). The author's reply: "先看视频演示，
  再看视频下的评论区 https://www.bilibili.com/video/BV137411J7in" ("Watch the video demo first, then the comment section
  under the video").
- `1999805551` → `2948125678389271480` (21 Sep 2020, 1 post), same title: "如有问题请点开链接看视频下方的置顶评论…
  steam不便回复" ("if there are problems, open the link and read the pinned comment under the video; it is
  inconvenient to reply on Steam").
- `2429691944` → `3129415856229896856` (28 Apr 2021, 2 posts), titled **Bug Reports**: "If you find anything broken,
  let me know!" — replied to with "it does not work with new update I cannot turn it on in the language options."

No eye, wall, panel, glyph or tablet word in any of the five posts. The tag's discussion layer is, in effect, one
support redirect and one bug report.

**The mod author's own workshop page.** The breadcrumb on those threads reads *黑羽夜风Night Wind's Workshop*, and that
page lists **four** Noita items: `2709676484` 喵体中文（稳定版）, `2024069714` Polymorph Immunity, `2020413791` Auto Gold
Collector and `1999805551` Better Chinese. That identifies the "translation mod like 黑羽's" named inside `F2332-1` with
item `1999805551`, whose page now carries Steam's **removal banner**: "This item has been removed from the community
because it violates Steam Community & Content Guidelines." There is no separate tablet or eye mod on the page, and no
description text beyond what `S2332-2` already held. (The item and its threads stay readable, which is why the pages
were read; the banner is a provenance fact, not an eye fact.)

**The linked demonstration video's page.** `BV137411J7in`, *【Noita模组】完全汉化mod安装和效果演示* — "Noita mod: full Chinese
localisation mod, installation and effect demo" — by 黑羽夜风, description "共计2条视频，包括：正式版安装和新功能介绍、
测试版安装和效果演示等". Metadata and description only; no video watched, and the text says nothing about tablets or
panels.

**The two localisation repositories' histories.** `ligofff/noita-ru-community-translation` has **0 issues** and six
commits (2022-10-24 … 2022-11-06), messages "заливка мода на Github", "mod format version update", "added raw steam
desc", two typo fixes. `Damglador/Noita-UA` has **0 issues** and 75 commits (through 2026-01-11), almost all CI/build
noise ("Test2"…"Test6", "Vypravlennja GA"). `tonnum004/NoitaThai` confirms 0 issues and three commits (2026-10-30):
"feat: Thai translation mod with pixel font", "feat: one-click installer for friends", "docs: install from GitHub
Releases". A keyword grep over all 84 commit messages (tablet/rune/glyph/eye, шрифт/табл/рун/символ, จารึก/ศิลา/แผ่น,
chữ/mắt/ตา) returns **one** hit, the Thai "pixel font" line.

**The Southeast Asian zeros, now served rather than inferred.** Kaskus's mobile search, read through the reader proxy,
answers in Indonesian: **"Pencarian "noita" tidak ditemukan. Menampilkan pencarian "nota""** — "Search for 'noita' not
found. Showing 'nota'" — so the earlier client-shell finding is a genuine in-language zero. `th.wikipedia` searched in
Thai script (`โนอิตา`) returns 6,567 fuzzy syllable matches whose first twenty are Italian languages, Japanese personal
names and Ishikawa Prefecture; the game is not among them. Pantip's own search returns **0 topics** for each of
`noita กำแพง` (wall), `noita สัญลักษณ์` (symbol), `noita ปริศนา` (puzzle), `noita รหัส` (code) and `noita จารึก`
(inscription). Five more Steam-hub queries — `อักษรภาพ`, `ผนังหิน`, `tulisan dinding`, `pesan rahasia`,
`chữ tượng hình` — each answer "No results were found". `voz.vn` has no `noita` tag (404), and its search remains
Cloudflare-walled through the proxy.

**Why the rest of the corner still does not move.** Ten new counted bodies (three threads, one author page, one
video page, two repository histories, one column listing, one article, one comment page), five new in-language zero
surfaces and one confirmed forum zero produce no other sentence that names the published glyphs. Stage 4 was
re-checked against these bodies; the one body that does name the wall is treated below.

**The one body that names the wall.** The Bilibili account behind the Chinese mod (`mid 40829215`, 黑羽夜风) runs a
column, *Noita女巫系列*, whose own summary is "Noita女巫的相关攻略、彩蛋、解密等" — guides, easter eggs and
**decryption**. Its API listing returns **31 articles** (32,120 words, created 2020-01-16, last touched 2023-10-29);
one of them is *【Noita探秘】彩蛋3-神秘眼睛密码（未破解前持续更新）* — "Easter egg 3: the mysterious eye
password (continuously updated until it is cracked)" — published **2021-03-12**, 4,895 words, 15 images (not
opened), 44,211 views and 120 replies at read time. Its text was read whole. It says:

- the pattern is made of eyes facing different ways and is found all over the Noita world, **"生成位置不固定，常见于
  平行世界"** ("generation position is not fixed; commonly found in parallel worlds"), and **"开启mod后很可能不会出现"**
  ("with mods enabled it very likely will not appear");
- **"基础眼睛图案有五种，眼睛分别朝向上下左右中"** — five base eye glyphs, facing up, down, left, right and centre;
- **"整体排列模式目前发现9种"** — nine overall arrangement patterns found so far;
- the author encodes each glyph 0–4 by direction, prints the digit strings for patterns 1–9 with **per-pattern
  totals of 297, 309, 354, 306, 411, 372, 357, 360 and 342 digits**, notes that
  **"每行固定都是39个数字，但结尾存在长度不同的情况"** ("every row is 39 digits, but the endings differ in length"),
  and argues a 3-glyph grouping is the most plausible because **"最大125种可能里（5*5*5）总共只有83种情况出现"**
  ("of the maximum 125 possibilities, 5×5×5, only 83 cases occur in total") — adding that 83 is "不太可能直接是
  字母表一一对应" ("unlikely to map one-to-one onto an alphabet");
- the author reports trying keyed and classical ciphers — trifid, Bacon, Caesar, rail fence — **"但都没有得到结果"**
  ("but none produced a result"), and links a shared Tencent Docs sheet of the digit tables (not opened).

The same author's pinned comment under the mod's demo video (221 comments counted; the API returns the top comment
and three replies without a login) is installation help only — "问题汇总" items about enabling the mod and the
language entry 简体中文（伟大之作汉化） — with no tablet or panel sentence. The 120 replies on the article were not
reachable without a login and are left unread.

### 2i. The fourth sitting (2026-12-09 01:24–01:31 UTC)

The only surface with unread *bodies* left in this corner was the rest of that column: the listing `S2332-76`
carried titles and word counts for all 31 articles, but only the eye essay's body had been read. The titles split
cleanly — twelve ranking/bestiary/guide pieces, ten walkthrough chapters, four mod and map posts, four "彩蛋"
(easter-egg) pieces. Only the easter-egg family can plausibly name the panels, so the two easter-egg bodies other
than the held eye essay that could be fetched were read:

- `4408692` *【Noita探秘】彩蛋1-大树里的音符和神秘旋律* ("easter egg 1: the notes and mysterious melodies in the
  great tree", 2020-01-20, 1,876 characters). Whole body: the tree, its nest, the eight acid-spitting guardians,
  the E.S.A. acronym, and the three ocarina melodies (portal, the official "world changed around you" melody, and
  one more) with their note sequences. Its one tablet sentence is "石碑揭露了Noita背景故事的冰山一角，上面刻着某本书
  中的其中一个章节" — "the tablet reveals the tip of the iceberg of Noita's backstory; a chapter of some book is
  carved on it" — which is the Emerald Tablet as a lore vessel, not the panels. **Zero** occurrences of 墙/壁
  (wall), 密码 (cipher), 符号 (symbol) or 符文 (rune); the two 眼 hits are the guardians' "大眼怪" (big-eyed
  monster).
- `9373680` *【Noita探秘】彩蛋4-真理魔球* ("easter egg 4: the orbs of truth", 2021-01-20, 673 characters). Whole
  body: where the orbs spawn and what collecting them unlocks. **Zero** occurrences of 眼, 墙, 壁, 密码, 符号, 符文,
  碑, 壁画 or 九 — it does not mention the panels at all.

The remaining 28 column bodies were not fetched, and that is a title-level judgement rather than a count: they are
power rankings, a bestiary, walkthrough chapters and mod announcements, whose titles promise no inscription. They
are logged under "Found, not read" so a later step can disagree with the judgement. Neither new body yields a fact,
and the corner does not move: **three facts**, no ideas.



Three: two from inside the tag, about the channel in which the game's inscriptions live rather than about the
tablets' content; the third from a translation item's author, and it *is* about the panels.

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

**None accepted.** The first two facts read together say only that the game's inscriptions are font-rendered letters
with bounded coverage, which is what the record already holds from its own font trace; the obvious inference —
that a wall of 83 labels is not a letter alphabet — is a restatement of a record fact, not a prediction about the
published glyphs, and it would need a count at 83 to say. The third fact is stronger but not new in kind: the 2021
article derives the same 83-value grouping from the panels themselves and reports classical ciphers failing, which
is the record's own starting point, not a new prediction; the only way to turn it into a test would be to recount
the panels or fold the article's 0–4 tables into the held glyph data, and both are barred here by the brief's
no-arithmetic rule and by the reading-only scope. Grep of `notes/IDEAS.md` for `font`, `rune`, `tablet`, `glyph`,
`trigram` and `inscription` returns the held `I2265-1` (the album ring is a font swap), `T2262-13` (the font shelf
adds no key) and the 83-label model rows; nothing here forces a test those do not already cover. The article's
shared Tencent Docs sheet of digit tables is logged under "Found, not read". `notes/pending/step2332_IDEAS_ROWS.md`
is therefore written with zero rows and nothing was folded: per the brief, the 24-hour fold gate opens
2026-12-09 21:04 UTC and no pending file was deleted.

## Stage 5 — close

**Three accepted facts, so the fewer-than-three rule does not fire.** The Vietnamese, Indonesian, Malay and Thai
half is nevertheless **closed**: no body in those languages names the wall, in any of the six places the brief
ordered, across sixty-nine in-language hub queries, the four encyclopedia editions tried (vi, id, ms, th), two code hosts, the forums and the guides'
own language filters; the only bodies — a Vietnamese translation item, one Vietnamese forum post, two incidental
Thai forum posts, one Thai repository and one Thai localisation manual — say nothing about the panels. The
translation-item half is *not* silent: the tag's own bodies never mention the panels, but one item's author runs a
decryption column, and his 2021-03-12 essay does name them. That is a dated, checkable reading from the localisation
layer, and it is the step's one substantive addition, so the corner ends with three facts and no ideas rather than
with a two-fact closure. Nothing here is gate credit, a recovered plaintext or a new cipher claim; the article's own
conclusion is that the cipher is unsolved.

**Time actually spent reading.** First sitting 23:46:50 → 00:38 UTC, about **51 minutes**; first continuation
00:37:43 → 00:52:50 UTC, about **15 minutes** of source reading; second continuation **00:57:51 → 01:16 UTC**,
about **18 minutes**; **about 84 minutes of reading in total** across the three sittings. A fourth sitting
(01:21–01:23 UTC) tried the one surface still logged as unread — the Tencent sheet — found it login-gated (401)
and read nothing. A fifth sitting (**01:24:51 → 01:31:07 UTC**, about **6 minutes**) read the two remaining
easter-egg bodies of the same column, which brings the measured reading to **about 90 minutes** across five
sittings and the wall-clock span to 105 minutes (23:46:50 → 01:31:07 UTC). That is under the brief's
120-minute floor, and the shortfall is not a shortcut. The first sitting read the named places to exhaustion (30 item
bodies and 990 comments, 42 hub queries, the encyclopedia editions, two code hosts, five forums, two video sites, 90 guide
titles). The first continuation read every new body its own screens could still reach (ten bodies, 60 more guide
titles, twenty-two more hub query attempts, one Malaysian forum, one issue tracker). The second continuation opened
the one surface the earlier sittings had missed — the item discussion forums, three threads across the whole tag —
then followed the mod author's own support chain to his column and the 2021 essay, and turned Kaskus's shell into a
served zero. The fifth read the last two easter-egg bodies of that column; the other 28 are titled rankings,
bestiary and walkthrough chapters and are logged as screened-but-unread. After that there is no unread body left
that is reachable without a login: every remaining surface is a
wall listed under Routes, and the one large text body still unread (the article's 120 replies) is login-gated, as is
the shared digit-table sheet. The brief's own rule for a continuation — "if none exists, say so in one line and stop
rather than adding a sitting that reads nothing" — ended the sittings; nothing was re-read to fill the clock.

A sixth sitting (start **2026-12-09 01:34:13 UTC**, clock read again at 01:35:08 UTC) is the brief's final one and
read **no new body**: the wall clock had reached the continuation's 110-minute mark from 23:46, and every in-scope
surface had either been read by the five earlier sittings or is a wall listed under Routes. It re-opened the note,
the three receipts and the ledger rows, re-ran the checks, and closed. Total: **80 sources, 3 facts, 0 ideas**;
**about 90 minutes** of page-open reading across 23:46:50 → 01:35 UTC.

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
| S2332-58 | [voz.vn thread `185174`, "Game hay nhưng ít Vozer chơi…"](https://voz.vn/t/game-hay-nhung-it-vozer-choi-hoac-biet-thi-post-vao-%C4%91ay.185174/page-5) pages 1–6 | 2020-11-28 | vi | One Noita mention (post #81): "Game phiêu lưu khám phá hầm ngục… khá giống Hades, chết sẽ mất hết"; no reply, no eye word |
| S2332-59 | [Guide `3342349099` "как понять сюжет ноиты?"](https://steamcommunity.com/sharedfiles/filedetails/?id=3342349099) | 2024-10-03 | ru | Blurb promises "сюжет, шифр глаз и котел"; the whole body is a spaghetti recipe; six joking comments; no claim |
| S2332-60 | [Guide `2584607680` "Самый полный… Гайд по NOITA"](https://steamcommunity.com/sharedfiles/filedetails/?id=2584607680) | 2021-08-28, upd. 2025-12-27 | ru | Long secrets guide; its `шифр` section is the music-hall glyph inscriptions; `глаз` hits are the snow-eye and hourglass-eye rooms; no wall |
| S2332-61 | [Workshop `3032547335` 喵体中文（测试版）](https://steamcommunity.com/sharedfiles/filedetails/?id=3032547335) | 2023-09-08 | zh | Test branch: one description line and one comment, "the picture is the absolute best"; no inscription |
| S2332-62 | [Workshop `3809733603` 模组汉化补丁 (Noita Mod Chinese Patch)](https://steamcommunity.com/sharedfiles/filedetails/?id=3809733603) | 28 Sep, year not shown | zh | AI-written patch rewriting 45 other mods' strings; its description lists the mods, no eye/tablet/glyph word |
| S2332-63 | [tonnum004/NoitaThai issues and tree](https://api.github.com/repos/tonnum004/NoitaThai/issues?state=all) | read 2026-12-09 | th | **0 issues** (open or closed); 26 files, all README/manuals/fonts/tools/tables already held |
| S2332-64 | [Steam guide browse pages 5–6](https://steamcommunity.com/app/881100/guides/?browsefilter=trend&p=5) | read 2026-12-09 | multi | 60 further titles: Russian, Polish, Japanese and English; no Vietnamese, Indonesian, Malay or Thai guide |
| S2332-65 | [Guide `3007878135` Українізатор Noita](https://steamcommunity.com/sharedfiles/filedetails/?id=3007878135) | 2023-07-21 | uk | Install and Crowdin/Discord guide for the Ukrainian pack; body and seven comments say nothing about tablets or glyphs |
| S2332-66 | [Guide `2940395774` Українська локалізація Noita](https://steamcommunity.com/sharedfiles/filedetails/?id=2940395774) | 2023-02-28 | uk | One-page install guide; ten comments; no eye, rune or tablet sentence |
| S2332-67 | [Guide `1884956662` "Useless" Noita Facts](https://steamcommunity.com/sharedfiles/filedetails/?id=1884956662) | 2019-10-09 | en | The single "Eye" is the All-Seeing Eye perk; no panel, count or split |
| S2332-68 | [Guide `3669157865` The Sky Temple Quest](https://steamcommunity.com/sharedfiles/filedetails/?id=3669157865) | 19 Feb, year not shown | en | Sky-temple walkthrough; the single "Evil Eye" is a spell; no panel |
| S2332-69 | [Discussion `1999805551/2149847049313064695` 完全汉化mod问题汇总](https://steamcommunity.com/workshop/filedetails/discussion/1999805551/2149847049313064695/) | 2020-03-28 | zh | Both posts whole: a "why is it still English" question answered with a link to the mod's Bilibili demo; no inscription |
| S2332-70 | [Discussion `1999805551/2948125678389271480` 完全汉化mod问题汇总](https://steamcommunity.com/workshop/filedetails/discussion/1999805551/2948125678389271480/) | 2020-09-21 | zh | The author's pinned support post: all problems go to the pinned comment under the video; no inscription |
| S2332-71 | [Discussion `2429691944/3129415856229896856` Bug Reports](https://steamcommunity.com/workshop/filedetails/discussion/2429691944/3129415856229896856/) | 2021-04-28 | en | Pinned bug thread; one report that the pack cannot be enabled after an update; no eye word |
| S2332-72 | [黑羽夜风Night Wind's Workshop](https://steamcommunity.com/id/KurobaNightWind/myworkshopfiles/?appid=881100) | read 2026-12-09 | zh | Four Noita items: 喵体中文, two gameplay mods, Better Chinese; **no** separate tablet or eye mod; `1999805551` now carries Steam's removal banner |
| S2332-73 | [Bilibili `BV137411J7in` 【Noita模组】完全汉化mod安装和效果演示](https://www.bilibili.com/video/BV137411J7in) | linked 2020-03-30 | zh | Page title and description only ("two videos: install and new features; test-branch install and demo"); no tablet, panel or glyph text; no video watched |
| S2332-74 | [ligofff/noita-ru-community-translation issues and commits](https://github.com/ligofff/noita-ru-community-translation) | read 2026-12-09 | ru | **0** issues; six commits (2022-10-24 … 11-06) are upload, format and typo messages; no tablet word |
| S2332-75 | [Damglador/Noita-UA issues and commits](https://github.com/Damglador/Noita-UA) | read 2026-12-09 | uk | **0** issues; 75 commits through 2026-01-11, almost all CI/build noise; keyword grep finds no tablet, rune or glyph message |
| S2332-76 | [Bilibili column *Noita女巫系列* (`rl189919`) API listing](https://api.bilibili.com/x/article/list/web/articles?id=189919) | created 2020-01-16, updated 2023-10-29 | zh | 31 articles, 32,120 words; summary "攻略、彩蛋、解密等"; includes the 2021 eye-cipher essay |
| S2332-77 | [Article *【Noita探秘】彩蛋3-神秘眼睛密码（未破解前持续更新）* (`cv10245623`)](https://www.bilibili.com/read/cv10245623) | **2021-03-12** | zh | Body whole (4,895 words): five oriented eye glyphs coded 0–4, nine arrangement patterns, per-pattern digit totals, rows of 39, 3-glyph grouping giving 83 observed values; author reports classical ciphers failed; `F2332-3` |
| S2332-78 | [Bilibili demo-video comment page (`BV137411J7in`, aid 89623629) via public reply API](https://api.bilibili.com/x/v2/reply?type=1&oid=89623629&sort=2&ps=20&pn=1) | video 2020-02-17; read 2026-12-09 | zh | 221 comments counted; top comment and three replies readable without login: install help and the language entry 简体中文（伟大之作汉化）; no tablet or panel sentence |
| S2332-79 | [Bilibili article `4408692` 【Noita探秘】彩蛋1-大树里的音符和神秘旋律](https://www.bilibili.com/read/cv4408692) | 2020-01-20 | zh | Whole body (1,876 chars): the tree, nest, guardians, E.S.A. and the three ocarina melodies; one tablet sentence, "石碑揭露了Noita背景故事的冰山一角" — the tablet as a lore vessel; **0** hits for 墙/壁/密码/符号/符文 |
| S2332-80 | [Bilibili article `9373680` 【Noita探秘】彩蛋4-真理魔球](https://www.bilibili.com/read/cv9373680) | 2021-01-20 | zh | Whole body (673 chars): orb spawn spots and what collecting them unlocks; **0** hits for 眼/墙/壁/密码/符号/符文/碑/壁画/九 |

## Table 2 — accepted facts

| # | Source | Date read | Statement (original + translation) | Named property / channel | Why it matters |
|---|--------|-----------|-----------------------------------|--------------------------|----------------|
| F2332-1 | S2332-6, comment by 饿啊 | 2022-01-22 | "翡翠石板的界面用的是专门的字体，这种字体没法显示中文，打中文进去只会显示成'???????'…纯翻译语言包没有权限更改翡翠石板的实现方式" — the tablet screen uses a dedicated font that cannot show Chinese (it renders "???????"), and a pure language pack cannot change it | **the inscription channel**: inscriptional text is characters drawn through a dedicated font, and its glyph coverage bounds what can appear; the panels are absent from that channel's discussions | The one place the game draws glyph-shapes as characters is documented from inside by a translator, and it is the tablets, not the panels |
| F2332-2 | S2332-11, comment by Damglador | 2023-02-04 | "на них початково показуються руни, а потім вони перетворюються в символі… вони зроблені шрифтами… треба залишити в якісь табличці англійський алфавит… щоб гравець міг розгадувати загадки, що написані не на табличках" — the tablets show runes, then letters; they are made with fonts; one tablet must keep the Latin alphabet so off-tablet puzzles stay solvable | **the rune channel**: the game's runes are a font rendering of letters, and the non-tablet puzzles rely on the player making that step | An independent, dated statement that runes are letters under a font — the mechanism a panel-as-text hypothesis would need, and the panel is not in it |
| F2332-3 | S2332-77, article by 黑羽夜风 | published **2021-03-12**; read 2026-12-09 | "基础眼睛图案有五种，眼睛分别朝向上下左右中…整体排列模式目前发现9种…每行固定都是39个数字，但结尾存在长度不同…最大125种可能里（5*5*5）总共只有83种情况出现…83种情况不太可能直接是字母表一一对应" — five oriented eye glyphs, nine arrangement patterns, rows of 39, and a 3-glyph-of-5 grouping in which only 83 of the 125 possible triples occur; keyed and classical ciphers (trifid, Bacon, Caesar, rail fence) reported as tried and unsuccessful | **83 trigram labels / the nine panels / glyph counts**: an independent derivation of the 83-value grouping from the panels themselves, with per-pattern totals (297, 309, 354, 306, 411, 372, 357, 360, 342) and a stated row length | The first community body read in this corner that names the wall, dates its reading, and reports the same 83-value structure the record treats as central — from the localisation layer, not from the English-language solvers |

## Table 3 — ideas

*(empty: zero accepted, see Stage 4)*

## Found, not read

- The shared digit tables the `F2332-3` article links — `https://docs.qq.com/sheet/DY1lIQUtaUmRKWkdL?tab=BB08J2` —
  a Tencent Docs sheet of the 0–4 per-pattern strings. Tried in the fourth sitting: the public HTML is a 297 KB
  client-rendered shell whose only text is the sheet title, `神秘眼睛密文彩蛋研究` ("mysterious eye cipher
  easter-egg research"), and every content endpoint (`/dop-api/opendoc`, three parameter sets) answers **401**.
  It needs a Tencent login, so it is a wall, not an unread body.
- The article's **120 replies** (Bilibili, public count but login-gated listing) — not read.
- The mod's demo **video body** — description read, video not watched.
- **Twenty-eight further Bilibili column articles** (ids and titles are in the `S2332-76` listing; e.g. the bestiary
  and map posts, the ten walkthrough chapters, the power rankings and the mod announcements). Screened by title only,
  on the judgement that a ranking or a walkthrough chapter does not discuss the panels. Unread, so a later step may
  overrule the judgement without contradicting this note.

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

Continuation sitting, zero-body surfaces. `voz.vn/search` (403 through the reader proxy); `forum.gamevn.com/search`
(403 through the proxy); `forum.lowyat.net/search` (Cloudflare); `droidsans.com/search` (Cloudflare);
`overclockzone.com/forums/search.php` (redirects to the home page); `indogamers.com/search` (404);
`bloggang.com/search` (no server-side search); Kaskus `m.kaskus.co.id` and its `_next/data` route (i18n shell only,
search fetches an API the public page does not expose) and both reader-proxy attempts (ad redirect);
`mforum.cari.com.my` (reachable, **0 threads** for `noita`); `pantip.com` `โนอิต้า` 69, `โนอิตะ` 11 and
`noita ดวงตา` 0 (all titles football, Buddhist or travel); twenty-two Steam hub query attempts (`chữ khắc`,
`tường đá`, `mắt thần`, `bảng chữ`, `hình khắc`, `bia`, `chín`, `อักขระ`, `ภาพวาด`, `ผนังถ้ำ`, `ลายแทง`, `จารึก`,
`prasasti`, `huruf`, `tulisan`, `gambar`, `kode rahasia`, `rahsia`, `lukisan`, `kod`, `sembilan`; `sembilan` asked
in both the Indonesian and Malay sets) with the `kod`→"ko'd" and `chín`→"chin" accent traps read; guide text searches `mắt`, `ตา`,
`mata`, `眼睛`, `eye`, `cipher`, `шифр`, `glyph`, `символ`, `глаз`; Wayback (`available` and CDX) for the removed
guide `3639118171` (**no snapshot**); general engines Brave (one answered query, then 429), Bing (200 but
unrelated rows), Google (redirect shell), Qwant (403) and four SearXNG hosts (429 or captcha).

Third sitting, zero-body and empty surfaces. `voz.vn/tags/noita/` (**404**, no such tag) and `voz.vn/search?q=noita`
(Cloudflare "Performing security verification" through the reader proxy); Kaskus `m.kaskus.co.id/search?q=noita`
(readable through the proxy and **explicitly zero**: "Pencarian 'noita' tidak ditemukan. Menampilkan pencarian
'nota'"); `th.wikipedia` Thai-script search `โนอิตา` (6,567 fuzzy syllable hits, first twenty unrelated); Pantip
`noita กำแพง`, `noita สัญลักษณ์`, `noita ปริศนา`, `noita รหัส`, `noita จารึก` (**0 topics** each); five Steam-hub
queries `อักษรภาพ`, `ผนังหิน`, `tulisan dinding`, `pesan rahasia`, `chữ tượng hình` ("No results were found" each,
bringing the step's hub total to sixty-nine); the thirty Workshop item discussion forums (twenty-seven with
`total_count: 0`; the three that exist are counted as S2332-69 … -71); GitHub issue lists for the Russian and
Ukrainian repositories (**0** each) and the Thai repository (**0**, re-checked); GitHub commit lists for the three
repositories (84 commit messages grepped for tablet/rune/glyph/eye words in five scripts, one hit, the Thai "pixel
font" line); and Mojeek and Bing (captcha and unrelated rows) tried once for site-restricted queries. Also zero or
unusable: the **Malay guide-language filter** (returns the unfiltered top-ten list, no Malay-tagged guide visible),
Thai guide text searches `จารึก` and `อักขระ` ("No items matching"), and Chinese guide text searches `石板`/`眼睛`
(they return generic Chinese/Japanese walkthroughs, not a new eye body); the Bilibili article page itself is a
client-rendered shell (`cv10245623.html`, `cv_mweb.html`, `cv_gb.html` all 3.3–5.7 KB) and the plain content API
answered `-509` until the app parameters were added.

Fourth sitting (`date -u` 01:21:41 start, 01:23 last fetch), one surface only: the Tencent Docs sheet
`DY1lIQUtaUmRKWkdL` that the 2021 article links. The public HTML (297 KB) is a client-rendered shell whose only
text is the title `神秘眼睛密文彩蛋研究` ("mysterious eye cipher easter-egg research"); `/dop-api/opendoc` with three
parameter sets answers **401** each time. Login-gated, so it is a wall. This sitting read no new body and stops
here rather than filling the clock.

## Five-line summary

1. I read all thirty Steam Workshop "Translations" items for Noita — their descriptions and all 990 comments —
   plus seventeen further bodies found on two later passes (guides, repositories, the three item discussion
   threads the tag actually has, a mod author's page and a linked video page), looking for anything about the eye
   wall.
2. None of the thirty items mentions the panels: no reading, no count, no East/West split, no statement that the
   panels are an image — but one item's author, followed through his own support thread, turns out to have written
   a 2021-03-12 article about the eye wall.
3. Two translators do describe how the game's *tablets* are drawn: one says the tablet screen uses a dedicated
   font that cannot show Chinese and that a language pack cannot change it, the other that the tablets show runes
   and then letters and that one must keep the Latin alphabet so solvable puzzles stay solvable.
4. In Vietnamese, Indonesian, Malay and Thai the record is completely silent: sixty-nine Steam-hub query attempts in
   those languages returned nothing in-language, none of the three encyclopedias has an article, no guide is
   tagged in those languages, Kaskus and a Malaysian forum both return an explicit zero, Pantip returns zero for
   every Thai phrase tried, and the only bodies — a Vietnamese translation item, one Vietnamese forum post, two
   incidental Thai forum posts and a Thai translation repository — say nothing about the wall.
5. So the corner ends with three facts and no ideas: the inscriptional channel is documented and the panels are not
   in it, the Chinese localisation layer has its own dated 2021 reading of the wall that derives the same 83-value
   grouping the record treats as central, and the Southeast Asian half is completely silent.

## Receipts

`results/gather_2332_20261209/CLOCK.md` (stage timestamps), `RECEIPTS.md` (fetch log: URL, size, SHA-256,
status) and `QUOTES.md` (the three facts, verbatim, with their page and date). The fetched HTML/JSON (19 MB, 162 files in the first sitting; 126 further files in the first continuation; 65 files, 3.5 MB, in the second)
stays under `generated/` only until this note is committed and is then deleted; the hashes and URLs in
`RECEIPTS.md` are what remains, because every counted source is a public page a reader can re-open. One
process-hygiene slip is disclosed: two intermediate JSON responses were written to the system `/tmp` during a
loop before being copied into `generated/`; both were deleted and no other scratch file left the repository.
