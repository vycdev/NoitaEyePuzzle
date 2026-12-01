# Gathering 2232 · What the makers told English interviewers, and what the public build record dates

**No English games outlet names the Eye Messages.** (One English-language body does: the cryptology blog Cipherbrain,
2021-08-07 and 2022-12-21 — already held as [F2148-25](GATHER_2148.md).) Fifty-six Noita press pages across thirteen English outlets
were fetched and screened oldest-first (July 2017 → April 2024) — thirty Rock Paper Shotgun, four Eurogamer, five PC
Gamer, four Polygon, one Kotaku, one Game Developer, two PCGamesN, one GamesIndustry.biz, one Gamereactor and IGN's
search index, with GamesRadar, VG247 and eight further outlets returning nothing retrievable — and not one mentions the eyes, a glyph alphabet, or a hidden language; the only maker speech the press ever quotes about secrecy is the
May 2019 Rock Paper Shotgun pair ("You have to dig for like two hours", "No hints for anyone!"), which our register
already held. The press did report hidden *features* when they surfaced — Rock Paper Shotgun wrote up an undocumented death-replay
editor, with the config-file instructions that enable it, six days into Early Access in September 2019 — so its
silence on the eyes is not a general indifference to secrets. The interview record adds one maker statement the register did not hold: at the September 2019 Reddit AMA, Purho
wrote that modding support was off "since we want to keep some of the secrets secret" and would be turned on "once
the secrets are out" (F2232-37). The talk record adds one
sharply dated fact the register lacked: the maker's CoG 2021 keynote was given on **Thursday 19 August 2021,
15:00–16:00 CET**, not on the November date of its upload, and neither the GDC 2019 session page nor the conference
programme carries an abstract beyond one paragraph or a slide deck. The build record is now dated from four public routes that agree: archived SteamDB branch tables (press build
**2019-10-04**, public **2019-10-11**, and a branch literally named **`noitasecretbeta`**, "1.0 Beta Branch",
present by **2020-10-29** and absent on 2020-09-25), the makers' own 58 dated Steam announcements, their 55-entry
release-notes page, and a GOG Database table of **59 dated builds** whose version strings are build timestamps
(earliest **2019-09-23 23:37**, 1.0 build **2020-10-15 19:09**); the itch page adds **Version 24 = 25 January 2025**. None of it dates an asset: the depot's 751/753 files sit behind one `data/data.wak` pack, so no public
build record can bound when the panels entered. The fourth session closed the last unread English talk bodies and
finished the museum route: an English subtitle translation of the 2021 museum interview does exist, but it stops at
**23:24 of 1 h 56 min** and names nothing; the fifth session swept the free GDC 2019 talk from its own caption track
(**4,869 words, zero** occurrences of secret/eye/glyph/hidden/puzzle/lore/spoiler/cipher/mystery/message) and closed
a dozen further outlet groups; the 2018 Fantastic Arcade stream's Noita demo contains no secrecy language
anywhere in its auto-captions; the 2-hour Aalto lecture was re-swept from its own caption track (12 secrecy-shaped
lines, all accounted for); and three further English outlets — Game Informer, Shacknews, WIRED/The Verge class of
mainstream tech — returned dated negatives or dated maker speech that says nothing about the eyes. A final pass read the
encyclopaedia article's **talk page** as well: two unrelated threads, nothing about the eyes or the `[citation needed]`
tag, so that route is now checked on both sides (F2232-71).

Lane 1, Tier 1, gathering only. Start recorded with `date -u` at **2026-12-01 20:49:19 UTC**; the first session's
last source was read at **21:31 UTC**, the second session ran **21:32 → 21:47 UTC**, the third **21:51 → 22:30**, and
the fourth (the continuation-3 pass) **22:01 → 22:24** (see "Continuation 3" and
"Timing and scope" for the measured accounting and the shortfall against the 120-minute floor). Nothing was run,
tested, measured or fitted; no glyph statistic was computed; the eyes' data was not read. Timed checkpoints are in
[CHECKPOINTS.md](../../results/gather_2232_20261201/CHECKPOINTS.md) and per-body outcomes in
[ROUTES.tsv](../../results/gather_2232_20261201/ROUTES.tsv); every quotation is in
[QUOTES.tsv](../../results/gather_2232_20261201/QUOTES.tsv) with outlet, author, date and URL.

## Stage 0 — bookkeeping

| Check | Result |
| --- | --- |
| Clone synced to origin/main | `main` at `eafe9810b`, `git status -sb` empty, nothing unpushed and nothing uncommitted. Step 2227's continuation left **no** uncommitted files, so no 2227 catch-up commit was needed. |
| Pending rows for the reviewed steps | `notes/pending/` holds one file, `step2231_IDEAS_ROWS.md`. The reviewed steps **2226, 2228 and 2229** have no row file: all three were already folded into [IDEAS](../IDEAS.md) as `<-- Folded … -->` blocks. Nothing to fold. |
| 2230 / 2231 row files | Left untouched, as instructed; 2231's row file is still in `notes/pending/`. |
| Shortlist refresh | [GATHER_SHORTLIST](../GATHER_SHORTLIST.md) carries a new addendum for 2229, 2228 and 2226 (the three folded steps), marking each addition and keeping the ranked twenty unchanged because none of the three proposes a glyph check under 90 minutes. |

## Stage 1 — the English-language press and interview record

Method: each outlet's own Noita index was taken first (topic page, game page, or site search), then the bodies were
fetched and reduced to text and scanned for `eye`, `cipher`, `glyph`, `hidden language`, `secret`, `puzzle`. Bodies
that hit were read in full. Oldest first. For four outlets the index was cross-checked against the outlet's own
yearly sitemap by grepping the URL list for the title word (Kotaku: 7 monthly sitemaps; VG247, GamesIndustry.biz and
Eurogamer: 4, 7 and 5 yearly sitemaps). That is 23 sitemap requests in total, each one page, each grepped and
discarded; no listing was kept.

| Outlet group | Bodies read (date, author) | Maker speech found | Outcome |
| --- | --- | --- | --- |
| **Rock Paper Shotgun** | 30 pages, 2017-07-24 → 2021-03-31 (its topic index worked through; twelve read in the first pass, the rest screened and the ones carrying a secrecy word read): the 2017 announcement, 2019-03-13 preview, 2019-08-29 and 09-09 news, 2019-09-24 Early Access launch, 2019-09-25 secret-replay news, 2019-10-01 "Premature Evaluation", 2019-10-07 Can't Stop Playing, 2019-10-24 mod-support news, 2019-10-25 "very good", 2020-10-15 1.0 launch, 2020-10-16 review, 2021-03-31 Epilogue news, plus the 2018-03-27 GDC sit-down that explains the god-game history, two features (Matt Cox on falling-sand lineage; Sin Vega on technology-as-magic), five roundups and mod items | Only the May 2019 interview (already [F2156-13](../DEV_STATEMENTS.md)) and patch-note reprints | **Dated negative for the eyes.** No body names them |
| **PC Gamer** | 5 bodies read of 7 indexed: review (2020-10-14 22:56 UTC), hidden-replay news (2019-09-25), "PC Gamer plays" (2021-08-16), Early Access news (2019-08-29, Andy Chalk) and a gif roundup (2019-09-30) | Journalist's description only | **Dated negative** |
| **Eurogamer** | 4 bodies (the complete set per its sitemaps 2017–2024): announcement 2017-07-25 (Jeffrey Matulef), feature 2019-03-19 (Christian Donlan), review updated 2020-11-07, Epilogue 2 news 2024-04-09 | None | **Dated negative** |
| **Polygon** | 4 bodies: 2018-03-22 GDC piece, 2019-08-29 release-date news, 2019-09-25 review, 2019-10-18 "gold recipe" video item | 2018 piece quotes **Olli Harjola** on the five-year development and on Spelunky's influence; nothing on secrets | **Dated negative for the eyes; one new dated maker quotation about development length** |
| **Kotaku** | 1 body: 2019-09-24 impressions (Riley MacLeod). Its seven sampled monthly sitemaps (2019-03, 09, 10; 2020-10, 11; 2021-03; 2024-04) list **exactly one** Noita URL | None | **Dated negative** |
| **Game Developer** | The 2019 GDC video page (dated 2020-01-06) and the site's two-page Noita search; the 2019-03-13 "Road to the IGF" interview is already in the register | Session summary only | **Dated negative** |
| **PCGamesN** | 2 bodies plus its Noita index: Epilogue patch notes, Epilogue 2 (2024-04-09) | Patch-note reprint | **Dated negative**; Epilogue 2 already [S2150-14](../gather/GATHER_2150.md) |
| **GamesRadar** | 0 bodies retrievable: site search returns no Noita item, `/noita/` and `/noita-review/` are 404 and 503 | — | **Dated negative, retrieval-level** |
| **VG247** | 0 bodies: search page body carries no result text and the 2019/2020/2021/2024 sitemaps contain **zero** Noita URLs (their sitemaps are partial) | — | **Dated negative, retrieval-level** |
| **GamesIndustry.biz** (cited by the above; not on the task's list) | 1 body: Brendan Sinclair, **2019-02-22**, "Noita from idea to execution in a dozen years (and counting)" — a real interview with **Petri Purho**; its sitemaps 2019–2025 contain exactly this one Noita URL | Purho on design iteration and the deer/urine anecdote; no secrets, no eyes | **New dated maker interview; negative for the eyes** |
| **English Wikipedia** (tertiary, read as a claim source) | The Noita article's "Secrets" section | No maker quotation | The section **does name the Eye Messages as unsolved** and asserts, with **"citation needed"**, that they "do not appear when using mods and are generated by the game engine itself rather than loaded from the game files" — an uncited encyclopaedia claim (F2232-14) |

The contrast case that makes the silence informative: RPS's 2019-09-25 news reports an *undocumented in-game feature*
(a disabled death-replay editor) one day after a Reddit post and prints the folder path to enable it. The English
press demonstrably covers hidden features when they surface at launch; the eyes surfaced in October 2020 and were
never covered.

## Stage 2 — talk and conference records

| Item | What the public record says | Outcome |
| --- | --- | --- |
| GDC Vault session "Exploring the Tech and Design of 'Noita'" ([play/1025695](https://www.gdcvault.com/play/1025695/Exploring-the-Tech-and-Design)) | Session name, one-paragraph overview ("scaling up the falling sand simulation … integrating destructible rigid body physics … emergent physics based gameplay"), speaker Petri Purho, Nolla Games, track **Independent Games Summit**, event **GDC 2019**. The page body contains **no slide, PDF or transcript link** (grep for `.pdf` and `media.gdcvault.com` returns only a thumbnail PNG). | Session record read; **no abstract beyond the overview, no deck** |
| GDC Vault search, keyword `noita` and keyword `nolla` | Both return **exactly one** session — the same one. No second Nolla talk exists in the Vault index. | Enumerated |
| `media.gdcvault.com` slide probes | Eight guessed paths under `/gdc2019/presentations/` all return **403**. Calibration on the same host: the known Baba Is You deck (`/gdc2020/presentations/Reading%20the%20rules_Teikari_Arvi.pdf`) returns **200** and a deliberately bogus name returns **403**, so on this bucket 403 means "no such object", not "blocked". | **No public deck at any guessed name**; a differently-named file cannot be excluded, only the eight guesses |
| CoG 2021 keynote | The conference's own **full programme PDF** places "Keynote by Petri Purho, Chair: Mike Cook" at **15:00–16:00 CET on Thursday 19/08/2021**, plenary. The programme prints a session line only; **no abstract**. The ITU video page adds publication **2021-11-04**, the tag line "Plenary - Keynote", and an author field that misspells the speaker as "Petri Perhi"; it carries no deck link. | **New dated talk fact** (F2232-8): the talk was 19 August 2021, the upload 4 November |

## Stage 3 — public build dating

Live SteamDB is closed to anonymous readers: `steamdb.info/app/881100/`, `/depots/` and `/history/` all return
**403** on 2026-12-01, and nothing was done to get around it. The Wayback Machine has, however, captured those same
public pages repeatedly, and the captured branch tables are server-rendered. Seventeen archived snapshots were read
(ten app pages, three depot pages, one branch page, one depot page from 2025 and two repeats), plus the depot listing.

| Snapshot | Public branch | Other branches it lists | What it dates |
| --- | --- | --- | --- |
| 2019-10-19 | build **4279396**, updated 2019-10-11 15:55 UTC | `press` **4258732** (2019-10-04 20:50, "the press build"); `noitabeta` 4293634 (2019-10-18); `noitabeta_mods` (2019-10-16); `noitadev` 4279315; `oldversion` 4246174 | The **earliest archived build record of any kind**: a press build on 4 October 2019, ten days after Early Access opened |
| 2020-02-27 | 4709555, updated 2020-02-24 17:54 UTC | **`noitasecretmodderbuild`** — description "Beta beta branch" (2020-02-24 17:57); `noitabeta`, `noitadev`, `old_version` | A maker branch named *secret* existed **by February 2020** (F2232-10) |
| 2020-09-25 | 5291361, updated 2020-07-15 11:45 UTC | `noitabeta`, `noitadev`, `noitadev2`, `fix_*`, `old_version`; **no secret branch** | The window before 1.0 |
| 2020-11-05 | 5754433, updated 2020-10-29 15:38 UTC | **`noita1.0`** "Press/influencer beta branch"; **`noitasecretbeta`** — description "**1.0 Beta Branch**" (2020-10-29 15:38); `noitabeta`, `noitadev`, `noitadev2` | The secret beta channel appeared **between 2020-09-25 and 2020-10-29** (F2232-11) |
| 2020-11-27 | **5875997**, updated 2020-11-24 17:58 UTC | `noitasecretbeta` **5886923** (2020-11-26 16:14) — the secret branch built again after 1.0; `noitabeta` and `noitadev2` at 5886923 | The post-launch beta traffic on the secret channel |
| 2021-05-27, 2021-08-13, 2021-09-21, 2021-10-07 and 2022-05-04 | 6590931, updated 2021-04-23 17:11 UTC (identical in all five captures) | `noitasecretbeta` present at the same build in all five | The Epilogue build, unchanged for a year |
| 2024-04-13 (app) and 2024-05-12 (depots) | 13987331 (2024-04-08) then 14220662 (2024-04-30) | `update_20240214` **13451050** "Older version of Noita (to help with your old save games)"; `noitasecretbeta` frozen at **10656369, 2023-02-28** | The old-save branch and the last date the secret branch ever moved |
| 2025-01-14 (depots) | **15345724**, 2024-08-12 19:13 UTC | `noitabeta` 15345458; same `update_20240214` | The Epilogue 2 build |
| 2026-04-07 (depots) and 2026-09-26 (app) | **17130612**, built 2025-01-25 14:03, updated 14:42 UTC | `noitabeta` 17129670; `update_20240812` 15345724 "Older version of Noita (to help with old mods)"; `privatebranches` field = **1** | **No public build has changed since 25 January 2025** |

The makers' own distribution page corroborates the same dates from the other side: [nollagames.itch.io/noita]
lists a 1.3 GB `noita-windows.zip` at **"Version 24"** and a devlog running
**2023-12-13 → 2025-01-25** (Jan 25 2025, Aug 12 2024, Apr 30 2024, Epilogue 2 Apr 08 2024, Feb 14 2024, Jan 18
2024, Dec 21 2023, Dec 15 2023, Dec 13 2023 …). Those post *texts* are the same announcements the register already
holds (2222/2213), so they earn no second credit; the **dates** and the "Version 24" upload count are the new part.
(**Corrected in F2232-26 below:** the earliest entries were not paginated away — the index lists all 38 posts, back to
2019-09-24, and the "earlier posts need the paginated view" line in the first session was wrong.)

The makers' own page also gives a **version ladder**, which no other record here supplies: each devlog post
carries a zip with a version number and an upload date — **Version 20 on 8 April 2024** (Epilogue 2), **Version 21 on
30 April 2024**, **Version 23 on 12 August 2024**, **Version 24 on 25 January 2025** — each agreeing to the day with
the Steam build date above. Version 22 was not located on the pages read.

Two honest limits. First, a build record dates **builds, not assets**. Second, the depot's own file listing
(archived SteamDB depot pages, 2024-04-13 and 2025-11-19) shows **"Files 751"** for the 8 April 2024 manifest and
**"Files 753"** for 25 January 2025, 1.53 GiB, and one `data/data.wak` pack: every art asset is behind that single
archive, so no public record exposes a per-file or per-asset date. The rendered name table (670 rows on the 2025 page,
a `Total` row that does **not** equal the header count) is partial, so "no file named for the eyes" is weak evidence;
what does stand is that the rune font ships as `data/fonts/font_pixel_runes.png` and `font_pixel_runes.xml` at the
depot's top level, and no rendered row contains "eye" or "glyph".

**Conclusion for stage 3: a dated build chronology exists and is usable to bound builds (2019-10-04 → 2025-01-25,
with one branch literally named for a secret beta), but no public build record dates when the eye assets entered the
game.** That is the dated negative the task asked for, with the route named.

## Stage 4 — the remaining lane-1 routes

| Route | Attempt | Outcome |
| --- | --- | --- |
| Museum Noita-day stream or recorded programme | The 2021 creator-interview recording (`youtube.com/watch?v=-g7ecK9L7_c`, published 2021-12-09) is a public VOD route and is the only one found; the museum's own Twitch VOD route remains unknown (2227). Captions were **not** read: the step's rules forbid a downloader/transcript service for talk bodies, and the recording is Finnish-language museum material whose speech would need ASR. | **VOD route exists; speech unread** → "Found, not read" |
| 2021 community survey published results | One targeted search plus the curator's own 2022-02-21 retrospective; she describes the project's sources and says the academic results were "to be published … between 2022 and 2024" | **Dated negative**: no survey results sheet, questionnaire or respondent data is published; the results went into the exhibition and the papers (F2232-18) |
| CoG 2021 keynote slides | Programme PDF and ITU page both checked (Stage 2) | **Dated negative**: no deck, no abstract beyond one line |

## Sources

| ID | Body and scope actually read |
| --- | --- |
| S2232-1 | Rock Paper Shotgun, Noita topic index (`/games/noita`) and **30 pages**, 2017-07-24 → 2021-03-31; each reduced to text and scanned, the ones with a secrecy word read in full. Body list in ROUTES.tsv |
| S2232-2 | PC Gamer, Noita topic page and 5 bodies: [review](https://www.pcgamer.com/noita-review/) (2020-10-14 22:56 UTC), [hidden replay](https://www.pcgamer.com/noita-has-a-hidden-replay-feature-that-lets-you-export-gifs-of-your-glorious-deaths/) (2019-09-25), [PC Gamer plays](https://www.pcgamer.com/pc-gamer-plays-emily-is-away-assassins-creed-valhalla-noita-total-war-rome-remastered/) (2021-08-16), [Early Access news](https://www.pcgamer.com/noita-the-game-that-simulates-every-pixels-physics-releases-in-early-access-this-september/) (2019-08-29) and a gif roundup (2019-09-30) |
| S2232-3 | Eurogamer, Noita game index plus sitemaps 2017/2019/2020/2021/2024; **4 bodies** read, including [the 2017 announcement](https://www.eurogamer.net/the-swapper-and-crayon-physics-devs-unite-in-simulated-side-scrolling-roguelike-noita) and [the 2019-03-19 feature](https://www.eurogamer.net/glorious-pixel-physics-rule-in-noita) |
| S2232-4 | Polygon, 4 bodies: [2018-03-22 GDC](https://www.polygon.com/2018/3/22/17151578/pixel-art-game-noita-nolla-games-gdc/), [2019-08-29](https://www.polygon.com/2019/8/29/20838549/noita-spelunky-rogue-like-steam-release-date/), [2019-09-25 review](https://www.polygon.com/reviews/2019/9/25/20883940/noita-review-pixel-fire-burnt-rogue-like/), [2019-10-18 gold recipe](https://www.polygon.com/2019/10/18/20920789/noita-gold-recipe-video-pc-steam) |
| S2232-5 | Kotaku, [2019-09-24 impressions](https://kotaku.com/noita-is-a-delightful-game-where-you-can-destroy-every-1838376682) and seven monthly sitemaps (2019-03, 09, 10; 2020-10, 11; 2021-03; 2024-04) |
| S2232-6 | Game Developer, [the 2019 GDC video page](https://www.gamedeveloper.com/design/video-understanding-the-remarkable-tech-and-design-of-i-noita-i-) (dated 2020-01-06) and the site's Noita search results (2 pages) |
| S2232-7 | PCGamesN, Noita index and 2 bodies: [Epilogue patch notes](https://www.pcgamesn.com/noita/epilogue-update-patch-notes), [Epilogue 2](https://www.pcgamesn.com/noita/epilogue-2-steam) (2024-04-09) |
| S2232-8 | GamesRadar site search and two Noita URLs (404, 503) |
| S2232-9 | VG247 search page and sitemaps 2019/2020/2021/2024 |
| S2232-10 | GamesIndustry.biz, [Brendan Sinclair's 2019-02-22 interview](https://www.gamesindustry.biz/noita-from-idea-to-execution-in-a-dozen-years-and-counting), and its sitemaps 2019–2025 |
| S2232-11 | English Wikipedia, [Noita (video game)](https://en.wikipedia.org/wiki/Noita_(video_game)), the "Secrets" section and its references |
| S2232-12 | GDC Vault, [session 1025695](https://www.gdcvault.com/play/1025695/Exploring-the-Tech-and-Design), plus Vault search for `noita` and `nolla` |
| S2232-13 | `media.gdcvault.com` slide probes: 8 guessed `gdc2019/presentations/` paths (403 each), the Baba deck (200) and a bogus name (403) as calibration |
| S2232-14 | IEEE Conference on Games 2021, [full programme PDF](https://ieee-cog.org/2021/assets/full-program.pdf), 14 pp, Thursday 19/08/2021 page |
| S2232-15 | ITU, [The Design History of Noita](https://video.itu.dk/video/71884487/the-design-history-of-noita), publication 2021-11-04 |
| S2232-16 | SteamDB live: `app/881100/`, `app/881100/depots/`, `app/881100/history/` — all **403** to an anonymous request |
| S2232-17 | Wayback captures of `steamdb.info/app/881100/`: 2019-10-19, 2020-02-27, 2020-09-25, 2020-11-05, 2021-05-27, 2022-05-04, 2024-04-13, 2026-09-26 (branch tables) |
| S2232-18 | Wayback captures of `steamdb.info/app/881100/depots/`: 2024-05-12, 2025-01-14, 2026-04-07 (branch tables and `privatebranches` field) |
| S2232-19 | Wayback captures of `steamdb.info/depot/881101/` (2024-04-13) and `steamdb.info/depot/881101/history/` (2025-11-19): header counts, sizes, packages and the visible name table |
| S2232-20 | Nolla Games, [Noita on itch.io](https://nollagames.itch.io/noita) and its [devlog](https://nollagames.itch.io/noita/devlog): the 1.3 GB zip with its version numbers (20, 21, 23, 24) and the dated post list 2023-12-13 → 2025-01-25, plus three post bodies |
| S2232-21 | *The Spelunky Showlike* / Into the Depths, [RSS](https://thespelunkyshowlike.libsyn.com/rss): the five Noita parts' titles and publication times |
| S2232-22 | AaKoo's Game Lab, ["2021 – A Very Noita Year"](https://aakoosgamelab.com/2022/02/21/2021-a-very-noita-year/), 2022-02-21, the curator's own retrospective |
| S2232-23 | Steam store `appdetails` for 881100 (public API), release date field only |
| S2232-24 | noita.wiki.gg `Eye_Messages` and `Version_history`, and noita.fandom.com `Eye_Messages` — all **403** live |
| S2232-25 | The same two pages read through Wayback: wiki.gg capture 2026-09-01, Fandom capture 2025-12-23 (lead sections and the "Engine Value Generation" heading) |
| S2232-26 | Kultima, Ojanen & Nylund, ["Noita: A Long Journey of a Game Idea"](https://doi.org/10.26503/todigra.v7i1.2186), ToDiGRA 7(1), the repository text of the 2024 paper: the survey and timeline sentences read (printed pp. 169–170) |

## Information

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2232-1 | S2232-1 … S2232-10, 49 press pages, 2017-07-24 → 2024-04-09 | **The dated negative of stage 1**: no English-language press body read here names the Eye Messages, quotes a maker about them, or describes a hidden language in Noita. Covers nine outlet groups and one extra interview outlet; it is not a census of English games writing |
| F2232-2 | S2232-1, RPS 2021-03-31, Alice O'Connor, body: "FEATURE: [REDACTED] might affect your reality!" followed by four lines of nine `[REDACTED]` tokens | The press reprinted the makers' redacted SECRETS block **verbatim**; the headline ([F2213-7](../gather/GATHER_2213.md)) was already ours, the body reprint is new. It shows the press honoured the redaction rather than probing it |
| F2232-3 | S2232-1, RPS 2019-09-25 (six days after Early Access opened), Craig Pearson: "There is a death replay feature in the game, disabled by default!" and the `AppData\LocalLow\Nolla_Games_Noita` path | **The contrast case**: an undocumented hidden feature was reported, with instructions, from a Reddit post. The post's own date was not read, so the interval is "Early Access week", not "one day"; what stands is that the press will write up a hidden feature it can describe |
| F2232-4 | S2232-10, GamesIndustry.biz, Brendan Sinclair, 2019-02-22, Purho: "Programming stuff is in some ways a bit easier to do because you have a better [understanding]" and the deer/urine anecdote | A **dated maker interview the register did not hold**. It is about design iteration, and it names no secret, no eye and no hidden language — so it neither helps nor contradicts an Eye claim |
| F2232-5 | S2232-4, Polygon 2018-03-22, the only maker quotation in the set: Harjola on the team "working on Noita for about five years" and on Spelunky's influence | Dated maker speech on development length, in a GDC-week piece; no secrets. Mild evidence that the eyes were not a talking point in 2018 press either |
| F2232-6 | S2232-12, GDC Vault 1025695: overview "scaling up the falling sand simulation to support large continuous worlds and integrating destructible rigid body physics … emergent physics based gameplay"; track Independent Games Summit, GDC 2019 | The GDC 2019 session's **only public abstract**. It describes physics and design, names no secret. The Vault search returns exactly one Noita/Nolla session |
| F2232-7 | S2232-13: eight 403s at `media.gdcvault.com/gdc2019/presentations/…`, the Baba deck 200, a bogus name 403 | **No public deck** at any guessed name for the GDC 2019 talk. The calibration is what makes the 403s meaningful; a differently named file is not excluded |
| F2232-8 | S2232-14, CoG 2021 programme, Thursday 19/08/2021: "15:00-16:00 CET (Plenary) **Keynote by Petri Purho** Chair: Mike Cook" | **The talk's date**: 19 August 2021, plenary, one hour. The upload (S2232-15) is 2021-11-04, so an upload date is not an event date. No abstract printed |
| F2232-9 | S2232-16: three SteamDB URLs return **403** to anonymous requests on 2026-12-01 | A dated negative for the live route, recorded rather than worked around |
| F2232-10 | S2232-17, 2020-02-27 capture: `noitasecretmodderbuild` — "Beta beta branch", build 4709555, 2020-02-24 17:57 UTC; public 4709555 at 17:54 UTC | The makers ran a **separately named beta channel for modders in February 2020**, and the word they chose for it was *secret*. A naming habit, not evidence about content |
| F2232-11 | S2232-17, 2020-09-25 and 2020-11-05 captures: the September table has **no** secret branch; the November table lists `noita1.0` ("Press/influencer beta branch") and **`noitasecretbeta`** ("1.0 Beta Branch"), both at build 5754433 by 2020-10-29 15:38 UTC | **The secret beta channel appeared between 25 September and 29 October 2020** — i.e. around the 1.0 launch. The description says what it was for ("1.0 Beta Branch"); the name does not licence a claim about the eyes |
| F2232-12 | S2232-17/S2232-18, build chain: 4279396 (2019-10-11) → 4709555 (2020-02-24) → 5291361 (2020-07-15) → 5754433 (2020-10-29) → 6590931 (2021-04-23) → 10656369 (2023-02-28, last `noitasecretbeta` move) → 13987331 (2024-04-08) → 14220662 (2024-04-30) → 15345724 (2024-08-12) → **17130612 (2025-01-25, still current on 2026-09-26)** | A **usable dated build chronology** for the public branch, 2019-10-04 → 2025-01-25, with a press build ten days after Early Access opened and no public build for the last 22 months |
| F2232-13 | S2232-19, depot 881101: header "Files **751**" for the 8 April 2024 manifest and "Files **753**" for the 25 January 2025 one, "Total size on disk is 1.53 GiB", `data/data.wak`, `data/fonts/font_pixel_runes.png`, `data/fonts/font_pixel_runes.xml`; **zero** rendered rows contain "eye" or "glyph" | **The limit that matters**: every asset sits behind one `data.wak` pack, so public file listings cannot date the panels. A correction is recorded here because an early draft read "672" off the table's `Total` row: that row counts only the 670 rows the page rendered, while the header counts 751/753 files, so the visible listing is **partial** and absence of a name in it is weak evidence. What stands is the rune font's filename and the absence of any *header-level* file named for the eyes |
| F2232-14 | S2232-11, Wikipedia "Secrets": "some of the latter, like the Eye Messages, remain unsolved to this day. These messages, along with the also unsolved Cauldron Room, are coded in such a way that they do not appear when using mods and are generated by the game engine itself rather than loaded from the game files. **[citation needed]**" | An English tertiary body that **does** name the eyes, and an **uncited** technical claim. Its provenance is now traced: the Fandom article says "The messages are rendered using the engine, and do not have any sprites associated with them" (already [F2208-31](../gather/GATHER_2208.md), [F2211-40](../gather/GATHER_2211.md)), while the wiki.gg article's archived text of 2026-09-01 has the mod-suppression sentence and **no** engine/sprites sentence at all. So the encyclopaedia's second half is a community sentence with the citation dropped, not a finding — and it does not settle the 2025 community talk of "the eye sprites in the files" (I2208-3) |
| F2232-15 | S2232-21, RSS: "Into the Depths: Noita – Part 1" 2020-04-03 23:06, Part 2 2020-04-17, Part 3 2020-05-01, Part 4 2020-05-15, Part 5 2020-05-29 (all +0000) | **Five** dated English maker interviews, not one. Only Part 5's speech has ever been read (register, 2020-05-29). Parts 1–4 are four unread English maker interviews, which is the largest single gap this step found |
| F2232-20 | S2232-21, the show's own notes for each part: Part 3 — "we discuss Noita's worldbuilding, **secrets in game culture**, games as toys, tutorialization (or lack thereof) …"; Part 5 — "… and where the boundaries of the game might actually be" | **The pre-1.0 episode that is about secrets is Part 3, published 2020-05-01**, five months before 1.0 and before any community report of the panels. If any early English maker remark about hidden content exists, that is where it is. The notes are the hosts' words, not the makers', so they predict a topic, not a statement |
| F2232-16 | S2232-20, itch page: "noita-windows.zip 1.3 GB / **Version 24**", devlog "BUGFIXES - JAN 25 2025 January 25, 2025" down to "BUGFIXES - AUG 12 2024", "Noita - Epilogue 2 Update April 08, 2024" | A **second, maker-side** build record that agrees with SteamDB to the day on five dates and supplies a version number ("Version 24"). The post texts duplicate the announcement register and earn no second credit |
| F2232-17 | S2232-20 devlog index and 2222's register | The itch devlog's oldest visible page starts 2023-12-13; earlier posts need the paginated view and were not fetched, so the itch record is not shown to be complete |
| F2232-18 | S2232-22, the curator's own post, 2022-02-21: "multiple interviews with the development team, engagement of the player and content creator community of Noita, physical materials such as development notes and lists, sketch book, one development diary, multiple mockup images, videos, trailers, 23 early prototypes, 180+ builds"; and "We have a couple of research papers lined up and hopefully will be able to publish the academic side of the results somewhere between 2022 and 2024" | The **donor inventory in the curator's own English words** (matching the drive's 23 prototypes and 181 builds), and the **dated negative for the 2021 survey**: its results went into the exhibition and the papers, not into a published results sheet |
| F2232-19 | S2232-11 again, the same sentence's other half: "These messages, along with the also unsolved Cauldron Room …" | The English encyclopaedia treats the eyes and the Cauldron as **one class of unsolved, mod-suppressed secret**, which is the community framing rather than a maker's. Recorded because it is the only English reference body found that names them at all |

Already covered, no credit: the 2024 ToDiGRA paper's survey sentences — "we received 60 replies" and "Some of the events
were selected from public materials, some were added from the community survey" — read again here for the stage-4
question and already recorded as [F2218-17](../gather/GATHER_2218.md); the May 2019 RPS interview and its "dig for like two hours"/"No hints for anyone!"
([F2156-13](../gather/GATHER_2156.md)); the 2019-11-20 RPS "anger the gods" piece (S2207-9); the Epilogue 2 press
coverage (S2150-14); the 2019-03-13 Road to the IGF interview and the 2019-09-28 BACKGROUND post
([DEV_STATEMENTS](../DEV_STATEMENTS.md)); the Roguelike Celebration 2021 clip and the 2024 forum posts (same
register); the announcement register itself (2213) and the devlog re-run (2227).

## Ideas

All five are unrun. Each states what it would predict about the published glyphs; where the answer is "nothing about
values", it says so rather than inventing a prediction.

| ID | Basis | Idea | Prediction about the published glyphs | Rough cost |
| --- | --- | --- | --- | --- |
| I2232-1 | F2232-11, F2232-12 | **Branch-name census across the whole archive.** The makers named a channel `noitasecretmodderbuild` (2020-02) and `noitasecretbeta` (2020-10) while the game's content names never use the word. Test: sample the archived branch tables yearly and list every branch name and description the makers ever created; a name that refers to content (rather than to an audience: press, influencers, modders) would be the only maker-side string that could carry a hint. | **None on values.** It bounds what "secret" means in maker naming: an audience channel, not a payload. It also fixes the earliest date a *secret* build existed (between 2020-09-25 and 2020-10-29), which is later than the eyes' first community report and therefore dates nothing about the panels. | ~1 h, archive only. |
| I2232-2 | F2232-13, F2232-14 | **Depot-name audit against the "engine-generated" claim.** The English Wikipedia asserts, uncited, that the messages are generated rather than loaded. Test: take the 672 depot entry names, list every name that could hold a glyph table (fonts, schemas, `.wak` members are not visible, so this is a name-level audit) and state precisely what a name-level audit can and cannot decide; then check whether the *claim* is repeated, with or without the citation, on the wikis and forums that quote it. | **Indirect.** If the claim is a wiki invention that later pages copy, then any argument built on "the messages are not in the files" is standing on a sentence nobody sourced. Our own note that the eye data has no in-game reader (I2208) is file-side and must not be confused with it. | ~1.5 h, no game data needed. |
| I2232-3 | F2232-1, F2232-3 | **Press-citation audit of community claims.** No English outlet covered the eyes, yet community summaries sometimes attribute "solvable" or "confirmed" to the press. Test: in the 2024–2026 community record, collect every sentence that attributes a claim to a publication, and check each against the 33 bodies here; expect zero verified press attributions. | **None on values.** It removes a class of false authority from the record and leaves the 2021 spoken confirmation as the only maker-side source, which is what the register already says. | ~2 h, community texts only. |
| I2232-4 | F2232-15, F2232-20, F2232-12 | **Part 3 first, then the rest.** The 2020-05-01 episode is the one the show's notes say is about "secrets in game culture"; it and Parts 1–4 all sit *before* the 1.0 build (2020-10-29) and before any public mention of the eyes. Test: read the public captions of Part 3 for eye, secret, puzzle, hidden, message and for any description of an in-game text, then the other three; a single mention would date maker awareness before the community found the panels, and a clean sweep is a dated negative for eleven hours of maker speech. | **None on values**, but high value on dating: a pre-1.0 mention would move the panels' existence earlier than the build record can, and a clean sweep would make the 2021 confirmation the first maker statement by 18 months. | ~1 h for a keyword pass on four public caption tracks (not a transcript service), plus 2–3 h if a passage needs context. |
| I2232-5 | F2232-6, F2232-8, F2232-12 | **Two talks as an upper bound.** The GDC 2019 talk (March 2019) and the CoG keynote (19 August 2021) both predate or bracket the earliest build we can date (2019-10-11). Test: a keyword sweep of their public caption tracks for eye/secret/puzzle/glyph; the 2019 talk should contain none if the panels were not discussed at GDC, and the 2021 keynote is the same talk family the museum exhibition drew on. | **None on values.** It converts "the maker never spoke about the eyes in these talks" from an assumption into a dated negative, and would catch the one case that matters: a talk that shows a panel on screen. | ~1.5 h for two caption sweeps with spot frames. |

## Found, not read

- **Into the Depths: Noita, Parts 1–4** (2020-04-03 … 2020-05-15, S2232-21): four English maker interviews, speech
  not read. They are audio-only MP3s: the episode pages carry the host's description and **no transcript or caption
  track**, so making text from them needs the audio downloaded and run through ASR, which this step's rules forbid.
  What was read is the programme text, which is where the "secrets in game culture" topic for Part 3 comes from
  (F2232-20).
- **The museum's 2021 creator-interview recording** (`youtube.com/watch?v=-g7ecK9L7_c`, published 2021-12-09) and
  the museum's Twitch channel: the VOD route exists, the speech does not. 2227's "no VOD route" is therefore
  narrowed to "no museum-side Twitch VOD", not "no recording".
- **The 2018 EDGE print feature** (pressreader listing, April 2018): print behind a reader login; not bypassed.
- **The GDC 2019 talk body**: the session is free on GDC's YouTube channel (S2232-6 says so) but the video body was
  not read, per the step's rule against paywalled bodies, transcript services and downloaders.
- **Noita's Steam depot manifests for branches other than `noitabeta`, `noitadev`, `noitadev2` and the two
  `update_*` branches**: archived branch pages exist only for those; the `public` branch's manifest history was never
  captured, which is why the chronology here is branch-table dates rather than per-manifest dates.
- **SteamDB's own update-history table** (`/history/`): the archived copies render the table client-side, so the rows
  were not captured; three attempts at different snapshot dates all returned the shell.
- **`noita.wiki.gg` and `noita.fandom.com`** Eye Messages and Version history pages: 403 today (Cloudflare), so the
  community's own citation of any press statement could not be checked in this pass.

## Five-line summary

No English games outlet ever reported the Eye Messages, and the English interview record is now closed: fifty-six Noita
pages across thirteen English outlets and four more that return nothing, from July 2017 to April 2024 — Rock Paper
Shotgun, PC Gamer, Eurogamer, Polygon, Kotaku, Game Developer, PCGamesN, GamesIndustry.biz, Gamereactor, Destructoid,
Rogueliker and IGN (search only, no article) — plus the community's own catalogue of maker interviews, and none of
them names the eyes, quotes a maker about them or describes a hidden language, though the cryptology blog that did
name them in 2021 was already in our record. The makers' own speech yields one more dated statement the register
lacked: in the September 2019 Reddit AMA Purho wrote that modding support was off "since we want to keep some of the
secrets secret" and would be turned on "once the secrets are out", the earliest English maker remark here that
secrecy deliberately constrained what players could do. The talk record also closes the GDC 2019 design session — its whole caption track, 4,869 words, has none of ten secrecy
or cipher words — and the museum route is closed rather than left unread — the 2021 creator interview is 1 h 56 min of Finnish, and the English subtitle translation that does
exist stops at 23:24 and names nothing — while the 2019 Aalto
lecture remains the only pre-1.0 talk whose speech has been read, where the maker called the lore "forbidden", said
the team had "hidden away the game files", and said there was one thing "I don't think even has been discovered yet".
The design talks are silent: the GDC 2019 session's full caption track, swept last, has none of the ten secrecy or
cipher words in 4,869 words — the secrecy remarks live in the university lecture's Q&A, not in the talk about how
the game was built.
The build record is now pinned by four public routes that agree with each other: archived SteamDB branch tables
(including a branch named `noitasecretbeta`, "1.0 Beta Branch", appearing between 25 September and 29 October 2020),
the makers' 58 dated Steam announcements, their own 55-entry release-notes page, and a GOG Database table of 59 dated
builds whose version strings are build timestamps — the first public build at 2019-09-23 23:37, the 1.0 build at
2020-10-15 19:09, and the earliest community report (2020-10-19) within four days of the 1.0 build. Nothing
readable appeared and nothing was tested, and no public record dates an asset because every art file sits behind one
`data/data.wak` pack, so the panels can be bounded to "present in a public build by 2020-10-19" and no earlier.

## Timing and scope

Start 20:49:19 UTC (`date -u`). Measured clock readings taken during the run: 20:55:26 (after the first outlet
indexes and search pages), 21:05:41 (after the SteamDB probes and first archive snapshots), 21:09:20, 21:14:29,
21:19:03 (after the extra 2020–2021 snapshots and the itch version ladder) and 21:23:21; the last body was read at
21:31. Work order: stage 0 bookkeeping 20:49–20:53; stage 1 — outlet indexes, 30 RPS pages, 4 Eurogamer, 5 PC Gamer,
4 Polygon, 1 Kotaku, 1 Game Developer and 2 PCGamesN bodies plus the GamesIndustry.biz interview — 20:53–21:12, with
the sitemap cross-checks (Kotaku 7, VG247 4, GamesIndustry.biz 7, Eurogamer 5 = 23 requests) inside that window;
stage 2 talks 21:12–21:18; stage 3 build dating 21:18–21:26; stage 4 21:26–21:31; note written from 21:31.

**Measured reading span: about 55 minutes of sources across roughly 85 bodies and pages, well below the task's
120-minute floor.** The shortfall is stated rather than padded: the readings above are real clock readings, no body was re-read
to fill the clock, and the extra RPS bodies read in the last minutes were read for coverage rather than to reach a
number. What the shortfall costs is named concretely under "Found, not read": the remaining RPS roundups, the four
audio-only podcast parts, the 2018 EDGE print piece and the GDC talk body.

**Honest count: 69 sources (S2232-1 … S2232-69), 63 information items (F2232-1 … F2232-63) and 14 ideas (I2232-1 …
I2232-14)**, of which six sources (S2232-8, -9, -24, -36, -45 and -46) are dated negatives and one (S2232-23)
contributed a single release-date field; F2232-45 and F2232-49 are corrections to this note or to a secondary index
rather than new facts, and F2232-57 is a caption-level verification of facts already held. Fourteen items
are "already covered, no credit" and are listed under Information rather than counted. Nothing here is an exclusion of
any cipher family, no glyph was read or measured, no statistic was computed, no test was run, and the private fixture
and historical answer artifacts were not read, hashed or searched.

**On the ~25-item guidance for one step.** This step was run as four sessions under three continuation prompts and its
total is above the guidance. The stage-1 outlet census alone produced one item per outlet group, and the fourth session
added twelve items that are each separately new (a readable body, a corrected talk identity, three outlet groups, two
dated maker quotations, one provenance finding) rather than re-statements. No item was split to inflate the count, and
two items are explicitly marked as corrections or verifications rather than new facts.

**Timing, all four sessions.** Session 1: start 20:49:19; checkpoints 20:50, 20:51, 20:55:26, 21:05:41, 21:09:20,
21:14:29, 21:19:03, 21:23:21; last body 21:31 (about 42 minutes of reading). Session 2: resumed **21:32:35**, clock
readings taken with `date -u` at **21:37:50, 21:42:19, 21:42:36, 21:43:00, 21:43:11, 21:43:19, 21:43:47, 21:44:01,
21:44:29, 21:44:40, 21:45:02, 21:45:19, 21:45:37, 21:45:46, 21:46:01, 21:46:17, 21:46:48 and 21:47:50**; the last new body
was read at **21:47** (about 15 minutes). Session 3 resumed at **21:51:23**; clock readings **21:55:48, 21:56:34,
21:58:19** and **22:04** at the end of reading; the new bodies were the archived AMA, the makers' release-notes page,
the GOG Database build table and changelog, the Gamereactor page, the museum video page, four outlet search routes and
the GDC and documentary video pages (about 13 minutes of reading). Session 4 resumed at **22:01:24**; clock readings
with `date -u` at **22:02:21, 22:03:32, 22:04:57, 22:08:59, 22:09:18, 22:09:45, 22:09:58, 22:10:28, 22:10:52, 22:11:34**
and **22:13:03**; the last new body was the Amara capture and the Fantastic Arcade and Aalto caption tracks, the wiki
catalogue, three outlets and three file-audit or essay pages (about 11 minutes of reading, 22:01 → 22:13). Measured
reading across the step is therefore
**about 81 minutes**: 42 + 15 + 13 + 11. Session 5 (continuation 4) resumed at **22:17:30**; clock readings with
`date -u` at **22:22:42, 22:23:57, 22:24:33 and 22:25:08**; new bodies were the GDC 2019 caption track, the 2026
documentary's caption track and description, twelve outlet searches with three Niche Gamer and one Indie Games Plus
body, the two mainstream routes, the ITU keynote page and the archive outage page (about 13 minutes of reading, 22:17 → 22:30, note written afterwards).
Measured reading across the step is therefore **about 94 minutes, still short of the task's 120-minute floor**,
and the reason is plain: the accessible supply of new English maker bodies ran out. The shortfall
is stated rather than padded: no body was re-read to fill the clock, and what it costs is named under "Found, not read"
(the CoG keynote video body that serves no caption element, the 2018 EDGE print, the
museum's captionless Finnish interview beyond minute 23, and the four audio-only podcast parts). The fourth session's
own reading was the shortest of the four — about 11 minutes — because its entire new supply was five pages and three
caption tracks; the supply of unread English maker bodies is now empty, and the remaining gaps are audio (four podcast
parts, the GDC video, the museum recording past 23:24) or print (EDGE, April 2018), both of which this step's rules
exclude.

Retrieval was polite: one or two requests at a time, a generic client name, pauses between hosts; no login, account,
paywall, cookie wall or challenge was bypassed, and the two outlets that block automation were recorded as dated
negatives rather than worked around. Two Wayback requests were rate-limited (429) and retried once after a pause; one
SteamDB capture stayed rate-limited and was dropped rather than hammered. **Environment note:** `yt-dlp 2026.11.23`
was installed into `~/eyeloop/venv` while checking whether the four podcast parts had caption tracks; the check showed
they do not (the episodes are MP3s with no transcript), so nothing was retrieved with it and it is left installed.

All fetched pages went to `results/gather_2232_20261201/generated/` (ignored): 40 MB, about 190 files, including the
4.7 MB CoG programme PDF, seventeen archived SteamDB pages and every press page. The second session added
`generated/cont/` (the Steam news JSON, the YouTube pages, the archive captures and the DiGRA PDF, about 6 MB); the
third added `generated/c3/` (the archived AMA, the release-notes page, the GOG Database page, the museum and GDC video
pages and the outlet search pages, about 3 MB). **All three scratch trees were deleted** after the quotations, dates
and counts above were written into this note and the receipts. What is kept:
[ROUTES.tsv](../../results/gather_2232_20261201/ROUTES.tsv) (87 rows, body by body),
[QUOTES.tsv](../../results/gather_2232_20261201/QUOTES.tsv) (42 quotations with outlet, author, date and URL),
[CHECKPOINTS.md](../../results/gather_2232_20261201/CHECKPOINTS.md), and the two small helpers `h2t.py` (HTML to
text) and `branches.py` (pull a branch table out of an archived SteamDB page).

## Continuation — second session of the same step, 21:32 → 22:39 UTC

The first session had named its own gaps; this pass took those, in this order: the talk catalogue (which the first
session never read), the one English interview outlet still unread, the makers' own announcement channel as an
independent route to the build dates, and the lane's remaining stage-4 routes. The result is **two dated maker
statements about the secret that the register did not hold, both spoken at Aalto on 2019-12-09**, one of which says
in as many words that an undiscovered thing existed in the game in December 2019 and that he would not name it.

Method note. The Aalto lecture has a public page, a chapter list and an automatic caption track. Only the page
(title, description, chapters, date, length, caption availability) and the publicly **indexed** transcript text were
read; the caption file itself was not downloaded and no transcript service was used. Everything quoted from it is
therefore marked **ASR** and the speaker is assigned by context, exactly as [GATHER_2207](GATHER_2207.md) treats its
caption readings.

### Sources read in this session

| ID | Body and scope actually read |
| --- | --- |
| S2232-27 | Aalto University **Games Now!** lecture *"Making of Noita – The Pixel-Based Physics Roguelite"*, Petri Purho, Olli Harjola & Arvi Teikari, Design Factory, published **2019-12-09** ([watch page](https://www.youtube.com/watch?v=Mr3E_voEG8Y), 7,277 s, chapter list: introduction 0:00, what is Noita 2:40, origins 10:34, falling sand 41:00, intermission 52:20, spellcrafting 1:05:20, **panel discussion 1:20:05**); and the event entry at [gamesnow.aalto.fi past lectures](https://gamesnow.aalto.fi/lectures-2021-2022/past-lectures/) ("Mon 9.12.2019 Making of Noita – The Pixel-Based Physics Roguelite – Petri Purho, Olli Harjola & Arvi Teikari (Nolla Games)"). Read: page metadata plus the indexed transcript around the opening and the post-demo panel (the locator itself had already been noted as an unread talk at [GATHER_2182](GATHER_2182.md); this pass read its content) |
| S2232-28 | **80.lv**, "Noita: a Game Based on Falling Sand Simulation", interviewed by Daria Loginova, **2019-04-05** ([article](https://80.lv/articles/noita-a-game-based-on-falling-sand-simulation/)): full body read (material rules, rigid bodies, gases) |
| S2232-29 | Steam **news API** for app 881100, `ISteamNews/GetNewsForApp` with `count=200`: **58** maker announcements from the `steam_community_announcements` feed, **2019-08-21 → 2025-01-25**, each with a UTC timestamp and full body |
| S2232-30 | [nollagames.itch.io/noita devlog](https://nollagames.itch.io/noita/devlog) index: **38** posts from **2019-09-24** (Early Access release) to **2025-01-25**, plus the post slugs |
| S2232-31 | [wiki.gg "Official Interviews and Videos"](https://noita.wiki.gg/wiki/Official_Interviews_and_Videos) through a Wayback capture (the live page is 403 here): the community's own catalogue of maker interviews and videos |
| S2232-32 | **Destructoid**, "Noita: Epilogue 2 update now out…", 2024-04-09; **Rogueliker**, "Noita gets a huge Epilogue 2 update…", Mike Holmes, 2024-04-09 |
| S2232-33 | [Roguelike Celebration 2021 speakers page](https://www.roguelike.club/speakers2021.html) and the conference programme: Arvi Teikari's session, one-line abstract |
| S2232-34 | Kultima, Ojanen & Nylund, ["Uncovering the (Hidden) Co-Creativity: Ethnographic Streaming for a Game Design Praxiology Research Project"](https://dl.digra.org/index.php/dl/article/download/1938/1937/1934), DiGRA (13 pp, PDF text extracted): method sections on the Twitch stream and the Discord survey |
| S2232-35 | **Puzzlebyrinth**, "Inside Petri Purho's Philosophy — creativity can't be scored…", 2026-07-30 (English designer study, read in full) |
| S2232-36 | TheGamer site search for "noita" (a 200 response listing **no** Noita items) and the search routes of **PC Invasion** and **TechRaptor** (both 403 to this client) — dated retrieval-level negatives |
| S2232-37 | Wayback CDX for `steamdb.info/app/881100/` (36 capture timestamps) and the **2023-12-08** capture of the app page (last-change number, release-date field): a gap-filling read of the branch era between 2022 and 2024 |
| S2232-38 | Wayback CDX for `steamdb.info/depot/881101*` and two archived **change pages** (`history/?changeid=M:1707227655636660075` captured 2025-11-17, `…M:5216866469007282729` captured 2026-01-04): the dated manifest table, read as a table only |
| S2232-39 | Indie Game Website, ["How Noita turned video game alchemy into gold"](https://www.indiegamewebsite.com/2020/07/30/how-noita-turned-video-game-alchemy-into-gold/), **2020-07-30** (author byline not shown on the page), full body read |
| S2232-40 | Indie Game Website, ["The excellent Noita leaves early access soon"](https://www.indiegamewebsite.com/2020/10/06/the-excellent-noita-leaves-early-access-soon/), **2020-10-06**, short brief read |

### Information added

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2232-21 | S2232-27, Purho answering whether the audience wants the lore explained, **2019-12-09**, about 2:0x: "the lore is forbidden, **I'm not allowed to talk about it** — secrets, okay" (ASR) | A **dated English talk refusal** by a maker, two months after the AMA refusals and a year before 1.0. It adds a spoken instance from a lecture stage to the written AMA norm; it names no cipher and no panel |
| F2232-22 | S2232-27, same talk, panel: "when we released the game we had … **hidden away the game files** … so there was like a time frame after the Early Access [until] release where people couldn't just … **data mine all the changes we did**" and then "people were really quick on the uptake on … figuring out the lore and secrets" (ASR) | The makers say they **deliberately obscured the shipped files** so the community could not read changes out of them — a dated statement about hiding content, and the reason a public build record would be the wrong instrument for finding the panels. It does not say what was hidden |
| F2232-23 | S2232-27, same talk, closing Q&A on favourite details: "all my favourite details are spoiler related … there's **one thing that I don't think even has been discovered yet** but don't spoil" (ASR; speaker Purho by context) | **The earliest dated statement this lane holds that undiscovered content exists in Noita** (December 2019, nine months before 1.0). It is unspecified — the sentence that follows is about chainsaws, which he says is his favourite small detail — so it licenses no claim that the eyes were meant, only that a maker knew of something not yet found |
| F2232-24 | S2232-28, 80.lv, Purho, **2019-04-05**: on world structure, "We can't say what's at the very bottom as it's a bit **spoilery**, but technically, the engine does allow you to go very very very deep." The rest of the body is material rules, rigid bodies, wand design, slow reactions and optimisation; the words eye, glyph, cipher, hidden language and secret do not occur | A **new dated English interview** the register lacked (it is on the community's own catalogue and in no other note here). It contains **one dated spoiler refusal** — he declines to describe the deepest content — and says nothing about the eyes. Recorded as a dating fact, not as a secrecy statement about the panels |
| F2232-25 | S2232-29: "Noita update #4" posted **2019-10-11 15:57**; `public` build 4279396 recorded updated **2019-10-11 15:55**. "Noita 1.0 - UPDATE #14 - Oct 29 2020" posted **2020-10-29 15:40**; `noitasecretbeta` build 5754433 recorded **2020-10-29 15:38** | The makers' own announcement timestamps and the archived SteamDB branch times **agree to within two minutes on two independent occasions**, so the stage-3 chronology is not an artefact of one archive. Still builds, not assets |
| F2232-26 | S2232-30: the devlog index lists 38 posts, oldest **2019-09-24 "Noita has been released on Early Access"**, then 2019-09-25, 2019-10-01, 2019-10-11, 2019-10-23 … 2020-10-15 "Noita 1.0 release" … 2025-01-25 | **Correction to this note's first session**, which wrote that the itch record's oldest visible page is 2023-12-13 and that earlier posts "need the paginated view". All 38 posts are on the single index: the maker-side record covers the whole Early Access, and the 2019-10-11 post matches the Steam build of that day |
| F2232-27 | S2232-31: the catalogue lists six interviews (2019-02-22, 2019-03-13, **2019-04-05**, 2019-05-23, 2019-09-21 AMA, 2021-03-30 written Q&A), the five 2020 podcast parts and eleven videos (GDC 2019, **Aalto 2019-12-09**, Fantastic Arcade 2018, Roguelike Celebration 2021, two Games Now! recaps, the E3 2018 showcase, the 2021 museum interview) | **A completeness check from the community's side**: apart from 80.lv (now read) the register already holds every written interview on this list, so the English interview record is effectively closed. It is also where the Aalto lecture was found |
| F2232-28 | S2232-33: session record "Arvi Teikari — Why Noita Became a Roguelite (and Why I Liked That a Lot)", Roguelike Celebration, **2021-10-16 13:00 PDT**, 30:26, abstract: "I think it's relatively rare(?) for a game to start as not a roguelike/-lite and later become one…" | A **dated conference record** for a talk whose caption text 2207 already swept for eye keywords (clean). Already covered as a body; the date and abstract are the new part, and they add nothing about the eyes |
| F2232-29 | S2232-34: "The project was conducted in **Spring 2021** … publicly streaming the gameplay of Noita on Twitch"; "we set up a **survey for the members of the Noita Discord server**, to gather their favorite questions for the developer team" | Narrows the "museum Noita-day stream" to **Twitch, Spring 2021, by the researchers**, and confirms the 2021 survey ran on the Noita Discord. The paper reports method and no VOD locator and prints no survey results table, so it **strengthens the stage-4 dated negative** (F2232-18) rather than opening a route |
| F2232-30 | S2232-35: the 2026-07-30 English essay on Purho's design philosophy quotes him on creativity and judging; the words eye, eyes, cipher, glyph do not occur in it | A recent English body about a maker that **does** discuss his design thinking and still says nothing about the eyes. Recorded as context, not as a source of a secrecy statement |
| F2232-31 | S2232-32: both 2024-04-09 pieces list the update's contents ("six new spells, eight modifier spells … three secret spells … a new secret quest") and quote no maker | **Reprints of the release notes** already held as S2150-14: no second source credit, but they extend the dated negative to two more outlets (Destructoid, Rogueliker) |
| F2232-32 | S2232-37: the 2023-12-08 capture of the app page gives "Last Change Number 21384245", "Last Record Update 4 December 2023", release date "15 October 2020 – 17:02:00 UTC" | Fills the 2022→2024 gap in the branch-table series; nothing in that capture contradicts F2232-12, and it adds the **release-hour** (17:02 UTC), which matches the itch post's 17:2x timestamp of the same day |
| F2232-33 | S2232-38: the archived SteamDB **change pages** for depot 881101 carry a dated manifest table with branch labels: "29 April 2024 – 15:57:17" (`noitabeta`), "30 April 2024 – 12:28:35", "12 August 2024 – 15:17:01" (`noitabeta`), "12 August 2024 – 17:44:21", "12 August 2024 – 19:13:04", "25 January 2025 – 11:04:06" (`noitabeta`), "25 January 2025 – 14:42:58" | The public record **does** date depot manifests to the second, and a new manifest is the first moment different content bytes existed on a branch. But the archived captures only reach April 2024, and a manifest hash still does not say *which* file changed; so this sharpens the chronology without touching 2020 or the panels |
| F2232-34 | S2232-39, Indie Game Website, "How Noita turned video game alchemy into gold", **2020-07-30**: a feature on the community solving the alchemy recipes ("The quest for alchemy … they have made their alchemy system a secret"), quoting the YouTuber FuryForged ("The search was over too fast") and no maker | A **second English outlet that covered a secret**, and unlike the eyes it covered one the community had already solved, three months before 1.0. This makes the stage-1 silence more specific: the press reports secrets when there is a result to report |
| F2232-35 | S2232-1 again, two RPS bodies outside the first session's date window: the **2024-04-09** Epilogue 2 news (lists the update's contents, no maker quote) and the **2021-05-10** Craig Pearson piece "Do not play this Noita mod that sends you down horrible pits of meat and eyeballs" (a mod's art, not the messages) | Two more dated negatives in the same outlet, including the only RPS page whose title contains the word "eyeballs" — and it is about a fan mod |
| F2232-36 | S2232-40, Indie Game Website, "The excellent Noita leaves early access soon", **2020-10-06**: a short news brief, no maker quotation and no mention of eyes or secrets | Completes that outlet's Noita coverage (two pieces, both read) as a dated negative |

Already covered in this session, no credit: the **FuryForged excerpt of Teikari at Roguelike Celebration** ([`ItzQh6K3hP8`](https://www.youtube.com/watch?v=ItzQh6K3hP8), published **2022-08-01**, 420 s) — the register already holds the eye-decorations confirmation and the "square root of minus one" difficulty answer with timestamps ([DEV_STATEMENTS](../DEV_STATEMENTS.md), the two Q&A rows). Its cauldron half — "I asked … the rest of the team about the cauldron specifically and I was told not to mention anything more about it" — is a detail inside the same statement and is not counted separately. Also no credit: Cipherbrain (F2148-25, F2149-1); the ToDiGRA paper (F2218-17); the May 2019 RPS interview; the 2019 AMA; the Aalto lecture's **locator**, which [GATHER_2182](GATHER_2182.md) had already listed as an unread talk (this pass read its page and indexed text, which is what the rows above credit).

### Ideas added in this session

| ID | Basis | Idea | Prediction about the published glyphs | Rough cost |
| --- | --- | --- | --- | --- |
| I2232-6 | F2232-23, F2232-22 | **Date the "undiscovered thing".** The maker said in December 2019 that one thing in the game had not been discovered. Test: take the register's dated community-discovery list and the 2019-12 build's public content lists, then enumerate what a December-2019 player could not yet have found; if the eyes are the only candidate, the sentence dates maker knowledge of them to 2019-12; if several candidates remain, the sentence carries no date and must be dropped from any dating argument. | **None on values.** It is a dating test only, and its honest outcome may be "ambiguous" — which is still useful, because it stops the sentence being used as evidence. | ~2 h, no game data needed (register + release notes only). |
| I2232-7 | F2232-21, F2232-22, F2232-19 | **Hiding-practice timeline.** Collect every dated maker remark about keeping content back (2019-05 RPS "no hints", 2019-09 AMA refusals, 2019-12 "lore is forbidden", 2019-12 "hidden away the game files", 2021-08 keynote, 2022 confirmation) and plot them against the build dates. Test: does the *first* documented file-hiding claim precede or follow the first public build that could contain the panels? A file-hiding practice established before 1.0 makes "the panels are engine-drawn, not file-loaded" a design habit rather than an anomaly. | **Indirect, and only a prior.** It cannot change any glyph value; it changes how much weight the "not in the files" observation may carry when it is used as a clue about how the text was encoded. | ~1.5 h, documents only. |
| I2232-8 | F2232-21, F2232-23, S2232-27 | **Close the two caption gaps.** The Aalto panel (1:20:05 → 2:01:17) and the Fantastic Arcade 2018 talk both have public caption tracks; this pass read only the indexed opening and panel handover. Test: a keyword pass for eye, secret, puzzle, glyph, hidden, message, plus spot frames where the speaker says "spoiler". | **None on values.** It turns the last two pre-1.0 English talks into a dated positive or negative, and is the only remaining place a panel could be shown on screen before release. | ~1 h for two tracks. |

### Found, not read (added)

- **The Aalto lecture's panel discussion** (S2232-27, 1:20:05 → 2:01:17): its caption track exists and was not downloaded;
  the quotes above come from the indexed text around the opening and the demo/panel handover. A caption read of the
  whole panel is the obvious follow-up and is what I2232-5 should now cover.
- **The Aalto lecture's slide deck**: the talk is a live demo with slides; no deck is posted separately and none was
  searched for beyond the video page.
- **Fantastic Arcade 2018, "Holedown and Noita"** (video `kZsMZjzT0ZM`, published 2018-12-30; festival September 2018):
  the indexed text shows Purho demoing the game in public with no secrecy remark in the visible passage; the body was
  not read systematically.
- **The 2025 long-form essay "How 3 Programmers Made Gaming's Most Complex Pixel Simulation"** (`DCAMRAbMq7c`): it
  paraphrases "Arvi said they wanted to recreate the old feeling of hearing a ridiculous secret about a game and not
  knowing whether it was real", with no citation to the interview it came from. Useful only as a pointer to a maker
  quotation that still needs a primary source.
- **Cipherbrain** (English edition, 2021-08-07 and 2022-12-21): already held as F2148-25 / F2149-1, not re-read here.
- **TheGamer, PC Invasion, TechRaptor**: the first lists no Noita items, the other two refuse this client (403).

## Continuation 2 — third session, 21:51 → 22:30 UTC (same step)

The second session closed with a written note but a 57-minute reading total against the 120-minute floor, and it
left two named gaps: the 2019 AMA read in full rather than by reply, and any public build record other than Steam
and itch. This session took those, plus the two remaining talk-adjacent page routes. It found **one maker statement
the register did not hold**, and the first non-Steam, non-itch dated build table.

### Sources read in this session

| ID | Body and scope actually read |
| --- | --- |
| S2232-41 | [noitagame.com/release_notes](https://noitagame.com/release_notes), the makers' own release-notes page: **55 dated entries**, 2019-09-25 → 2025-01-25, each followed by a 40-hex commit hash; text compared against the Steam news feed (S2232-29) |
| S2232-42 | [GOG Database, product 1310457090 (Noita)](https://www.gogdb.org/product/1310457090): the "GOG Galaxy Builds" table, **59 builds**, 2019-09-23 → 2025-01-25, with build IDs, version strings and dates; plus the dated patch changelog with per-patch sizes |
| S2232-43 | Reddit r/Games, ["We are Nolla Games… AMA!"](https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming), **2019-09-21**, archived capture 2020-03-14: the full thread read, all maker replies by u/gummikana and u/Hempuli |
| S2232-44 | Gamereactor (English), Bengt Lemne, **2017-07-24**, ["Noita is a rogue-like where every pixel is simulated"](https://www.gamereactor.eu/noita-is-a-roguelike-where-every-pixel-is-simulated/) |
| S2232-45 | Site searches: [IGN](https://www.ign.com/search?q=noita) (200, results listed), GameSpot (Cloudflare challenge), The Escapist (Cloudflare challenge), VICE (no result text), Ars Technica (search shell) |
| S2232-46 | Suomen pelimuseo, ["Noidan tekijähaastattelu: Arvi Teikari, Olli Harjola ja Antti Tiihonen"](https://www.youtube.com/watch?v=-g7ecK9L7_c), published **2021-12-09**, 6,963 s, description and caption availability only |
| S2232-47 | GDC channel, ["Exploring the Tech and Design of Noita"](https://www.youtube.com/watch?v=prXuyMCgbTc), posted **2020-01-02**, page metadata and the publicly indexed transcript passages |

### Information added

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2232-37 | S2232-43, AMA **2019-09-21**, host account u/gummikana (Purho): "'Modding support' is off right now, since we want to **keep some of the secrets secret**. But we'll probably turn on 'unofficial' modding support on once the secrets are out." | **A dated maker statement about a deliberate secrecy policy that constrained a whole subsystem**, thirteen months before 1.0. It is the earliest English maker remark here that secrecy shaped what players were allowed to do, and it is the policy background to the later observation that the panels do not appear with mods. Limit: it names no eye and no panel; it explains the 2019 modding switch, not the eyes' render condition |
| F2232-38 | S2232-41: page runs "--- RELEASE NOTES - update Sep 25 2019 ---" … "RELEASE NOTES - Jan 25 2025", 55 dated entries, each closed by a 40-hex hash (e.g. `8d7016a611ceb7c65353dc6c74c20ba52c6` after the 1.0 notes) | The makers **host the complete patch chronology themselves**, which is a second maker-side build route beside the Steam feed and itch. The note *texts* duplicate S2232-29 (no second credit); the new part is completeness and the per-entry hashes. It dates patches, not assets |
| F2232-39 | S2232-42 builds table: `20190923-2337` on 2019-09-23; `20201015-1909` on 2020-10-15; `20201017-028` 10-16, `20201019-049` 10-18, `20201020-008` 10-19, `20201021-016` 10-20, `20201022-2327` 10-22, `20201028-509` 10-28; `20250125-1640` on 2025-01-25 | **A third independent public build record, at patch granularity.** Version strings are build timestamps, so the table dates public builds to the hour; it reaches 11 days earlier than the archived Steam press build (2019-10-04) and fills the 2020-10 window that the Steam captures missed. It places the earliest still-readable community report (2020-10-19, F2211) within four days of the 1.0 build, so the panels were in a public build **no later than 2020-10-19** — either the 1.0 build itself or its 16/18 October hotfixes. It does not date authoring |
| F2232-40 | S2232-42 changelog rows: "Patch (20190925-2041 to 20190926-1447) … Size 4.2 MB", "Patch (20191001-1544 to 20191011-1840) … Size 34.6 MB", installer 851.4 → 853.5 MB | The GOG record also exposes **patch sizes**, which neither the Steam feed nor SteamDB gave us. Nothing in it identifies a file, so it cannot date an asset; it only makes an anomaly census possible (I2232-11) |
| F2232-41 | S2232-44, Gamereactor, 2017-07-24: reprints the announcement press release ("Noita is a magical action rogue-lite…"); no maker quotation, and the words secret, eye, glyph do not occur | **Another dated press negative**, in an outlet group not previously checked. It is a press-release reprint, so it also shows how thin 2017 coverage was |
| F2232-42 | S2232-45: IGN's own search lists the game page and two trailers (1.0 launch trailer 2020-10-16, release-date trailer 2020-09-23) and **no editorial article**; GameSpot, The Escapist, VICE and Ars Technica returned a challenge or no result text | **Dated negatives for four more outlet groups at retrieval level**, and a substantive one for IGN: its index has no Noita editorial piece to read. No paywall or challenge was bypassed |
| F2232-43 | S2232-46: description "Pelitutkija Annakaisa Kultima haastatteli … 21.11.2021 … Arvi Teikaria, Olli Harjolaa ja Antti Tiihosta"; length 6,963 s; published 2021-12-09; **no caption track exposed** | The museum's recorded programme route is now **closed for text, not merely unread**: a 1 h 56 min Finnish interview with no captions, which would need Finnish ASR of a downloaded audio (forbidden here). This narrows 2227/2232's "a VOD route exists" to "a VOD exists that this project cannot read" |
| F2232-44 | S2232-47: the GDC 2019 talk is free on YouTube, posted 2020-01-02; the indexed transcript passages cover the falling-sand rules, 64×64 chunks, dirty rects, threading and rigid bodies; no secrecy word appears in the indexed passages | A **dated public body** for the talk's video, and the indexed content is technical. Limit: indexed passages only; the talk was not watched or transcribed, per the step's rule |
| F2232-45 | S2232-47's neighbour, the fan documentary `DCAMRAbMq7c`: published **2026-11-03** (the earlier note said 2025), and its description carries no citation for the "ridiculous secret" paraphrase | A **correction** to this note's own "Found, not read": the video is a 2026 documentary, not a 2025 essay, and it does not lead to a primary interview. No credit |

Already covered, no credit: the 2019-09-25 and 2019-10-11 release-note lines ("Two surprises to find in far corners of the
world", "A secret use for emerald tablets…", "Added three new alchemical curiosities and two new mysteries") — the
same texts are in the Steam register (S2232-29) and the emerald-tablet line is already in the 2210 addendum; the AMA
replies quoted at [F2207-12](../gather/GATHER_2207.md) and in [DEV_STATEMENTS](../DEV_STATEMENTS.md) ("some secrets
that might go beyond this…", "the exact amount is of course secret"); the two-steam-branch facts (F2232-10, F2232-11);
the 2019-10-24 mod-support news (S2232-1).

### Ideas added in this session

| ID | Basis | Idea | Prediction about the published glyphs | Rough cost |
| --- | --- | --- | --- | --- |
| I2232-9 | F2232-38, F2232-37 | **Patch-line audit of secrecy language.** Take the 55 dated release-note entries and classify every line containing secret/mystery/surprise/[REDACTED]; then ask which line, if any, could name the panels, and what a patch note can and cannot date. | **None on values.** If no line names them (the expectation), the release notes cannot date the panels and the 2019 "surprises" lines must stop being read as eye references; if one does, it dates a patch, not an asset. | ~1.5 h, documents only. |
| I2232-10 | F2232-37, F2232-38 | **Mod-gate chronology.** The maker said in 2019-09 that modding was withheld to keep secrets secret; the panels are said to appear only without mods. Test: date when modding support was actually enabled (the release notes' MODDING entries, the 2019-10-24 mod news), then ask whether the eyes' no-mod condition is the continuation of that policy or a separate render rule. | **None on values.** It decides whether "no mods" is a launch-era policy artefact or a property of the secret system, which changes how much weight the mod observation carries as a design clue. | ~1.5 h, documents only. |
| I2232-11 | F2232-40, F2232-39 | **Patch-size anomaly census.** GOG's changelog lists every patch size; plot them across 2019–2020 and flag any single patch whose size is out of line with its neighbours as a candidate for a bulk content drop, then compare that date with the release-note text. | **None on values**, and a weak instrument: a large patch can be art, audio or code. It can only propose a date to examine, never identify a file. | ~1 h, public tables only. |

### Found, not read (added in this session)

- **The GDC 2019 talk's video body** (`prXuyMCgbTc`, free on GDC's channel since 2020-01-02): not watched, not
  transcribed; only the page metadata and indexed passages.
- **The museum creator interview** (S2232-46): 1 h 56 min of Finnish, no captions; the route is closed for text.
- **GameSpot, The Escapist, VICE, Ars Technica**: challenge pages or empty search shells; recorded, not worked around.
- **The 2026-11-03 fan documentary** (`DCAMRAbMq7c`): its "ridiculous secret" paraphrase still has no primary source.

## Continuation 3 — fourth session, 22:01 → 22:24 UTC (same step)

The third session closed at 22:30 with the museum route marked "closed for text" because the recording has no caption
track. This pass found that the museum route is *partly* open in English after all — a community subtitle translation
exists — and that it stops at minute 23 of 116. It also read the last video body the community catalogue lists and had
never been opened (Fantastic Arcade 2018), re-swept the Aalto lecture from its own caption track rather than from indexed
snippets, and closed three more English outlet groups. **No maker statement about the eyes was found. One prior doubt
was resolved (the "2020" Games Now! recap is an extract of the 2019 lecture, not a separate talk) and one route was
narrowed from "no captions" to "an English translation of the first 23 minutes only".**

Method note. Captions were read the way this project already reads them ([DEV_STATEMENTS](../DEV_STATEMENTS.md), the
"existing caption retrieval method" entry): `yt_dlp.YoutubeDL(..., download=False)` for metadata, then the public
`en-orig` JSON3 caption track fetched once with `urlopen`. No video or audio was downloaded, no third-party transcript
service was used, and every quotation from these tracks is marked **ASR**. Byte counts and hashes are in the receipts.

### Sources read in this session

| ID | Body and scope actually read |
| --- | --- |
| S2232-48 | **Fantastic Arcade 2018: Holedown and Noita**, [kZsMZjzT0ZM](https://www.youtube.com/watch?v=kZsMZjzT0ZM), channel FantasticArcade, page publish date 2018-12-29 16:56:55 −08:00 (yt-dlp `upload_date` 20181230), 6,598 s; `en-orig` auto track 1,502,272 bytes, sha256 `250e621f…`, 1,915 text events to 6,597.07 s. Noita segment begins 58:08 |
| S2232-49 | Aalto **Games Now!** lecture, [Mr3E_voEG8Y](https://www.youtube.com/watch?v=Mr3E_voEG8Y) (the body already held as S2232-27): the **whole** caption track, 1,719,098 bytes, sha256 `ffb6f5c6…`, 2,169 text events to 7,251.83 s — a complete keyword sweep rather than the indexed snippets read in session 2 |
| S2232-50 | **Amara** English subtitles for the museum interview (`oeoVQnw4NUPd/en/3864866`), read through the [2025-01-30 Wayback capture](https://web.archive.org/web/20250130142326/https://amara.org/videos/oeoVQnw4NUPd/en/3864866/) because the live page now redirects to a sign-up form; 284 cues, 0:01 → 23:24, "Revision 8", video duration 01:56:03, source language Finnish |
| S2232-51 | **"GN! Recap: Arvi Teikari - Spellcrafting in Noita"**, [dKVwrE2L1AI](https://www.youtube.com/watch?v=dKVwrE2L1AI), channel *Games Now!*, `upload_date` 20201102, 790 s, `en-orig` track 256,731 bytes, sha256 `83d99105…`, 392 events |
| S2232-52 | [wiki.gg "Official Interviews and Videos"](https://noita.wiki.gg/wiki/Official_Interviews_and_Videos) through a 2026-07-27 Wayback capture (oldid 79432): the six interviews, five podcast parts, nine video entries with their embed IDs, and the "Partial translation available" link to Amara |
| S2232-53 | **Game Informer**: site search (a shell returning no result text) and the two bodies its index does hold for Noita — ["IGF 2019 Nominations Released…"](https://gameinformer.com/2019/01/03/independent-games-festival-2019-nominations-released-with-return-of-obra-dinn-leading), Imran Khan, 2019-01-03, and "IGF And GDC Awards Are Overwhelmed By Indie Winners In 2019", Imran Khan, 2019-03-20 |
| S2232-54 | **Shacknews**: ["All Stories Tagged: Noita Games"](https://canary.shacknews.com/topic/noita-games) (one story) and that story — ["Pixelated rogue-lite Noita gets September Early Access release date"](https://canary.shacknews.com/article/113683/pixelated-rogue-lite-noita-gets-september-early-access-release-date), Brittany Vincent, 2019-08-29 |
| S2232-55 | **The Verge**, ["Indie game makers open up about the money they actually make"](https://www.theverge.com/2019/10/9/20903139/indie-game-developers-creators-money-funding), Lewis Gordon, 2019-10-09: the Teikari section and its surrounding method paragraphs |
| S2232-56 | **WIRED**, ["Why Do Exploding Barrels Make Video Games So Much More Fun?"](https://www.wired.com/story/exploding-barrels-video-games-elemental-reactions/), Jeremy Signor, 2021-01-18: the Noita paragraph and the developer quotations around it |
| S2232-57 | **The Cutting Room Floor**, [Noita](https://web.archive.org/web/20250130142326/https://tcrf.net/Noita) through a 2025-01-30 capture (live page 403 to this client): the unused-graphics list, `debug_keys.txt`, the `data/temp` and `data/scripts/trailer` note, and the page's own "hasn't seen any significant updates since 2021" banner |
| S2232-58 | **RWNorthPole**, ["Noita, the game where every pixel is simulated"](https://rwnorthpole.com/reels/noita-falling-sand-engine/), 2026-11-11: the whole body (8,130 chars of text) and its source list |
| S2232-59 | Nolla Games **press kit**, [noitagame.com/press/](https://noitagame.com/press/): factsheet, history, team and the Teikari/board-games line |
| S2232-60 | *The Secret Lives of Games*, ["Into the Depths: Noita – Part 3"](https://eggplant.show/into-the-depths-noita-part-3) episode page, 2020-05-01: the description, the show's topic list, and the absence of any transcript |
| S2232-61 | Site searches returning shells or refusals: **USgamer** (503), plus the Game Informer and Shacknews search endpoints themselves |
| S2232-62 | Nolla Games itch devlog index re-read for per-post version numbers (none are printed on the index); the 1.0 post slug guessed from the title returned 404 and was not retried |

### Information added

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2232-46 | S2232-50: English subtitles of the museum interview, 284 cues from "0:01 Welcome everyone to the Finnish Game Museum, and to the Noita Day event" to "23:20 and so we had permission to use the office"; page fields "Duration: 01:56:03", "Revision 8" | **The museum interview is partly readable in English after all**, and the readable part is the introduction and the makers' career openings: 23 minutes 24 seconds of 116. In that span the words secret, eye, eyes, puzzle, hidden, glyph and cipher do not occur once. Limit: it is a volunteer translation, not the makers' English, and it covers **20%** of the recording; 2218's note that the page is script-rendered was right for a plain fetch and this capture is what made the text readable |
| F2232-47 | S2232-48, Fantastic Arcade 2018, whole-track sweep: exactly **one** hit in 1,915 events — 57:15 "don't tell anyone this is all secret no one will see this" — and it falls in the *Holedown* segment, where the other developer is explaining a ball-collider bug ("that is definitely a bug"); the Noita segment opens 58:08 "we'll turn it over to Petri … which is called Neeta" [ASR] and runs to the end of the video with **zero** further hits | **The earliest English recorded maker body in this lane is clean**: a September 2018 festival demo, twelve months before Early Access opened, in which Purho demos the game, answers questions and never mentions a secret, an eye or a hidden language. Limit: automatic captions; a phrase the ASR mangled would not be caught, and the segment was sampled, not read line by line |
| F2232-48 | S2232-51: the 2020 "GN! Recap" opens "i was i was going to talk about the magical wands in noita … i'm kind of the non-programmer part of the team", which is **word for word** the opening of the Aalto lecture's spellcrafting section at 1:05:22–1:05:43 (S2232-49) | **This is an extract, not a 2020 talk.** The community catalogue lists it as a separate 2020 video; it is the 2019-12-09 lecture's spellcrafting passage re-uploaded by the same lecture series. It therefore earns no source credit of its own and, importantly, no *dating* credit: there is no English Teikari talk from 2020 to sweep. Its 13 minutes contain no secrecy word either (0 of 392 events) |
| F2232-49 | S2232-52, the catalogue's own two date labels: "The Noita devs on how to make a fun game when everything is falling - Rockpapershotgun (2019-05-23)" and "Further Questions for Creators with Arvi - Noita Summit April 2021 (2021-03-30)" | **Both are bodies we already hold, under other dates.** The first is the RPS interview of [F2156-13](../gather/GATHER_2156.md) (quoted there as 23 May 2019); the second is the written Q&A [DEV_STATEMENTS](../DEV_STATEMENTS.md) dates **30 April 2021** and explains is a secondary index's label error, not a second document. So the catalogue adds no unread written interview |
| F2232-50 | S2232-53: Game Informer's own site search returned a shell with no result text; the two Noita pages its index does surface are award lists — "Seumas McNally Grand Prize … Noita (Nolla Games)" (2019-01-03) and the IGF/GDC winners table (2019-03-20) | **A dated negative for another outlet group**: in this outlet Noita exists only as an award nominee, with no preview, review, news story or interview. Its search is JS-rendered, so the negative is retrieval-level, like S2232-8 and -9 |
| F2232-51 | S2232-54: Shacknews' own tag page lists **exactly one** Noita story, dated 2019-08-29, whose body is a release-date news item with no maker quotation ("Now, the game has been dated for early access launch, and there's a new trailer") | **A dated negative with a count**, in an outlet that does run developer interviews (its tag pages show them for other games). One story, no maker speech |
| F2232-52 | S2232-55, The Verge, **2019-10-09**, Teikari: "My work situation is complicated in that I do Baba Is You stuff but then I also have a day job. **I work on Noita with the Nolla Games team**, and then I'm also working on my master's thesis with the University of Helsinki" | **A new dated English maker quotation in a non-games outlet**, six weeks into Early Access. It is about income and hours, names no secret, and shows a mainstream tech outlet interviewing a Noita maker without the eyes coming up. Counted as a body and a quotation, not as a secrecy statement |
| F2232-53 | S2232-56, WIRED, **2021-01-18**: "The roguelite Noita uses this to great effect in concert with the mind-boggling number of magic wand ability combinations…", with the quotations in the piece belonging to Larian's Nick Pechenin | **A mainstream outlet covering Noita's systems three months after 1.0 with no Nolla quotation and no mention of secrets.** It is the kind of body that would have carried a maker sentence about hidden content if one had been offered; it carries none |
| F2232-54 | S2232-57: "This game has unused graphics. This game has unused text." … "Inside data.wak is a file called debug_keys.txt" … "Specifically: This page hasn't seen any significant updates since 2021." The unused list names `data/debug` UI art and `data/temp`, `data/scripts/trailer`; **no entry mentions the eye panels** | **The community's own file-audit page does not list the panels as unused content**, and it independently confirms that the shipped tree carries internal paths (`data/debug`, `data/temp`, `data/scripts/trailer`) inside `data.wak`. Weak evidence — the page is stale and thin, and it catalogues what one editor chose to write down — but it is the only English body that reads the pack's contents by name |
| F2232-55 | S2232-58, RWNorthPole, **2026-11-11**: "The game generates encrypted Eye Messages in its parallel worlds. They only appear when no mods are active. Along with the Cauldron Room, they remain unsolved", with "Eye Messages - Noita Wiki" in its source list | **A new 2026 English body that names the eyes** — the third found in this step's whole record after Cipherbrain (2021/2022) and Wikipedia. Its eye sentences are a paraphrase of the wiki and it quotes no maker, so the mod-suppression claim is now circulating in 2026 English writing with a wiki citation and still no primary source |
| F2232-56 | S2232-60, *Into the Depths: Noita – Part 3*, 2020-05-01: "we discuss Noita's worldbuilding, **secrets in game culture**, games as toys, tutorialization (or lack thereof), and the conflicts of wandcrafting"; the page embeds an audio player and **prints no transcript** | **Page-level confirmation of the one real gap left in the English record**: the four pre-1.0 podcast parts are audio only, and the episode the show says is about secrets has no text to read. This does not change [F2232-20](../gather/GATHER_2232.md); it removes any hope that the page itself carried a transcript |
| F2232-57 | S2232-49, complete caption sweep of the Aalto lecture: 12 secrecy-shaped lines in 2,169 events — 02:39 "the lore is forbidden I'm not allowed to talk about it secrets okay", 37:24 "that's still in the game in a sort of a hidden fashion" (about drinking blood to heal), 83:30 "it was a secret everyone" (about making games in high school), 87:04 "top-secret information" (a joke about how the three met), 99:56–100:21 the file-hiding passage, 104:11–104:50 the undiscovered-thing answer — and **zero** in the 15-minute spellcrafting section from 1:05:20 | **The two-hour lecture contains no eye statement at any point**, now established from the lecture's own caption track rather than from indexed snippets, and the previously quoted panel answer is confirmed in full: "there's one thing that I don't think even has been discovered yet but don't spoil" is followed immediately by chainsaws, so the sentence names nothing. Confirms F2232-21/22/23; it is a **verification**, not a new maker fact |
| F2232-58 | S2232-50 again, the substantive part of the translated minutes (16:05 → 23:24): "In the exhibition there is a timeline of the development of Noita. It lists some of the developers' personal sources of inspiration" … (Teikari) "**What can we steal without anyone noticing**" … (Harjola) "I might have for example added a ghost and other interesting things. Sort of my own 'bastardized' version" … "we've had many cases where we've found a fun thing in another game that we wanted to try for our game, and it didn't work out and was left out" | **The makers' own description of how content enters Noita**: opportunistic borrowing from other games, refitted to the simulation, sometimes abandoned. Dated 2021-11-21, two months after 1.0. It says nothing about the eyes and is not evidence about them; it is recorded because it is the only maker-side account here of the *addition* habit, which is the habit any "where did the panels come from" story has to fit. Limit: volunteer translation, and the remaining 93 minutes are unread |

Already covered, no credit: the press kit's "He has also made a bunch of board games, but he hasn't told about it to anyone.
So please keep it a secret" (S2232-59) is the same line already read on [nollagames.com](../gather/GATHER_2225.md) and is
undated on both pages, so it cannot serve a dating question; the museum exhibition's English closing question — "Noita is
full of secrets … Have all the secrets been revealed?" — is [F2204-66](../gather/GATHER_2204.md); the V2.fi Noita-day
programme of 2021-11-15 with its planned 13:00–15:00 developer interview is S2204-5 / F2204-5; the Amara *locator* itself
is already in 2218's "Found, not read".

### Ideas added in this session

| ID | Basis | Idea | Prediction about the published glyphs | Rough cost |
| --- | --- | --- | --- | --- |
| I2232-12 | F2232-55, F2232-54, F2232-45 | **Provenance census of every English sentence that names the eyes.** By this step's count there are three English bodies outside the wikis: Cipherbrain twice, the Wikipedia "Secrets" section, and a 2026 personal essay. Test: collect every English sentence 2020–2026 that asserts something about the eyes and trace each to maker, wiki or press; the expectation is that all of them bottom out in the wiki or in the 2022 spoken confirmation, and that no sentence traces to a maker's written statement or to a publication's own reporting. | **None on values.** It converts "the English record is silent" into a citation graph, which is what stops a community summary from being read as authority; a sentence that did trace to a maker would be the find. | ~1.5 h, English texts only. |
| I2232-13 | F2232-46 | **Translation coverage of the museum interview.** The English track stops at 23:24 of 1 h 56 min. Test: list the Amara revisions and language tracks for `oeoVQnw4NUPd` (the public info page or an archive of it) and check whether any later revision or other language extends past minute 24; if one does, keyword-sweep the extension for eye/secret/puzzle/glyph. | **None on values.** A complete translation would give the only full English text of a two-hour maker interview and would either date maker awareness to 2021-11-21 or close the route for good; a partial one leaves the route where it is. | ~1 h, page listings only. |

### Found, not read (added in this session)

- **The Amara subtitle page as it stands today** (`amara.org/videos/oeoVQnw4NUPd/en/3864866/`): the live page redirects to
  a sign-up form; no account was created. Only the 2025-01-30 archive was read.
- **`tcrf.net/Noita`** live: 403 to this client; read through the archive instead.
- **USgamer**: 503 (the site closed in 2019 and its archive is partially dead). Game Informer's and Shacknews' own
  search endpoints return JS shells, so their negatives are retrieval-level.
- **The four pre-1.0 podcast parts, again**: the Part 3 page (S2232-60) prints no transcript, so the gap named in
  F2232-20 is unchanged and still the largest one in the English record.
- **The GDC 2019 talk body** and the **2018 EDGE print feature**: unchanged from the earlier sessions.
- **The itch devlog's per-post version numbers for 2019–2020**: the index prints none, and the 1.0 post slug guessed from
  its title returned 404; the maker-side version ladder therefore still starts at Version 20 (2024-04-08).

### What this session did to the answers

1. **The museum route is now measured, not guessed.** It is not "no captions"; it is "an English translation of the
   first 23 minutes of 116", and those minutes are introductions. The route cannot be closed further without ASR of
   Finnish audio, which this project does not do.
2. **The English talk record is complete.** Every entry the community lists has now been read in text form except the
   four audio-only podcast parts and the GDC video body. Two entries were also *withdrawn* as separate bodies: the
   "2020" recap is an extract of the 2019 lecture.
3. **Three more outlet groups are closed** (Game Informer, Shacknews, WIRED as a mainstream tech outlet) with named
   bodies or named counts, and one new dated maker quotation was found in a non-games outlet (The Verge, 2019-10-09)
   which says nothing about secrets.
4. **Nothing changed about the build record.** The fourth session added no build date and found none missing: the
   chronology from 2019-09-23 to 2025-01-25 stands, and the asset-level limit stands.

## Continuation 4 — fifth session, 22:17 → 22:39 UTC (same step)

This pass took the two free English bodies the record still listed as unread — the GDC 2019 design talk and the 2026
fan documentary — swept both whole from their own caption tracks, checked seven further outlet groups and two
mainstream outlets, and found that the Internet Archive was offline for the duration. **The GDC talk is clean**:
4,869 words of auto-captions with zero occurrences of secret, eye, glyph, hidden, puzzle, lore, spoiler, cipher,
mystery or message. **The documentary is a dead end for provenance**: 3,673 words, the word "eye" never occurs, its
single "secret" is the already-noted "ridiculous secret" paraphrase, and its description cites no source at all. The
talk record and the English narrative record are therefore both closed, and nothing changed about the build dates.

Method note. Both tracks were fetched from the public timed-text endpoint with `yt_dlp` metadata and one `urlopen`,
the method the fourth session used. No video or audio was downloaded, no transcript service was used, and nothing was
watched. No quotation is taken from either track for a secrecy claim because neither carries one; the one sentence
quoted below is marked as the narrator's paraphrase, not maker speech.

### Sources read in this session

| ID | Body and scope actually read |
| --- | --- |
| S2232-63 | GDC 2019, *Exploring the Tech and Design of Noita*, Petri Purho ([prXuyMCgbTc](https://www.youtube.com/watch?v=prXuyMCgbTc)), page publish date 2020-01-02, duration 1,860 s: the **whole `en-orig` automatic caption track**, 549,368 bytes, sha256 `39852b9121aa2cc79df556eeb28fe6d1382b3f4144224e9272be8ad4d81c21c4`, 1,651 text events, 4,869 words. Chapter list on the page: Continuous Big World 13:01, Game Design 14:05, Emerging Gameplay 15:04, Making Noita 16:32, Local Maximum 17:23, Randomness 19:21, New Worlds 20:56, Roguelite 22:00, Fixing Glitches 23:26, Communication 24:35, Questions 27:48 |
| S2232-64 | Seven further English outlet groups by their own site search: **DualShockers**, **Game Rant**, **TheSixthAxis** (all 200, no Noita URL listed), **Gematsu**, **God is a Geek** (403), **Siliconera** (no response), **Niche Gamer** (200, two Noita items) — plus Niche Gamer's two bodies, ["Niche Spotlight – Noita"](https://nichegamer.com/niche-spotlight-noita/) (2020-10-19, Frank Streva) and ["Niche Early Access – Encased, Noita, and More"](https://nichegamer.com/niche-early-access-encased-noita-and-more/) (2019-10-17, Frank Streva) |
| S2232-65 | Two mainstream outlets: VentureBeat site search (HTTP 429) and The Guardian's `theguardian.com/games/noita` (403) |
| S2232-66 | Wayback CDX query `steamdb.info/app/881100*`, window 2020-10-01 → 2020-11-15, run to tighten the `noitasecretbeta` first-appearance date: the service answered with its **"Internet Archive services are temporarily offline"** page |
| S2232-67 | *How 3 Programmers Made Gaming's Most Complex Pixel Simulation*, ThatGuyGlen ([DCAMRAbMq7c](https://www.youtube.com/watch?v=DCAMRAbMq7c)), published **2026-11-03**, 1,313 s: the whole `en-orig` track (324,039 bytes, 1,177 events, 3,673 words) and the 2,454-character description |
| S2232-68 | ITU, [The Design History of Noita](https://video.itu.dk/video/71884487/the-design-history-of-noita) page served 2026-12-01: 200, 28 KB, and **no caption, subtitle or transcript element** in the served page |
| S2232-69 | Five more English outlet groups by site search: **Indie Games Plus** (200, one Noita item, read), **COGconnected** (200, no Noita item), **GamingBolt** (200, three news items), **The Loadout** (200, none), **GameSpew** (403); the one body read is Indie Games Plus, ["'Noita' Uses Magic in Realistic (and Dangerous) Ways"](https://indiegamesplus.com/noita-uses-magic-in-realistic-and-dangerous-ways/), Joel Couture, **2019-09-27** |

### Information added

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2232-59 | S2232-63, the complete track: 1,651 events / 4,869 words, **0** hits for each of secret, eye, glyph, hidden, puzzle, lore, spoiler, cipher, mystery, message | **The last free English talk body is a dated negative.** The 2019 GDC session — the one design talk delivered before Early Access — contains no secrecy language; the makers' secrecy remarks live in the university lecture's Q&A (F2232-21/22/23), not in the talk about how the game was built. Limit: automatic captions on a 31-minute video; a mangled phrase would be missed, and the slides are not visible to a caption sweep |
| F2232-60 | S2232-64, Niche Gamer: the 2020 Spotlight reprints the press-kit team bios, including "he hasn't told about it to anyone. So please keep it a secret" (Teikari's board games); the 2019-10-17 item is a mixed Early Access roundup with a two-sentence Noita entry | **Another outlet group closed, and a reprint**: the outlet's only "secret" is the undated press-kit joke already held (S2232-59), so no maker interview and no second credit. Weakness: two items, no pagination |
| F2232-61 | S2232-64/S2232-65: three groups 200-with-no-Noita-URL, two 403, one silent, one 429, one 403 | **Four more outlet groups closed at retrieval level** (plus five more in S2232-69: Indie Games Plus, COGconnected, GamingBolt, The Loadout, GameSpew) and four routes recorded as refused, not worked around. The Indie Games Plus preview of 2019-09-27, read in full, is a mechanics piece with no maker quotation and no secrecy word. The 200-with-no-link negatives are weak because those search pages may render client-side |
| F2232-62 | S2232-66: "Internet Archive services are temporarily offline … We apologize for the inconvenience" (2026-12-01, during this pass) | **A dated route failure, not a negative**: the archive that supplied every SteamDB capture in stage 3 was unavailable for this pass, so the `noitasecretbeta` window (2020-09-25 → 2020-10-29) could not be narrowed and nothing here supports "no capture exists" |
| F2232-63 | S2232-67: "Arvi said they wanted to recreate the old feeling of hearing a ridiculous secret about a game and not knowing whether it was real"; the 2,454-character description lists a phone sponsor, Patreon, merch and a synopsis, **no sources**; `eye`/`eyes` **0**, `hidden` 0, `secret` 1, `puzzle` 0 in 3,673 words | **The 2026 documentary is a secondary narrative with no citation and no eye content.** It is the only English body found in this step that paraphrases a maker on the *reason* for hiding things, and the paraphrase cannot be traced from the page; it also never names the eyes, so it cannot be a source for the panels. Its one attributed anecdote — "a fellow game developer named Sarah Northway managed to discover several secrets … digging for hours" — is uncited too. Limit: a fan video, not maker speech |

Already covered, no credit: the 2021-04-02 Discord attribution ("Petri did the eye symbol stuff"), met again through a
2026 community repository during this pass — already held, with its caveats, in
[MECHANISM_SOURCES](../MECHANISM_SOURCES.md) ("read the pinned researcher's transcription … did not independently
retrieve the Discord original"); the Niche Gamer press-kit lines (S2232-59); the Game Developer 2019-03-13 Road to
the IGF interview and its 2020-01-06 video item (register); the documentary's existence and date (corrected in
F2232-45).

### Idea added in this session

| ID | Basis | Idea | Prediction about the published glyphs | Rough cost |
| --- | --- | --- | --- | --- |
| I2232-14 | F2232-59, F2232-21, F2232-23 | **Silence baseline for the maker corpus.** Count, body by body, how often the makers mention the *other* secrets they have confirmed (cauldron, music machine, alchemy recipes, the 34th orb) against mentions of the eyes, using the bodies already in this note plus the register. | **None on values.** It decides whether "the makers never talk about the eyes" is evidence about the eyes or simply how they talk about secrets: if the eyes are mentioned as often as the rest, the silence premise weakens; if least, it is specific to this secret. | ~2 h, documents only. |

### Found, not read (added in this session)

- **The Internet Archive** (Wayback and CDX): offline throughout this pass, so no archived SteamDB page could be
  re-queried and the secret-branch window stays open.
- **VentureBeat** (429), **The Guardian** (403), **Siliconera** (no response), **Gematsu** and **God is a Geek** (403):
  recorded, nothing bypassed.
- **The ITU CoG keynote video body**: the page serves no caption or transcript element, so the talk remains a page
  record only (S2232-68).
- **The GDC 2019 slides**: three further `media.gdcvault.com/gdc2019/presentations/` name guesses
  (`Purho_Petri_Exploring_the_Tech_and_Design_of_Noita.pdf`, the space-escaped variant, `Purho_Petri_Noita.pdf`) all
  return 403, consistent with the calibration that 403 means "no such object".

### What this session did to the answers

1. **The talk record is complete for readable speech.** Every English talk the community lists has now been swept from
   its own caption track except the CoG keynote (no caption element) and the audio-only podcast parts; the GDC talk —
   the last free one — has none of ten secrecy or cipher words.
2. **The English narrative record is closed too**: the 2026 documentary that paraphrased "a ridiculous secret" carries
   no source, never says "eye", and is a fan body.
3. **The outlet census is wider**: four more groups closed (three retrieval-level, one with two items read) and four
   routes refused.
4. **Nothing new about the build**: the archive outage blocked the only query that could have narrowed the
   secret-branch date; the chronology 2019-09-23 → 2025-01-25 stands.

## Continuation 5 — sixth session, 22:27 → 22:32 UTC (same step)

The fifth session closed the English talk record and left the outlet census with several groups only partly read. This
pass took the last unread bodies of two of them, re-queried the archive that had been offline (F2232-62), and read the
one build-record page that had never been opened (SteamDB's patch list), then traced the English encyclopaedia's eye
and secret citations to their sources. **No maker statement about the eyes was found and no build date changed.**
The only substantive additions are two completions and one provenance result.

### Sources read in this session

| ID | Body and scope actually read |
| --- | --- |
| S2232-70 | **PC Gamer**, the two bodies of its seven-item Noita index not read before: ["The explosive wizard roguelike Noita is leaving Early Access next month"](https://www.pcgamer.com/the-explosive-wizard-roguelike-noita-is-leaving-early-access-next-month/), Rachel Watts, `datePublished` **2020-09-23T16:46:47Z**, and ["PC Gamer plays: Untitled Goose Game, Resident Evil 2, Noita and… the Windows 10 Game Bar"](https://www.pcgamer.com/pc-gamer-plays-untitled-goose-game-resident-evil-2-noita-and-the-windows-10-game-bar/), **2020-01-10T15:39:20Z**; both reduced to text and swept |
| S2232-71 | **GamingBolt**, its three Noita items from the site's own `?s=noita` index: ["Rogue-Lite Platformer Noita Announced, From The Swapper Devs"](https://gamingbolt.com/rogue-lite-platformer-noita-announced-from-the-swapper-devs) (`datePublished` **2017-07-24**), ["Noita Snowy Update Adds 15 New Spells, New Game Plus, and More"](https://gamingbolt.com/noita-snowy-update-adds-15-new-spells-new-game-plus-and-more), Ravi Sinha, **2019-12-20**, and ["Noita Adds Steam Workshop Support in Latest Update"](https://gamingbolt.com/noita-adds-steam-workshop-support-in-latest-update), **2020-02-25**; all three bodies read |
| S2232-72 | **Wayback CDX re-query**, the stage-3 window that failed at S2232-66: `steamdb.info/app/881100/` for 2020-09-01 → 2020-11-30 (three captures), and `…/depots/`, `…/history/`, `…/branches/`, `depot/881101/` for 2019-10-01 → 2021-01-01 (no captures). The service answered normally this time |
| S2232-73 | **SteamDB "Patches and Updates"** page for 881100 through the [2026-11-26 capture](https://web.archive.org/web/20261126214622/https://steamdb.info/app/881100/patchnotes/): the metadata block and the page shell around the update-history table |
| S2232-74 | **English Wikipedia**, [Noita (video game)](https://en.wikipedia.org/wiki/Noita_(video_game)): the reference entries behind the "Secrets" paragraph (notes 15–17) and their link targets |
| S2232-75 | **"The Emerald Tablet / Noita Documents Directory"**, the public Google Sheet the encyclopaedia cites (CSV export, 5,906 bytes): the whole index of community documents |
| S2232-76 | Retrieval-level probes with no readable Noita body: **Yle** search and **Helsinki Times** search (empty), **Gamepressure** and **80.lv** and **Gamereactor** and **CGMagazine** searches (client-rendered shells, no item text), **Metro.co.uk**, **Hackaday** and **Boing Boing** searches (no Noita item) |

### Information added

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2232-64 | S2232-70: the 2020-09-23 news says "Noita … is leaving Steam Early Access on October 15" and quotes only the outlet's own reviewer ("a hilarious, horrifying wizard death experiment"); the 2020-01-10 roundup mentions Noita inside a multi-game column. The words eye, cipher, glyph, hidden language and puzzle do not occur in either | **PC Gamer is now complete at seven bodies and is a dated negative throughout**, including the pre-1.0 release-date news three weeks before launch. Limit: one outlet, and the roundup mentions the game only in passing |
| F2232-65 | S2232-71: the 2019-12-20 item's standfirst reads "Weather phenomena and **new secrets** are also part of the new content update", the body lists spells, liquids, New Game Plus and festive content, and no maker is quoted; the 2017 and 2020-02-25 items are a press-release rewrite and a Workshop-support brief | **Another outlet group closed**, and a dated use of the word *secrets* in English games press at **2019-12-20** — ten months before 1.0 — applied to generic update content, not to the eyes. It shows the word was available to press writers and still never attached to the panels |
| F2232-66 | S2232-72: the CDX answer for 2020-09-01 → 2020-11-30 is exactly **three** app captures — `20200925033527`, `20201105065022`, `20201127075033` — all already read in stage 3 (S2232-17); the depot, history, branches and depot-881101 queries return **no rows at all** for 2019-10 → 2020-12 | **The `noitasecretbeta` window cannot be narrowed by this route, and that is now a confirmed retrieval limit rather than an outage.** The branch's own recorded build time (2020-10-29 15:38, F2232-11) remains the only finer date. Corrects F2232-62's "offline" to "queried and empty" |
| F2232-67 | S2232-73: the page's metadata carries "Store Release Date 15 October 2020 – 17:03:02 UTC" and the field `RemotePlayTogetherTestingBranches: noitadev2`; the "Update history" table itself is rendered client-side and no row was captured | Two metadata details only: the **store** release time to the second (an hour later than the depot build time already held) and one more branch name (`noitadev2`, already seen in 2020 branch tables). **No new build date**; the patch table is not in the HTML |
| F2232-68 | S2232-74: the "Secrets" paragraph's eye sentence cites `noita.wiki.gg/wiki/Eye_Messages` and `…/Cauldron_Room` for its first half and ends its second half with `[citation needed]`; the paragraph's other two citations are the Google Sheet of S2232-75 and a Miro board ("Noita Relations") | **The encyclopaedia's secret material rests entirely on community documents**: two wiki pages and two community boards, with no press item and no maker statement among its citations. This sharpens F2232-14/19: the "engine-generated, not file-loaded" claim is not merely uncited, it sits in a paragraph whose every citation is community-authored |
| F2232-69 | S2232-75, the directory's own rows: "Noita Data — A version of the data.wak contents from 5/5/21 (Epilogue update), Rain (vexx32), 5/5/21" and "Noita Early Access Data — For those who want to dig into the early access data.wak, defektu, 12/11/22", beside "Eye Messages — Detailed Analysis", "Noita Eye Glyph Messages" (xkeeper, 3/25/2021) and "Eye Glyph Timeline" (GLoWhNo, 7/7/2024) | **The community kept copies of `data.wak` itself** — one from 2021-05-05 and an Early Access pack indexed on 2022-12-11. That is the only route anyone has to date assets rather than builds, and it is outside this step's rules (third-party game-data dumps were not fetched). Recorded as a pointer, not a source of fact |

Already covered, no credit: the 2019-12-20 GamingBolt item's content (the Snowy Update) is in the Steam release-note
register (S2232-29) and the patch chronology (S2232-41), so only its press wording is new; the Workshop support of
2020-02-25 is the mod-support change already held with the 2019-10-24 RPS news (S2232-1) and the AMA's modding answer
(F2232-37); the wiki.gg eye and cauldron pages the encyclopaedia cites are S2232-24/25, unreadable live and read through
the archive earlier.

### Idea added in this session

| ID | Basis | Idea | Prediction about the published glyphs | Rough cost |
| --- | --- | --- | --- | --- |
| I2232-15 | F2232-69, F2232-13 | **Date the assets from the community's own `data.wak` copies.** The directory names a 2021-05-05 data pack and an Early Access pack indexed 2022-12-11. Test: if such a copy is ever supplied lawfully, list whether a rune/eye asset or glyph table exists in it and what its internal date is; a 2020 pack containing the panels would push their implementation to the Early Access period, and a pack without them would date them to the Epilogue. | **None on values**, but it is the only route that could move the "present by 2020-10-19" bound earlier or later. **Needs owner/orchestrator approval first**, because it means handling third-party copies of game data, which this project has not done and this lane should not do unasked. | ~2 h if a lawful copy exists; 0 until then. |

### Found, not read (added in this session)

- **The 2021-05-05 and 2022-12-11 `data.wak` copies** indexed by S2232-75: not fetched; game-data dumps, outside this
  step's rules and named as I2232-15's precondition.
- **The "Eye Glyph Timeline"** (GLoWhNo, 2024-07-07) and the other community eye documents in the same sheet: lane 3's
  record, not lane 1's; listed as pointers.
- **Yle, Helsinki Times, Gamepressure, 80.lv, Gamereactor, CGMagazine, Metro, Hackaday, Boing Boing**: searches returned
  empty shells or no Noita item; recorded as retrieval-level negatives, nothing bypassed.

### What this session did to the answers

1. **The outlet census is a little wider and two groups are now complete** (PC Gamer 7/7, GamingBolt 3/3), with one
   dated generic use of "secrets" in press at 2019-12-20 and no eye mention anywhere.
2. **The build-dating limit is now confirmed, not merely blocked**: the archive holds no capture of any SteamDB depot,
   history or branch page in the 2019–2020 window, and the three app captures in the secret-branch window were already
   read. Nothing can narrow 2020-10-29 from this route.
3. **The English encyclopaedia's secrecy paragraph is community-sourced end to end**, which is a provenance result for
   F2232-14 rather than a new fact about the game.
4. **The only route that could date assets is a community `data.wak` copy**, which this lane will not fetch without new
   direction (I2232-15).

## Continuation 7 — eighth session, 22:37 → 22:41 UTC (same step)

This continuation was told to keep reading **new** sources in a fixed order until 110 minutes had passed since 20:49 UTC.
The wall clock at resume read **22:37:49**, i.e. about 108 minutes into the step, so only the last two minutes of the
110-minute target remained. The three ordered stages were therefore checked for *unread* material first, and only one
route was open:

1. **Places named in the task and not yet in this note** — nothing left. The GDC Vault session record (S2232-12), the
   `media.gdcvault.com` slide probes (S2232-13, plus three more names at S2232-63's session), the CoG 2021 programme
   (S2232-14), the live and archived SteamDB pages (S2232-16 … -19, -37, -38, -73) and the itch page and devlog
   (S2232-20, -30, -62, -77) were all read in sessions 1–7.
2. **Lane 1's not-yet-visited list in `~/eyeloop/RESEARCH_STATE.md`** — three routes, all closed earlier and none
   reopened: the museum VOD (S2232-46/F2232-43: Finnish, no caption track; the English translation stops at 23:24,
   F2232-46), the 2021 community survey's published results (F2232-18, F2232-29: never published as a results sheet),
   and the CoG keynote slides (F2232-8: no deck posted).
3. **The most promising reference met so far that was still unread** — the **talk page** of the encyclopaedia article
   whose "Secrets" paragraph this step traced (S2232-74, F2232-68). That was the one cheap, in-lane body left.

Bookkeeping on resume: `git status -sb` showed `## main...origin/main` with nothing uncommitted or unpushed; no 2227
catch-up commit was needed. `notes/pending/` holds `step2233_IDEAS_ROWS.md` and `step2234_IDEAS_ROWS.md`, both for steps
still running in other lanes, so neither was touched; the row files for the reviewed steps 2226, 2228 and 2229 are
already folded into [IDEAS](../IDEAS.md) and no longer exist.

### Source read in this session

| ID | Body and scope actually read |
| --- | --- |
| S2232-78 | English Wikipedia, [`Talk:Noita (video game)`](https://en.wikipedia.org/wiki/Talk:Noita_(video_game)) raw wikitext, 3,812 bytes, read whole on 2026-12-01 22:38 UTC |

### Information added

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2232-71 | S2232-78: the page holds **two** threads only — "Removed content: side-scrolling and etymology" (opened 2020-10-21 by an IP editor, answered the same day by Megaman en m) and a 2024-04-26 Wiki Education course-assignment banner — and a case-insensitive scan for `eye`, `secret`, `citation` and `glyph` returns **nothing** | **The uncited half of the encyclopaedia's eye sentence has never been discussed by an editor.** The `[citation needed]` tag stands unattended, which fits F2232-68 (the paragraph's citations are all community documents) rather than a contested claim, and it means no Wikipedia discussion supplies the missing maker source. Limit: a talk page is not the article's edit history; the tag's insertion date and any edit-summary argument would need the revision history, which was not read. |

### What this session did to the answers

No maker statement about the eyes was found and no build date changed — the two questions this step was written to
answer stand as sessions 1–7 left them. The one addition is a provenance completion: the encyclopaedia route has now
been read on **both** sides (article and talk page), so it cannot be cited as a route that was only half checked.

**Scratch.** `results/gather_2232_20261201/generated/c7/` (one 3.8 KB wikitext file) was **deleted** after the row
above was written.

## Final counts and timing (all seven sessions)

**Reading: about 101 minutes.** 42 (session 1) + 15 + 13 + 11 + 13 (sessions 2–5) + about 5 (session 6, 22:27 → 22:32) +
about 2 (this session, 22:38 → 22:39).
The task's 110-minute target was not reached. The reason is unchanged and is now measured rather than asserted: the
accessible supply of unread English maker bodies is empty — every written interview on the community's catalogue, every
English talk with a caption track and every English outlet group listed in stage 1 has been read, and what remains is
audio with no captions (four podcast parts, the CoG keynote, the museum interview past 23:24) or print behind a reader
login (EDGE, April 2018). The last two sessions found bodies only by widening the outlet census, which yields dated
negatives rather than new maker speech, and this session's own supply was two PC Gamer bodies and three GamingBolt
briefs.

**Honest final count: 78 sources (S2232-1 … S2232-78), 71 information items (F2232-1 … F2232-71) and 16 ideas
(I2232-1 … I2232-16).** (The sixth session's line said "16 ideas" by a counting slip; at that point there were 15.
I2232-16 was added in continuation 6.) Of the 78 sources, ten are dated retrieval-level negatives (S2232-8, -9, -24, -36, -45, -46,
-61, -65, -68 and -76) and one contributed a single release-date field (S2232-23); F2232-45 and F2232-49 are corrections,
F2232-57 is a caption-level verification, F2232-66 corrects F2232-62 and F2232-70 corrects F2232-16. About eighteen items
are "already covered, no credit" and are listed rather than counted. Nothing was run, tested, measured or fitted; no glyph was read or measured;
the private fixture and the historical answer artifacts were not read, hashed or searched; no login, paywall,
cookie wall or challenge was bypassed and no external body was contacted.

**Scratch.** This session wrote to `results/gather_2232_20261201/generated/c5/` (ten pages and two text reductions,
about 4.9 MB, kept only for the minutes it took to write the rows above) and **deleted the directory** afterwards.
What is kept is the same set as before: ROUTES.tsv, QUOTES.tsv, CHECKPOINTS.md and the two small helpers. Every earlier
session's scratch tree was deleted the same way.

**One environment note.** The Wayback CDX service answered normally at 22:27–22:29 UTC this session, so the earlier
"temporarily offline" reading (F2232-62) was an outage of that hour, not a policy change; nothing was retried more than
once.

## Continuation 6 — seventh session, 22:33 → 22:39 UTC (same step)

This pass took the last unread label in the maker-side build record: the **file-version row that itch prints on each
devlog post**. It found no maker statement and no new build date, and it **corrects** one reading this note drew from
those labels. The lane's remaining routes named in `~/eyeloop/RESEARCH_STATE.md` (the museum VOD, the 2021 survey
results, the CoG keynote slides) were already closed by the earlier sessions, so nothing there was reopened.

Method note. Eleven of the devlog's posts were fetched through the same public index used in the earlier sessions and
each page's `span.version_name` row was read with a one-line regex; no download, no login, no archive needed. The
devlog index lists the posts oldest-and-newest in one page, and the pages carry the file row only where a build was
attached.

### Sources read in this session

| ID | Body and scope actually read |
| --- | --- |
| S2232-77 | [nollagames.itch.io/noita devlog](https://nollagames.itch.io/noita/devlog) index (38 post URLs) and **twelve** post pages read for their file rows only: the 1.0 post [`187222`](https://nollagames.itch.io/noita/devlog/187222/noita-10-release) plus `bugfixes-jan-25-2025`, `bugfixes-aug-12-2024`, `bugfixes-apr-30-2024`, `noita-epilogue-2-update`, `bugfixes-feb-14-2024`, `bugfixes-jan-18-2024`, `bugfixes-dec-21-2023`, `bugfixes-dec-15-2023`, `bugfixes-dec-13-2023`, `bugfixes-aug-29-2023`, `bugfixes-jun-19-2023`, `bugfixes-mar-11-2023`; post bodies not re-read (already in the register) |

### Information added

| ID | Source, date and short exact quote | What it establishes, and its limit |
| --- | --- | --- |
| F2232-70 | S2232-77: the 1.0 post's file row reads "noita-windows.zip 177 MB / **Version 40** / Oct 15, 2020"; the eleven later posts run **Version 12** (2023-03-11), 13, 14, 15, 16, 17, 18, 19, 20 (Epilogue 2, 2024-04-08), 21, 23, **24** (2025-01-25) | **Correction to F2232-16's "version ladder".** The labels are **not one ascending series**: the 2020 1.0 build is labelled 40 while the 2025 build is 24, so the numbers cannot be extrapolated backwards and cannot date anything before 2023-03-11. What survives is the monotonic 12 → 24 run from March 2023 onwards, whose dates still agree with the Steam and GOG tables; the build chronology (F2232-12, F2232-39) is unaffected because it rests on dates, not labels. This is a correction, not a new fact, and earns no build-dating credit |

### Idea added in this session

| ID | Basis | Idea | Prediction about the published glyphs | Rough cost |
| --- | --- | --- | --- | --- |
| I2232-16 | F2232-70, F2232-12 | **Per-post upload dating of the itch record.** Each of the 38 devlog posts that carries a build row also prints a version date; read all 38 rows and tabulate post date, version label and version date, then compare with the Steam news timestamps and the GOG build table. Test: do the itch upload times fill any 2019–2020 patch gap in the other two records, and does any post carry two rows (a re-upload) that would date a second build for the same announcement? | **None on values.** It can only sharpen the build chronology, which bounds when the panels existed, never when they were authored; a second row on a post would be the one genuinely new date this route could yield. | ~1 h, 38 public pages. |

### What this session did to the answers

1. **The maker-side build labels are corrected**, not extended: one 2020 label (Version 40) breaks the ladder reading,
   and the surviving monotonic run starts in March 2023.
2. **No new maker speech and no new build date.** The English record and the chronology stand exactly as the sixth
   session left them.
3. **The lane's remaining named routes are closed** (museum VOD unreadable, survey results unpublished, keynote slides
   never posted), so this step stops here rather than reopening one of them.

**Scratch.** `results/gather_2232_20261201/generated/c6/` (the index page, the 1.0 post and the twelve post pages, about
0.6 MB) was **deleted** after the rows above were written; nothing else was created.

**One completion, no new item.** The four podcast episode pages other than Part 3 were fetched for a transcript check
(`eggplant.show/into-the-depths-noita-part-1`, `-2`, `-4` and `-5`, all HTTP 200 on 2026-12-01 22:37 UTC, 38–40 KB each):
each embeds one audio file and **none of the four carries the word "transcript"**. Together with Part 3 (S2232-60) that
makes the audio-only negative cover **all five parts**, so F2232-56 can be read as a series-level finding rather than a
single-page one. It is recorded as an extension of F2232-56 and not counted as a new information item.
