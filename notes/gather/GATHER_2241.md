# Gather 2241 — the modding gate: opening the game, datamining and hidden files

Lane 1 (the makers and the game). **Gathering only.** Nothing was run, unpacked, fitted or measured; no Eye
input file was opened or hashed; no glyph was counted; no game data was downloaded; no mod, unpacker or game was
launched; nothing was posted, logged in or purchased. Sources are public pages, public repositories and public
archives. Full detail and the reading clock: [receipts](../../results/gather_2241_20261202/).

Clock: start 2026-12-02 02:51:29 UTC; hard stop 05:51:29 UTC; a 120-minute reading floor and a 180-minute stop.
Stage checkpoints and the sampled wall clock are in `CHECKPOINTS.md`; minutes of reading by the wall clock are
reported in the final message and under “Reading span actually achieved”.

## What the question was

What did the makers say, and when, about opening Noita to mods, about players datamining the game files and
about keeping secrets from extraction — and does the maker-side mod-support record (Workshop announcement and
notes, official modding documentation, maker posts 2019–2025) contain any dated statement or shipped
instruction text that bears on the Eye panels' authorship, entry date or intended discovery route? Which
statements are new against [DEV_STATEMENTS](../DEV_STATEMENTS.md), and where do they contradict it?

## Answer in short

No maker text in the mod-support record names the Eye panels, a glyph alphabet, a cipher, an author or an entry
date. What the record does supply is a **chronology that contradicts the policy sentence the register already
holds**. In September 2019 Harjola said mod support would wait until “people have found some of the game's
secrets” and Purho said it was off “since we want to keep some of the secrets secret”; on **2019-10-23**, five
weeks later and nearly a year before 1.0, the makers enabled experimental mod support in the pause menu,
shipped the `tools_modding` folder, and added “a secret ending” and “a secret wormy thing” in the same patch.
So the gate was opened while the secrets were still unfound, and a new secret shipped alongside the tools. The
2019-12-09 Aalto line that the team had “hidden away the game files” therefore cannot mean `data.wak` was
inaccessible: the makers had already given players the unpacker. It means packed builds and no loose files, not
protection from extraction.

The documentation half points the same way. The official `NollaGames/noita-modding` repository was created on
2020-02-28, four days after the Steam Workshop launch, and its first instruction is to run `data_wak_unpack.bat`
so that “Noita data … can be edited”. The official game site's only modding page offers two generator zips and
no documentation at all. Community documentation goes further: by 2019-10-31 it told players that unpacking gives
“plain access to all of Noita's Lua code, entity XML definitions and spritesheets”, and that they “can now
literally go and check out any gameplay secrets”. The maker API moved the same way: mods could define full game
modes by 2019-12-19, the default Lua sandbox withheld the `io` and `os` libraries so mods could not roam the
disk, and by 2024-04-30 ordinary Lua could test file existence, read text assets and read/write image pixels
through maker-supplied functions. That claim is true for data assets and false for the Eye panels, which the
October 2020 rendering trace places in engine glyph bitmaps rather than in `data.wak`. The makers did not need a
policy to keep the panels out of the extractor; the panels were not in the extracted data.

The only later maker-side link to the panels is indirect: the game's generic **mod restriction** flag disables
the Eye Messages and the Cauldron Room when any non-translation mod is active. A 2024 community page lists the
two secrets beside achievements and bones files and calls the reason “likely … to keep them more secret/hidden”;
a 2025 mod and a 2024 engine patcher claim to re-enable them. That is a generic anti-mod switch, not an Eye-specific
protection, and no maker text explains it. The intended discovery route for the panels remains unnamed in the
maker record. **Nothing readable appeared, nothing was tested, and no glyph or plaintext claim is made.**

## Comparison with DEV_STATEMENTS

[DEV_STATEMENTS](../DEV_STATEMENTS.md) holds three relevant things: Purho's 2019-09-21 answer that mod support
was off “since we want to keep some of the secrets secret” and would return “once the secrets are out”; the
December 2019 Snowy-update modding lines about `ProceduralRandomf()` and `Randomf()`; and the Lua documentation
locator at `github.com/NollaGames/noita-modding/wiki/Lua-scripting`, described as containing TODO and the
shipped path `tools_modding\lua_api_documentation.txt`. It does **not** hold Harjola's Workshop answer, Purho's
level-editor answer, the 2019-10-23 opening, the January 2020 modding agreement, the February 2020 Workshop
launch, the official repository, the 2021/2024/2025 mod notes, the Aalto datamining sentence (held instead at
F2207-5 and F2232-22), or the community restriction documentation.

Three contradictions follow. **First**, the 2019 quote reads as a policy, but the official notes show the policy
lasted five weeks: experimental mod support opened on 2019-10-23, during Early Access and nearly a year before
1.0, and the same patch added a secret ending and a secret wormy thing. Whatever “the secrets” were, they were
not a precondition that was met before the gate opened. **Second**, the December 2019 “hidden away the game
files” sentence cannot mean the archive was protected, because `tools_modding` and `data_wak_unpack.bat` had
shipped seven weeks earlier and the official documentation later made unpacking the first step. It means the
release was packed and not diffable, not that extraction was blocked. **Third**, the Lua documentation locator's
TODO status makes the official documentation look thinner than it became: the repository's eleven pages were a
deliberate, if unfinished, guide, and their first instruction is to unpack all of `data.wak`. None of the three
contradictions dates the Eye panels; they only strip the “mods were withheld to protect the secrets” reading of
its force.

## Reading span actually achieved

The start sample is 02:51:29 UTC; subsequent samples are listed in `CHECKPOINTS.md`. The step read in four
sittings (the archived AMA exchange; the Workshop launch and official notes; the official repository and wiki
documentation; the community restriction tools and file-format pages), and the final pre-commit sample is 04:51:53, so the step spent about **120 minutes of wall clock** from the
02:51:29 start, with the 120-minute reading floor passed at that sample; the close is inside the 180-minute
stop. No audio was fetched, no page behind a login was opened, and no game data was downloaded.

## Stage 0 — bookkeeping

`git status --porcelain` was empty at head `29f8187aa`. `notes/gather/GATHER_2239.md`, `GATHER_2240.md`,
`notes/pending/step2239_*` and `step2240_*` and every other clone were left untouched. In
[IDEAS](../IDEAS.md) and [GATHER_SHORTLIST](../GATHER_SHORTLIST.md) the six 2238 rows struck at review
(I2238-2, -3, -6, -8, -10, -16) were removed and the eleven accepted rows (I2238-1, -4, -5, -7, -9, -11, -12,
-13, -14, -15, -17) kept. The two older pending files `step2236_IDEAS_ROWS.md` and `step2237_IDEAS_ROWS.md`
were folded into the ledger and deleted; `step2240_IDEAS_ROWS.md` was left in place because that step is still
running.

## Stage results

| Stage | Result |
| --- | --- |
| 0. Bookkeeping | **Success.** The six struck 2238 rows were removed from IDEAS and the shortlist, the eleven accepted rows kept, the 2236/2237 pending rows folded, and the live 2239/2240 paths left alone. See “Stage 0” above. |
| 1. The gate in context | **Success.** The archived 2019-09-21 AMA exchange was read in context. It yields Harjola's Workshop answer and Purho's level-editor answer, both new; the already-held secrecy sentence and the “after launch when people have found the game's secrets” answer are not recounted. No maker datamining remark appears in the thread; the archived branch with the devtools question is not expanded. |
| 2. The Workshop launch | **Success, with one wall.** Three dated maker texts were read (2019-10-23, 2020-01-24, 2020-02-24), plus the 2021-03-30, 2024-04-08 and 2024-04-30 notes. The Workshop landing page is a dated negative: no maker description. The Steam client and login were not used. |
| 3. Official documentation | **Success, with a shipped-only gap.** The `noitagame.com/modding/` page, the official `NollaGames/noita-modding` repository (eleven files, three commits) and the release-note modding corpus were read. The modding agreement and `READ_ME_FIRST.txt` exist only in the shipped folder and were not downloaded; recorded under “Found, not read”. The official site has no prose documentation. |
| 4. The makers on datamining | **Dated negative.** The indexed bodies re-read at their mod/datamine passages yield only the already-held Aalto 2019-12-09 sentence (F2207-5, F2232-22) and the Baba editor analogy (F2238-28). The 2019 AMA text has no “data mine”, “unpack” or “files” occurrence. No maker statement says the Eye panels were protected from extraction. |
| 5. Public modding documentation | **Success.** Fifteen community documentation bodies were read: Modding, Data.wak, How to install, Mod Restrictions, Lua API, File Formats, Guide: folders and eight subject guides. The Eye Messages appear only in the restriction list, as a run-level spawn condition; no eye asset, path or extraction note appears. The “any gameplay secrets” sentence is an overclaim for engine-drawn panels. |
| 6. Close the readable list | **Success within the task's limits.** The restriction-lifting mod, the engine patcher and the 2025 Japanese tutorial were followed. The EDGE print, audio-only podcasts, museum minutes past 23:24 and any `data.wak` copy remain dated negatives, as the task directed; no ASR, paywall bypass, login or owner data was used. |

## Sources

| ID | Event, date and route | Read |
| --- | --- | --- |
| S2241-1 | **r/Games AMA, “We are Nolla Games, the team behind the upcoming … Noita”, 2019-09-21**, archived page `web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/`, 851,729 bytes | Whole thread text extracted; every `modding`, `workshop`, `secret`, `file`, `data`, `unpack` and `devtool` hit read in context |
| S2241-2 | **Noita update #5 release notes, 2019-10-23**, `noitagame.com/release_notes/20191023` (2,236-byte page) and the Steam announcement listing (`store.steampowered.com/news/posts?appids=881100&enddate=1572000000`) | Whole note and announcement prose |
| S2241-3 | **Noita update #9 release notes and announcement, 2020-01-24**, `noitagame.com/release_notes/20200124` and the Steam listing (`enddate=1580500000`) | Whole note and announcement prose |
| S2241-4 | **Steam Workshop Update release notes and announcement, 2020-02-24**, `noitagame.com/release_notes/20200224` and the Steam listing (`enddate=1583245925`) | Whole note, install guide and featured-mod list |
| S2241-5 | **Steam Workshop landing page for Noita (app 881100)**, `steamcommunity.com/app/881100/workshop/`, read 2026-12-02 | Whole rendered page text; no maker description present |
| S2241-6 | **NollaGames/noita-modding**, public GitHub repository: metadata and initial commit 2020-02-28T10:57:02Z, last content commit 2020-03-20T18:33:44Z; eleven markdown files (README, Home, Getting-started, Modding-basics, Best-practices, Publishing-mods, Lua-scripting, Installing-mods, Creating-character-sprites, Custom-localizations, Modding-audio; 5,023 bytes total) | All eleven files in full, plus the commit list via the public API |
| S2241-7 | **noitagame.com/modding/**, live official page, read 2026-12-02; no Wayback capture returned by the availability API | Whole 198-byte page: heading and two zip links |
| S2241-8 | **noita.wiki.gg “Modding”**, page 3528, current revision 2026-01-08; the search index gives a 2019-10-31 publication date | Whole wikitext (5,914 bytes), including the extraction and hidden-items instructions |
| S2241-9 | **noita.wiki.gg “Modding: Data.wak”**, latest revision 85144 on 2026-08-13, created 2020-06-07 by Ryysst per the revision list | Whole current wikitext; revision list only, no old revision body (Cloudflare blocked `oldid`) |
| S2241-10 | **noita.wiki.gg “Mod Restrictions”**, created 2024-03-25, last revision 2025-03-07 by DexterCD | Whole wikitext |
| S2241-11 | **noita.wiki.gg “How to install mods”**, page created 2019-10-28, current revision 2026-05-25 | Whole current wikitext |
| S2241-12 | **Steam Workshop item “Disable Mod Restrictions”**, posted 2025-03-07 10:34 (display timezone unknown), author dextercd; description and the visible comments read 2026-12-02 | Description and the comment block returned without login |
| S2241-13 | **GitHub NathanSnail/noita_engine_patcher**, repository created 2024-05-18; commits “disable mod restriction” 2024-05-18T23:44:10Z and “eyes” 2024-09-07T07:47:06Z; README created 2025-05-03 | README in full and the commit messages; the mod's code was not opened |
| S2241-14 | **Noita release notes, 2024-04-08, 2024-04-30 and 2025-01-25**, `noitagame.com/release_notes/20240408`, `…/20240430`, `…/20250125` and the full `noitagame.com/release_notes` index (118,087 characters of extracted text) | The modding lines in context, including the security fix, the file-reader functions and the unsafe-paths flag |
| S2241-15 | **Steam announcement, “Noita Epilogue Update”, 2021-03-30**, `store.steampowered.com/news/posts?appids=881100&enddate=1618510196` | The announcement prose and the modding section |
| S2241-16 | **tamakoma.com, “Noitaで重音テトmodをつくる”, 2025-05-31**, a public Japanese mod-making tutorial | The whole article, including the required-reading list and the quoted uploader prompt |
| S2241-17 | **noita.wiki.gg “Technical: File Formats”**, current page, read 2026-12-02 | Whole wikitext (12,993 bytes), including the `data.wak` structure and save encryption |
| S2241-18 | **noita.wiki.gg “Guide: Noita folders”**, current page, read 2026-12-02 | Whole wikitext (5,667 bytes), including the `data/` description and save keys |
| S2241-19 | **noita.wiki.gg “Eye Messages”**, current page, read 2026-12-02 | Only the mod/spawn-condition passages, by keyword |
| S2241-20 | **The indexed maker bodies already read at 2207, 2232, 2235 and 2238**: Aalto 2019-12-09 (S2207-17), 2232's press and talk set, 2235's Reddit/Twitter set, 2238's caption set | Re-read only the mod, datamine, file and secret passages named in the notes; no new body |
| S2241-21 | **Steam Workshop item “Better font (English)”**, posted 2020-05-16, description and visible comments read 2026-12-02 (public) | The comment naming `tools_modding/Noita-ModdingAgreement-v100.rtf` and the licence objection |
| S2241-22 | **noita.wiki.gg “Modding: Lua API”**, current page (API version 12), read 2026-12-02 | The restricted/unrestricted API sections and the “Unsafe mods” switch |
| S2241-23 | **Eight noita.wiki.gg modding guides**: Making a custom environment (22,576 bytes), Audio (8,301), Making a custom material (29,882), Making a custom perk (3,771), Making a custom spell (5,458), Image Emitters (10,299), Fog of War (1,721), Tags System (3,239); read 2026-12-02 | The replacement/extraction sections and every `secret`/`eye`/`data.wak` hit |

## Information

| ID | Source, date and exact passage | What it establishes, and its limit |
| --- | --- | --- |
| F2241-1 | S2241-1, Harjola (`NollaOlli`), 2019-09-21, answering “Will the game have workshop support?”: “We'd sure love to have workshop support. What I can say is that the game will probably have at least some sort of mod support, though probably not on day one. It'd be super interesting to see what kind of mods people make!” | **New against the register.** Before the secrecy answer, the second developer states the plan: Workshop support wanted, *some* mod support likely, explicitly **not day one**. It names no secret and no data access. |
| F2241-2 | S2241-1, Purho (`gummikana`), 2019-09-21, answering a level-editor question: “Hopefully there will be modding support in the future, so people can do ‘levels’ that way. There probably won't be a proper level editor.” | **New.** Mod support was the intended route to player-made levels, and there was no plan for a shipped editor. This is the Noita counterpart to the hidden Baba editor story and it is a stated *absence* of a maker tool. |
| F2241-3 | S2241-2, 2019-10-23: “this update enables the experimental mod support for Noita … To get started with making mods, see Noita/tools_modding folder”; the same notes add “FEATURE: Added a secret wormy thing” and “UPDATE: Added a secret ending”; the announcement points players to `modworkshop.net` because “there are already a number of small and big mods available”. | **New as a chronology, not as two dates.** The date is already held (F2204-42, S2164-18) and so is the secret-ending line; the new point is the **contradiction**: the 2019-09 “not on day one / after launch when the secrets are found” plan gave way five weeks later, during Early Access and nearly a year before 1.0, with a new secret in the same patch. The policy sentence was a temporary state, not a rule. |
| F2241-4 | S2241-3, 2020-01-24: “MODDING: Added modding agreement”. | **New.** The makers added a legal agreement governing mods one month before the Workshop launch. Its text is shipped only (`tools_modding/Noita-ModdingAgreement-v100.rtf`) and was not read; the date and existence are maker facts. |
| F2241-5 | S2241-4, 2020-02-24: “Noita now has Steam Workshop support! … Guide to installing mods 1) Click on Mods … 6) Start a new game”; the featured mods add a playable deer, spells, enemies, a config menu, an anvil room and selectable classes; the notes add “MODDING: Added support for translation mods”. | **New.** The maker-written launch text defines the public scope of mods by example (characters, spells, enemies, rooms, classes, translations) and gives a six-step player procedure. It says nothing about what mods may read and nothing about secrets. |
| F2241-6 | S2241-5, read 2026-12-02: the Noita Workshop landing page renders as navigation plus “The Steam Workshop for Noita”; no maker-written description, rules or introduction is present. | **Dated negative.** The Workshop landing page carries no maker text that could describe mod scope or the secrecy policy. A page behind the Steam client is not needed; this is the public page. |
| F2241-7 | S2241-6, repository created 2020-02-28T10:57:02Z (initial commit is a one-line README pointing at the wiki), four days after the Workshop launch; the eleven wiki page files were imported in the 2020-03-20 commit. `Getting-started.md`: “Copy all files from Noita\tools_modding into the Noita root … Run data_wak_unpack.bat … This will unpack Noita data, so it can be edited.” `Home.md`: “This wiki is still very much work-in-progress”. | **New and central.** The official wiki postdates mod support by four months and the Workshop by four days; its first instruction is to unpack the whole data archive. The docs are maker-authored (repository owned by NollaGames) and both dates are in the commit history. |
| F2241-8 | S2241-6, `Home.md`: “Mods … can add and customize player characters, spells, perks, game balance, gameplay, localizations and much more”; `Publishing-mods.md` whitelists `.txt .csv .bmp .xml .png .lua .frag .vert .bank .bin` and lists tags including `total conversions`, `game modes`, `cheats`. | **New.** The makers grant a broad scope in writing, including total conversions and game modes, and restrict only which file types the Workshop uploader carries. No category is reserved or protected. |
| F2241-9 | S2241-7, live 2026-12-02: `noitagame.com/modding/` contains only “Modding extra tools”, `wand_generator.zip` (1.3 MB) and `gun_generator.zip` (1.3 MB), and no prose or documentation; `noitagame.com/mods` is a 404 and the availability API returns no Wayback capture. | **Dated negative.** The game site's official modding page is a two-link tools page, not a guide. The documentation lives on GitHub and in the shipped folder, so there is no maker web page to search for a policy sentence. |
| F2241-10 | S2241-8, “Modding” page, current: “All of Noita's base assets (spritesheets, scripts, entity definitions) are packed inside Noita/data/data.wak”; after unpacking, “Many of the resources might be hidden. Click the ‘View’ button and check ‘Hidden items’”; and “Now you have plain access to all of Noita's Lua code, entity XML definitions and spritesheets. You can now literally go and check out any gameplay secrets”. The search index dates the page to 2019-10-31. | **New.** The community doc dates the extraction route to within eight days of mod support and states its reach: all base assets and “any gameplay secrets”. The hidden-items note is a Windows attribute, not an archive protection. The claim's limit is that it covers data, not executable code. |
| F2241-11 | S2241-10, “Mod Restrictions”, created 2024-03-25, last revised 2025-03-07: a non-translation mod disables achievements, bones files, the Gods messages, “The spawning of the Eye Messages” and “The spawning of the Cauldron Room”; “The messages from the gods, Eye Messages and Cauldron Room are likely disabled to keep them more secret/hidden”. | **New as a scope statement.** The flag is a generic list, with the eyes beside achievements and the Cauldron, and the community's stated reason is secrecy. It does not say the panels are protected from data extraction; it says they do not spawn in a modded run. The older fact (F2211-17) already holds the run flag and the spawn conditions. |
| F2241-12 | S2241-12 and S2241-13: the “Disable Mod Restrictions” mod (2025-03-07) lists “Two Secrets eyes eyes eyes and cauldron”; the engine patcher (repository 2024-05-18) adds a feature “Eyes render as circles: Change the eyes to render like the Paha Silmä, requires disable mod restrictions to be enabled”, commit “eyes” 2024-09-07. | **New and dated.** By September 2024 a public binary patch could redirect the eye rendering, and by March 2025 a Workshop mod advertised re-enabling the eyes. This is community technical work, not maker text; it shows the panels are a distinct engine draw path tied to the generic restriction flag. |
| F2241-13 | S2241-14, release notes **2024-04-30**: “MODDING: -enable_unsafe_paths command argument added, it allows the game to access all files on your hard drives”; also “-enable_recording_stuff”. | **New.** The maker note implies that, without the flag, the game and its mods are **not** free to read arbitrary disk files. This is the closest maker text to “protecting data”, and it protects the user's filesystem, not `data.wak` or the panels. |
| F2241-14 | S2241-14, 2024-04-08: “BUGFIX: Fixed a security vulnerability in the modding API (Thank you Dexter Castor Döpping)”. | **New.** A dated maker acknowledgement that the modding API had a security hole, fixed in the Epilogue 2 update. It says nothing about what the hole reached; it is a sign the API is sandboxed and maintained, not a statement about secrets. |
| F2241-15 | S2241-15, 2021-03-30: “There is also a thriving modding scene, which is producing amazing mods for the game. And most importantly the Noita player community is more active than ever.” | **New.** The makers' first explicit public endorsement of the modding scene, in the last major update announcement. It names no mod, no data access and no secret. |
| F2241-16 | S2241-16, 2025-05-31: the tutorial says the required reading in `Noita\tools_modding` is `READ_ME_FIRST.txt` and `Noita-ModdingAgreement-vXXX.rtf`, and quotes the uploader prompt: “Modding Noita is only allowed if you agree to the Modding Agreement … Uploaded mods will be hidden until you have agreed the Steam Workshop Legal Agreement.” | **New.** A dated community confirmation that the shipped instruction set contains a first-read file and a modding agreement, and that the uploader gates publication on assent. It does not quote the agreement's clauses. |
| F2241-17 | S2241-17: `data.wak` is a little-endian virtual file tree containing “the virtual file tree of the game's assets”, extractable with the `-wizard_unpak` launch flag; save files use AES-128-CTR, and the page lists `SecretsOfTheAllS` / `ThreeEyesAreWatc` for stats. S2241-18 adds the default save keys `WhenYouHaveNothingLeftToSeek` / `PeopleWillRejoiceAndDance`. | **New documentation body, two separable points.** (a) The archive format and the undocumented `-wizard_unpak` route are public; (b) the thematic default passphrase “WhenYouHaveNothingLeftToSeek / PeopleWillRejoiceAndDance” is not in the register (the stats passphrase is already held). Both are community documentation, not maker speech, and neither is an Eye key. |
| F2241-18 | S2241-18: the `data/` folder is described as “Uncompressed data.wak files”, and the same save keys are repeated; `_stats.salakieli` is labelled with the full strings “SecretsOfTheAllSeeing” and “ThreeEyesAreWatchingYou”. | **New only as a second documentation body.** It confirms that the modding route treats `data/` as the unpacked archive and that the save encryption is deliberate. It adds no eye fact beyond F2241-17 and the already-held save keys; counted once, with this row as the cross-check. |
| F2241-19 | S2241-20, the indexed maker record re-read at its mod/datamine passages: Aalto 2019-12-09 “hidden away the game files … people couldn't just … data mine all the changes” (F2207-5, F2232-22); 2235's 2019-09 Reddit set (no datamining word); 2238's 2020-03-18 Baba editor account (modders found the editor, not Noita); 2232's press set (no maker datamining passage). | **Dated negative for the maker record, 2019–2025.** Apart from the already-held Aalto sentence and the Baba analogy, no maker body in the indexed set discusses datamining Noita, `data.wak`, extracted files or protecting the Eye panels. 2235's keyword screen did not include `datamine`/`files`, so this step screened the full archived AMA text separately: zero occurrences of “data mine”, “unpack” or “files”; one “data”, in the page navigation. |
| F2241-20 | S2241-2 + S2241-10 + S2241-19: the makers shipped `data_wak_unpack.bat` on 2019-10-23; the community doc of 2019-10-31 promised “plain access … any gameplay secrets”; the makers said on 2019-12-09 that they had “hidden away the game files”; the October 2020 rendering trace puts the panels in engine glyph bitmaps. | **New synthesis, no new source.** “Hidden away the game files” cannot mean the archive was protected, because the extractor had shipped seven weeks earlier. The panels are outside the extractor's reach because they are executable content, not because a maker policy hid them. This is an interpretation, and it does not date authorship. |
| F2241-21 | S2241-14, release notes **2019-12-19**: “MODDING: Mods can define new game modes (see mods/nightmare for an example)”; “MODDING: Lua/BUGFIX - fixed a lua sandbox escape exploit”; the same update adds New Game+ and five liquids. | **New.** Two months after opening mods, the makers let mods define full game modes and fixed a Lua sandbox escape. The sandbox is a deliberate boundary around what mod code can reach, and it was already being tested within two months. The text names no protected asset. |
| F2241-22 | S2241-14, release notes **2024-04-30**: “MODDING: Lua - added ModDoesFileExist”; “MODDING: Lua - exposed ModTextFileGetContent and ModTextFileWhoSetContent to all lua scripts”; “MODDING: Lua - added ModImageMakeEditable, ModImageIdFromFilename, ModImageSetPixel, ModImageGetPixel”; “added ModLuaFileGetAppends”. S2241-22 documents the scope: `ModTextFileGetContent` “allows access only to data files and files from enabled mods”, and only `.txt .csv .xml .lua .frag .vert`. | **New.** By April 2024 the public modding API let ordinary Lua scripts test whether a file exists, read text assets, and read/write image pixels. The direction of travel is **more** data access for mods, not less, but the reader is scoped to data files and six text extensions. It still does not expose executable constants, which is where the panels live. |
| F2241-23 | S2241-22: “Noita is using Lua 5.1, and restricts the API usage unless ‘Unsafe mods’ is set to ‘Allowed’”; the safe list excludes `load`, `loadstring`, `require`, `gcinfo`, `collectgarbage`, `io` and `os`; the unsafe list is “everything in the Lua Reference Manual”, plus BitOp and jit. S2241-6 says a mod with `request_no_api_restrictions="1"` “don't work through Steam Workshop”. | **New.** The maker-designed permission boundary is a **safe Lua sandbox** whose omissions are the standard file/OS libraries, with an unsafe mode that cannot be distributed on the Workshop. The boundary protects the player's filesystem and the Workshop, not `data.wak`; the makers later supplied their own text/image readers inside the safe API (F2241-22). |
| F2241-24 | S2241-23, eight further community wiki guides read at their replacement sections: custom environment (`data/biome_impl/biome_map.png`, `data/biome/_biomes_all.xml`), audio (`.bank` files under `data/audio/Desktop/`), custom material (`data/materials.xml`), custom perk (`perk_list`), custom spell (`data/scripts/gun/gun_actions.lua`), image emitters, fog of war, tags. | **New bounded negative.** The documented mod surface is `data/` replacement or Lua append, across biomes, audio, materials, perks, spells, particles and tags. None of the eight guides mentions the Eye Messages, a glyph asset, `data.wak` protection or an engine secret. This is documentation scope, not a search of the archive. |

## Ideas

| ID | Basis | Idea | Prediction and cost |
| --- | --- | --- | --- |
| I2241-1 | F2241-11, F2241-12 | **Probe the restriction flag with a translation-only mod.** The Mod Restrictions page says only a non-translation mod triggers the list, and translation mods are exempt. Run a translation-only mod and look for the panels; then a non-translation mod; then the restriction-lifting patch. | If the panels vanish only in the second arm, the suppression is the generic “modded run” flag, not an Eye-specific check. Predicts nothing about the glyphs, only the gate; about 30 min with the owner's game and no data extraction. **Unrun.** |
| I2241-2 | F2241-3, F2241-19 | **Test the 2019-10-23 “secret ending” against the panels.** The same patch that opened mods added a secret ending and a secret wormy thing. If the panels were that secret, they should be in the October 2019 build; the first community report is 2020-10-31. | A dated-build comparison of 2019-10 against 2020-10 should show **absence** in 2019-10 if the panels are 1.0 content; presence would move the entry date back a year. About 3 h with two dated builds; owner data approval required. **Unrun.** |
| I2241-3 | F2241-7, F2241-20 | **Date the panels from code, not assets.** Since the official docs say `data.wak` holds “all base assets” and the panels are engine bitmaps, an asset-manifest bisect can never date them; a code-section diff between two builds is the only public-build route. | Predicts no `data.wak` entry for the panels in any build and an executable difference at the build where they first appear. About 2 h with two pinned executables; no game launch. **Unrun.** |
| I2241-4 | F2241-4, F2241-16 | **Read the modding agreement as a data-protection text.** The 2020-01-24 agreement is the makers' only legal text about mods and is shipped as `Noita-ModdingAgreement-v100.rtf`. Audit its clauses for reverse engineering, asset redistribution and “secrets”. | If it contains no eye or secret clause, the maker-side “protection” of the panels is not legal either; a clause about assets would be the first maker text that could bear on extraction. About 30 min with the owner's shipped folder; no download. **Unrun.** |
| I2241-5 | F2241-12, F2241-11 | **Use the restriction-lifting patch as an observation route.** The 2025 mod claims to re-enable the eyes; the 2024 patcher can render them as circles. If either works on a clean save, the panels can be observed with mods active and the no-mod condition is a run flag, not a property of the glyph data. | Predicts the glyph stream is byte-identical with and without mods once the flag is lifted; a changed stream would mean the panels are generated per-run under a mod condition. About 1 h with the owner's game; no extraction. **Unrun.** |

## Already covered (no credit)

The following were met again and are **not** counted: Purho's “keep some of the secrets secret … once the
secrets are out” (F2232-37; [DEV_STATEMENTS](../DEV_STATEMENTS.md)); Harjola's “after launch when people have
found some of the game's secrets” (F2235-6); Harjola's “secrets both above and below ground”
(DEV_STATEMENTS); the 2019-12-09 Aalto “hidden away the game files” (F2207-5, F2232-22); the 2019-10-23 mod
support date and secret ending (F2204-42, S2164-18); the 2020-02-24 “Added a Secret reward” (F2210-37,
F2164-19); the Eye/Cauldron mod suppression and run flag (F2211-17, F2232-14); Teikari's 2020 account of the
Baba editor found by modders (F2238-28); the 2019-12-19 Lua documentation locator (DEV_STATEMENTS); and the
`OnCountSecrets` hook and the Progress-menu secret count (F2210-40, F2213-9), which the 2021-03-30 notes repeat
but do not add to.

## Found, not read

- `tools_modding/Noita-ModdingAgreement-v100.rtf` — shipped only with the game; named by S2241-16 and S2241-21,
  text not public, not downloaded.
- `tools_modding/READ_ME_FIRST.txt` — shipped only; named by S2241-8 and S2241-16, text not public.
- `tools_modding/component_documentation.txt` and `lua_api_documentation.txt` — shipped only; the official wiki
  calls them the most up-to-date docs, but no public copy was located.
- The collapsed “load more comments” branch of the 2019-09-21 AMA that contains the devtools question
  (“would the devtools be bundled … I would love to mess with the unused stuff”) — the branch is not expanded in
  the public archive; 2235's API read of all 84 Purho records in 2019-09 recorded no maker answer to it.
- Valve's Steam Workshop Legal Agreement — not maker text and behind the Steam client; out of scope.

## Dated negatives

- No maker statement in the indexed spoken, written or press record (2009–2026) names the Eye panels in a
  modding or datamining context; the Aalto 2019-12-09 file-hiding sentence remains the only one, and it is
  already held.
- No maker text says mods may not read `data.wak`, and no maker text says the panels are protected from
  extraction. The official docs tell players to unpack the whole archive.
- `noitagame.com/modding/` is a two-zip page; `noitagame.com/mods` is 404; the Workshop landing page has no
  maker description; the modding agreement and first-read file are shipped-only.
- The Eye Messages are not mentioned in the official modding repository or in the `noitagame.com` release
  notes' 2019–2025 modding lines; the only official modding-adjacent eye link is the generic restriction list,
  which is community documentation.

## Five-line summary

The makers said in September 2019 that modding would wait for the secrets to be found, then opened experimental modding on 23 October 2019, five weeks later and nearly a year before launch, adding a secret ending in the same patch. Their official documentation from February 2020 tells players to unpack all of `data.wak`, and community documentation from October 2019 says that gives access to any gameplay secrets, so the later “hidden away the game files” remark cannot mean the archive was protected. No maker text in the 2019–2025 modding record names the Eye panels, dates their authorship or gives a discovery route. The only later link is the generic mod-restriction flag that stops the Eyes and Cauldron spawning in a modded run, which a 2025 mod and a 2024 engine patcher claim to lift. No readable text appeared and nothing was tested; the next cheap move is to read the shipped modding agreement and to probe the restriction flag with a translation-only mod.

## Receipts

- `CHECKPOINTS.md` — sampled `date -u` at each stage.
- `QUOTES.tsv` — every quotation above with its source, date and route.
- `ROUTES.tsv` — each URL, HTTP status and byte count actually read.
- Hashes and saved-page sizes are in `MANIFEST.tsv`; bulk saved pages stay under ignored `results/gather_2241_20261202/generated/`
  and are not committed.
