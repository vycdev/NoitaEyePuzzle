# Check of GATHER_2241 (Codex checker, GPT-6, 2026-12-02 12:11:03–12:25:40 UTC)

## Summary

The official patch notes and documentation are reliable for dates and instructions. The note draws stronger conclusions about developer intent than those sources support.
The October 23, 2019 update opened experimental modding and added two secrets. The sources leave open which earlier secrets players had found.
The October 31, 2019 community wiki revision was an outline. Its unpacking instructions are verified by January 2, 2020, and the promise of access to “any gameplay secrets” by June 7, 2020.
The Lua file and image API changes belong to April 8, 2024. The April 30 page repeats the April 8 notes below its own change list.
A public copy of the modding agreement exists. The first readable public Eye report in the earlier record is October 19, 2020, twelve days before the date given in the idea.
The strongest distinct idea is to check the specific October 2019 build for the native Eye implementation against the already confirmed October 2020 baseline.

## Counts

| | In note | Checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 24 | 24 | 8 | 15 | 0 | 0 | 1 | 11 |

| | In note | Checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 5 | 5 | 3 | 1 | 1 | 0 | 0 |

| | Listed | Checked | Problems |
| --- | ---: | ---: | ---: |
| Sources | 23 | 23 | 6 |

## Information items

| # | Item | Verdict | Evidence |
| --- | --- | --- | --- |
| F2241-1 | Harjola on Workshop support | PARTLY | The archived answer is by NollaOlli, September 21, 2019, and expresses interest in Workshop and an expectation of some mod support. “Probably not on day one” is a forecast, whereas the gloss says explicitly no day-one support. [AMA capture][ama] |
| F2241-2 | Purho on a level editor | PARTLY | The September 21 answer is by gummikana. “There probably won't be a proper level editor” is a qualified forecast. His hope that players could make levels with mods does not establish a firm plan or the absence of an internal or shipped tool. [AMA capture][ama] |
| F2241-3 | Experimental modding and new secrets in update #5 | PARTLY · ALREADY KNOWN | The October 23 notes confirm pause-menu modding, the tools folder, the secret ending and the worm secret. The Steam post links existing community mods. The patch was 32 days after the AMA, 29 days after Early Access launched and 358 days before 1.0. No source identifies the secrets meant in the AMA or says the discovery condition went unmet. The earlier museum timeline gives October 11, and an October 12 beta-branch player already describes the tools folder. [Official notes][oct19] · [Steam post][steam-oct] · [Beta account][beta] · [S2164-18](../gather/GATHER_2164.md#sources) · [F2204-42](../gather/GATHER_2204.md#information) |
| F2241-4 | Modding agreement added | PARTLY | “Added modding agreement” appears on January 24, 2020, 31 days before Workshop launch. The shipped-only claim is wrong. The named RTF is publicly viewable in a third-party mod repository. The public copy's identity with the original January build's file is unverified. [Official notes][jan20] · [Public RTF copy][rtf] |
| F2241-5 | Workshop launch and examples | CONFIRMED · ALREADY KNOWN in part | The February 24 post has all six setup steps and the six featured examples. The official change list adds translation mods. The launch date and fan-translation announcement already appear in the Workshop trailer record. [Steam launch][steam-feb] · [Official notes][feb20] · [GATHER_2238, S2238-3 and F2238-6](../gather/GATHER_2238.md) |
| F2241-6 | Workshop landing page lacks maker introduction | CONFIRMED | The public page shows the generic heading and Steam navigation, browsing and item listings. No maker-written introduction or rules were visible on that landing page. [Workshop][workshop] |
| F2241-7 | Official repository and unpacking instructions | PARTLY · ALREADY KNOWN in part | GitHub gives creation at 2020-02-28 10:57:01 UTC and the initial commit one second later. The initial README only says “# noita-modding”. Two later February 28 README edits precede the March 20 wiki import. The history has four commits and the eleven files total 5,023 bytes. The instructions are real, and the repository was created four days after Workshop and 128 days after October 23. The February 28 metadata dates repository creation. The March 20 import dates the checked file body, which earlier gathering had already read. [Repository][repo] · [Commit history][repo-history] · [Initial README][initial] · [Getting started][getting] · [S2150-3](../gather/GATHER_2150.md#sources) · [Developer register](../DEV_STATEMENTS.md) |
| F2241-8 | Mod scope, Workshop tags and whitelist | PARTLY | The Home page and all ten extensions and named tags check out. Publishing also rules out mods requesting unrestricted API access and lists upload exclusions. Tags such as total conversions describe categories and do not establish that all game content is available or unrestricted. [Home][repo-home] · [Publishing mods][publishing] |
| F2241-9 | Official tools page and missing routes | CONFIRMED | The page contains a heading and two named 1.3 MB zip links. The checked /mods path returned 404 and the Wayback availability API returned an empty snapshot object for /modding/. Those checks cover the named endpoints. [Tools page][tools] · [Missing path][mods404] · [Availability API][availability] |
| F2241-10 | Wiki extraction language dated October 2019 | PARTLY · ALREADY KNOWN in part | Current revision 81690 contains the passages. The October 31 creation date is real, but the latest revision that day was still an outline. January 2 revision 6725 has the batch file and hidden-items instructions. June 4 revision 8484 lacks the “any gameplay secrets” promise, which is present by June 7 in revision 8505. Eight days is the gap from the patch to page creation. The wiki dates do not date the tool, independently attested in an October 16 player post. Extraction itself was already recorded. [Current wiki][modwiki] · [2019 capture][early-wiki] · [January revision][jan-wiki] · [June 4 revision][jun4-wiki] · [June 7 revision][jun7-wiki] · [October 16 post][oct-unpack] · [S2150-3](../gather/GATHER_2150.md#sources) |
| F2241-11 | Generic restrictions and proposed motive | PARTLY · ALREADY KNOWN in part | Revision 72922 lists Eye and Cauldron spawning, achievements, creation of bones files and three specific Gods messages. Non-translation mods trigger the restrictions. “Likely” marks the editor's conjecture about motive. The creation date identifies the page and the current text does not date each clause to 2024. The Eye spawn flag and the pairing with the Cauldron predate this note. [Mod Restrictions][restrictions] · [F2211-17](../gather/GATHER_2211.md#information) · [F2232-14 and F2232-19](../gather/GATHER_2232.md) |
| F2241-12 | Mod and patcher advertise Eye options | PARTLY | Steam confirms the March 7, 2025 post and the two secrets in its description. GitHub has the September 7, 2024 commit titled “eyes” and the later README describes the circle option and its dependency. Those sources establish the advertised behavior. They do not independently verify execution or the inferred renderer structure. The same mod's ModWorkshop listing dates to July 2022 and a March 2024 reply already discusses enabling the Eyes. [Workshop item][restrict-mod] · [Patcher README][patcher] · [Commit history][patcher-history] · [Earlier mod discussion][modworkshop] |
| F2241-13 | Unsafe paths and recording flags | CONFIRMED | The April 30 section adds both switches and states that the first opens access to files on the hard drives. It names no Eye or archive protection. [April 30 notes][apr30] |
| F2241-14 | Modding API security fix | CONFIRMED | The April 8 note records the fix and credits Dexter Castor Döpping. The line gives no details about the bug or the files it might have reached. The notes announced basic Lua sandboxing separately in October 2019. [April 8 notes][apr08] · [October 23 notes][oct19] |
| F2241-15 | March 2021 endorsement | PARTLY | The March 30 post praises the modding scene and describes Epilogue as the planned last major update. The claimed first endorsement is too strong. The February 2020 official launch already showcased and promoted community mods, and the 2024 Epilogue 2 followed. [Epilogue announcement][epilogue] · [Workshop launch][steam-feb] · [Epilogue 2 notes][apr08] |
| F2241-16 | Japanese tutorial and uploader notice | CONFIRMED | The May 31, 2025 article names both required files and reproduces the English prompt distinguishing Nolla's modding agreement from Steam's agreement. The current article marks an August 23 addendum. The prompt describes publication visibility and gives no terms of either agreement. [Tutorial][teto] |
| F2241-17 | WAK format and save phrases | PARTLY · ALREADY KNOWN in part | The formats page gives the little-endian virtual file tree and the unpack flag. It describes AES-128-CTR for the encrypted save-file class, alongside other save formats. The folders page calls its other pair the default key and IV phrases. The stats pair and AES scheme had already been verified. Neither page establishes any use or exclusion of the phrases as Eye keys. [File Formats][formats] · [Folders guide][folders] · [Prior save study](../DEVELOPER_PASSPHRASES_20261024.md#confirmed-save-scheme) |
| F2241-18 | Folders guide repeats unpacking and stats strings | CONFIRMED · ALREADY KNOWN | The guide labels the data directory as unpacked WAK files and gives both full stats strings with their truncated forms and roles. It repeats the default pair already given in F2241-17. [Folders guide][folders] · [S2150-3](../gather/GATHER_2150.md#sources) · [Prior save study](../DEVELOPER_PASSPHRASES_20261024.md#confirmed-save-scheme) |
| F2241-19 | Datamining passages in earlier indexed bodies | PARTLY · ALREADY KNOWN | The visible AMA capture has no “data mine”, “unpack” or “files” hits. The result is limited to displayed comments, and the reported lone navigation hit for “data” was not reproduced in the extracted visible text. The Aalto and Baba videos opened by metadata, but anonymous caption fetches returned HTTP 429. Their passages are traceable to earlier caption receipts. The bundled source row supplies no exact list of the material rechecked, so the claimed negative across that set remains only partially reproducible. [AMA capture][ama] · [Aalto programme][aalto] · [F2207-5](../gather/GATHER_2207.md#information) · [F2232-22](../gather/GATHER_2232.md) · [F2238-28](../gather/GATHER_2238.md#information) |
| F2241-20 | Meaning of “hidden away the game files” | NOT A FACT · ALREADY KNOWN for premises | This is an interpretation. S2241-2 points to a folder, S2241-10 covers mod restrictions, and S2241-19 supplies spawn notes. They do not collectively establish the exact batch-file shipping date, the historical wiki wording, the Aalto remark or the binary trace. October 23 to December 9 is 47 days. Already on October 16, a player specifically described diffing unpacked assets. Earlier work confirms engine-resident Eye data in the October 15, 2020 executable. The open unpacking route cannot establish exactly what the speaker meant. [October 16 post][oct-unpack] · [F2211-16–18](../gather/GATHER_2211.md#information) · [F2232-22](../gather/GATHER_2232.md) · [Binary trace](../MECHANISM_SOURCES.md#october-release-the-known-packed-data-is-already-present) |
| F2241-21 | Game modes and Lua sandbox fix | CONFIRMED | The December 19 notes announce new mod-defined modes, a sandbox-escape fix and New Game+. The notes call the five additions magical materials and the official trailer calls them liquids. December 19 is 57 days after October 23. [Snowy release notes][dec19] · [Official trailer][snowy-trailer] |
| F2241-22 | Text, file and image API additions | PARTLY · ALREADY KNOWN in part | All listed APIs appear under April 8, 2024. The April 30 page reproduces that older section below the April 30 notes. The June 24, 2020 entry already introduced the text read/write/query functions for in-memory assets, and April 8 broadened script access to the reader and origin query. The current wiki confirms the six extensions and the scoped data/enabled-mod reads. Earlier work already established the Eye constants' native location. [April 8 notes][apr08] · [April 30 notes][apr30] · [Release index][releases] · [Lua API][lua] · [Binary trace](../MECHANISM_SOURCES.md#october-release-the-known-packed-data-is-already-present) |
| F2241-23 | Restricted Lua and Workshop publishing | PARTLY | The wiki's safe list leaves out the named functions and the standard io and os libraries. It includes BitOp, jit and newproxy in both modes. The maker page says mods with the unrestricted-request attribute do not work through Steam Workshop. That is more specific than a claim about distribution of anything usable with the unsafe setting. [Lua API][lua] · [Publishing mods][publishing] |
| F2241-24 | Eight additional community modding guides | PARTLY · ALREADY KNOWN in part | The cited paths and example tables were found in the accessible guide passages. These show file replacement, Lua append, engine-facing APIs and component settings. The note reduces that range to two techniques. The rendered sections disclosed no explicit Eye Messages asset or WAK protection, and direct access failed for several complete current bodies. Some example paths are already in the build and spell records. [Guide index][guides] · [Environment][environment] · [Audio][audio] · [Materials][materials] · [Perks][perks] · [Spells][spells] · [Image Emitters][emitters] · [Fog of War][fog] · [Tags][tags] · [F2156-32](../gather/GATHER_2156.md#information) · [S2192-6](../gather/GATHER_2192.md#sources) |

## Ideas

| # | Idea | Verdict | Pointer or reason | Promise 1–5 | Sharpest prediction | Cheapest future test and cost |
| --- | --- | --- | --- | ---: | --- | --- |
| I2241-1 | Translation-only differential spawn check | NEW AND SOUND | The run flag and general mod suppression are already recorded. The three-arm comparison specifically isolating translation-only mods was not found in prior work. A spawn difference would establish the behavior under those conditions. Static evidence would still be needed to distinguish shared implementation from identical checks. [F2211-17](../gather/GATHER_2211.md#information) · [Existing native trace](../EYE_SUPPRESSION_COUNTER_TRACE_20261103.md) | 2 | At a known eligible site and fixed panel ID, the published panel appears with translation-only and with the restriction lifted. An otherwise inert normal mod suppresses the panel. This predicts visibility, with no change predicted in glyph values. | Compare the three arms with the same build, seed, route and settings in three fresh runs. Roughly 30–60 minutes with owner authorization and a known eligible seed and site. |
| I2241-2 | Check the October 23, 2019 build | NEW AND SOUND | The specific update #5 anchor predates the earlier August–November 2020 bisect proposal. The 2020 positive baseline is already established. The first readable listing in the record is October 19, 2020. October 31 is the earliest surviving illustrated report with a location, and the possible October 18 sighting remains unresolved. There is no source tying the secret ending to the Eyes. [F2211-1, F2211-3 and F2211-5](../gather/GATHER_2211.md#information) · [I2238-7](../gather/GATHER_2238.md#ideas) · [Retail baseline](../MECHANISM_SOURCES.md#october-release-the-known-packed-data-is-already-present) | 3 | If the published panels were introduced around 1.0, update #5 will lack their native initializer and data. A verified positive would anchor their existence by October 23, 2019. | With the specific authorized executable already available, compare its initializer and renderer landmarks to the verified October 2020 identification. Use a second recognition check before interpreting a missing signature. Roughly 1–3 hours excluding acquisition. |
| I2241-3 | Date the panels by executable comparison | ALREADY TESTED | The recorded October 15 retail comparison matched all nine packed-message initializer paths. The May locator attempt had zero combined signature hits and remained UNKNOWN because the test could miss a differently compiled implementation. The broad method is established. Earlier presence remains open, and dated sightings are another route to a latest-possible date. [Historical executable comparison and May limit](../MECHANISM_SOURCES.md#october-release-the-known-packed-data-is-already-present) · [I2238-7](../gather/GATHER_2238.md#ideas) | — | — | — |
| I2241-4 | Verify the shipped agreement's scope | NEW AND SOUND | The bounded review of a versioned agreement is concrete and was not found in the earlier record. A public copy supplies a candidate source. Silence about Eyes would not establish the absence of general restrictions, and the claim that this is the only applicable legal text is unsupported. [Public RTF copy][rtf] · [Publisher guide][publishing] | 1 | No direct glyph prediction. The document test asks whether the verified shipped version names the Eye panels or only speaks in general terms about the software and mods. | Read the exact version's clauses and compare to an authorized shipped copy if available. Roughly 15–30 minutes, with permission status left outside the document check. |
| I2241-5 | Lift the spawn restriction to observe the panels | DUPLICATE | A February 2021 archived guide already records a spawn-check patch as an observation aid. Existing native traces establish that the gate precedes placement and that ID selects fixed stored data. The specific modern tools' runtime behavior was not verified. A changed rendering could result from rendering or unrelated modifications. It would not by itself establish per-run generation. [F2152-6](../gather/GATHER_2152.md#information) · [Placement trace](../EYE_PLACEMENT_TRACE_20261025.md) · [Counter trace](../EYE_SUPPRESSION_COUNTER_TRACE_20261103.md) | — | — | — |

## Sources spot-check

All 23 listed rows were checked. The six problem rows below have a factual mismatch, an unpinned collection or an access limitation affecting independent replication. Steam's dated news listings contain the actual articles and overlap each other. The companion official release pages duplicate the patch text within those rows. S2241-20 partly repeats S2241-1. No source row consists solely of a search results page. For two Steam item pages and the community wiki guides, the browser's indexed rendering exposed the article or item text while some direct HTTP requests were blocked.

| Source | Independent check |
| --- | --- |
| S2241-1 | Exact Wayback capture returned 200 and 851,729 bytes. The named replies and the question about devtools were present. The collapsed reply branch cannot support a claim about every comment. [AMA capture][ama] |
| S2241-2 | Both the exact official notes and Steam listing carried the expected patch text. Steam also carried the announcement prose. [Official notes][oct19] · [Steam post][steam-oct] |
| S2241-3 | Both routes contained the January update and agreement line. [Official notes][jan20] · [Steam listing][steam-jan] |
| S2241-4 | Both routes opened. The guide and featured list are in the Steam article, while the official page is the change list. [Official notes][feb20] · [Steam launch][steam-feb] |
| S2241-5 | Public rendered Workshop page opened. The generic landing heading and site chrome are present. [Workshop][workshop] |
| S2241-6 | **Problem.** The eleven raw bodies reproduce 5,023 bytes. GitHub HTML metadata and the Atom history show four commits, and the first README lacks the wiki link. The creation and first commit timestamps differ by one second. The anonymous API route returned 403 when checked. [Repository][repo] · [Commit history][repo-history] |
| S2241-7 | The 198-byte page, missing path and empty Wayback availability result reproduced. The zip files were left unopened. [Tools page][tools] · [Availability API][availability] |
| S2241-8 | **Problem.** Current revision 81690 and the 2019 creation date are real. The October 31 revision preserved in the November capture contains an outline, with the quoted instruction and reach claim appearing in later versions. [Current wiki][modwiki] · [2019 capture][early-wiki] · [June 7 revision][jun7-wiki] |
| S2241-9 | Current API body resolves to revision 85144. The earliest revision metadata lists Ryysst at 2020-06-07 19:47:08 UTC. [Data.wak article][wak] · [Revision query][wak-history] |
| S2241-10 | The current API body holds the list and the speculation. Earliest revision metadata is March 25, 2024. The creation revision was blocked and the current wording was checked at revision 72922. [Restrictions body][restrictions] · [Revision query][restrictions-history] |
| S2241-11 | The API body and first timestamp, October 28, 2019, reproduced. The current Caveats section also names both secrets and links both restriction-lifting tools. [Install guide][install] · [Revision query][install-history] |
| S2241-12 | Steam's render displays dextercd, March 7, 2025 at 10:34, the description and public comments. Anonymous direct HTTP returned 429. [Workshop item][restrict-mod] |
| S2241-13 | The raw README and dated commit history opened. GitHub metadata gives the stated creation day. The relevant commits are May 18 and September 7, 2024 UTC, with the README added May 3, 2025. [Patcher][patcher] · [History][patcher-history] |
| S2241-14 | **Problem.** The index and three dated pages opened. The April 30 page embeds the April 8 changes, creating the F2241-22 attribution error. The index is 127,169 HTML bytes. The note and its route receipt give different extracted character counts, 118,087 and 118,198, a difference of 111. [Release index][releases] · [April 8][apr08] · [April 30][apr30] · [January 25][jan25] · [Route receipt](../../results/gather_2241_20261202/ROUTES.tsv) |
| S2241-15 | The specified Steam news listing contains the complete 2021 announcement, with its modding section and March 30 date. [Epilogue announcement][epilogue] |
| S2241-16 | Opened the article directly and located both named documents and the exact uploader notice. The receipt says the gatherer saw a search-rendered article, with no saved HTML. [Tutorial][teto] |
| S2241-17 | Wiki API body opened. The Encrypted and Data.wak format sections support the scoped claims above. [File Formats][formats] |
| S2241-18 | Wiki API body opened. The directory description and save-key text both appeared in the table. [Folders guide][folders] |
| S2241-19 | **Problem.** The current index exposed the requested no-mod and spawn-condition passages, and the API returned the section index. The body and section API calls returned 403. The archive routes yielded no extractable passage or HTTP 429 in this check. [Current Eye Messages page][eye-wiki] · [Archived route][eye-archive] |
| S2241-20 | **Problem.** Opened representative indexed bodies and earlier notes for 2207, 2232, 2235 and 2238. The press kit, itch devlog, AMA and Aalto listing exist. The public Aalto and Baba caption tracks returned 429 after their metadata resolved. The aggregate row cannot establish exactly which other bodies were reread. [Press kit][press] · [Devlog][devlog] · [Aalto listing][aalto] · [Baba talk][baba] · [Earlier routes](../../results/gather_2232_20261201/ROUTES.tsv) · [Earlier caption receipts](../../results/gather_2238_20261202/RECEIPTS.md) |
| S2241-21 | Steam's render shows the 2020 posting date and the public comments naming the RTF and objecting to Nolla's licence clause. Anonymous direct HTTP returned 429. [Font mod][font] |
| S2241-22 | API version 12 text and the relevant safe, unsafe and scoped reader sections were available. [Lua API][lua] |
| S2241-23 | **Problem.** All eight guides exist and rendered relevant article passages. The row omits individual routes and revision identifiers, and several full live bodies could not be opened directly through the wiki or API. This leaves the claimed exhaustive keyword pass and byte counts unreproduced. [Guide index][guides] · [Environment][environment] · [Audio][audio] · [Materials][materials] · [Perks][perks] · [Spells][spells] · [Image Emitters][emitters] · [Fog of War][fog] · [Tags][tags] |

## Padding and counting

The IDs match the physical table counts of 23 sources, 24 information rows and 5 ideas. The note gives no separate headline totals. F2241-18 says the overlap is counted once, but it occupies its own numbered row. There are 23 information rows if that cross-check is treated as part of F2241-17. The stage text's fifteen whole community documentation bodies can be accounted for as seven single-page rows plus the eight guides. The Eye page has a separate keyword-only row.

Six information rows look padded. F2241-6 and F2241-9 mostly record missing prose. F2241-18 repeats F2241-17 and earlier work. F2241-19 combines already-held passages with a negative search. F2241-20 repackages the sources as an interpretation. F2241-24 includes valid documentation examples but uses a broad absence across the guides as its new Eye-relevant item. The 11 ALREADY KNOWN labels include substantive overlaps within compound rows. New evidence in those rows is identified separately.

The gather timestamps span 2 hours and 24 seconds, reaching the 120-minute threshold by 24 seconds and ending within the stated three-hour window. The checkpoints establish elapsed wall time and show drafting and bookkeeping within it. They do not establish 120 minutes of active reading. The date gaps and byte totals above were recomputed from the printed values or source bodies. [Clock receipt](../../results/gather_2241_20261202/CHECKPOINTS.md)

[ama]: https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/
[oct19]: https://noitagame.com/release_notes/20191023/
[steam-oct]: https://store.steampowered.com/news/posts?appids=881100&enddate=1572000000
[beta]: https://www.reddit.com/r/noita/comments/dgzbp8/
[jan20]: https://noitagame.com/release_notes/20200124/
[steam-jan]: https://store.steampowered.com/news/posts?appids=881100&enddate=1580500000
[feb20]: https://noitagame.com/release_notes/20200224/
[steam-feb]: https://store.steampowered.com/news/posts?appids=881100&enddate=1583245925
[dec19]: https://noitagame.com/release_notes/20191219/
[snowy-trailer]: https://www.youtube.com/watch?v=AbOwlheDVh8
[workshop]: https://steamcommunity.com/app/881100/workshop/
[repo]: https://github.com/NollaGames/noita-modding
[repo-history]: https://github.com/NollaGames/noita-modding/commits/master.atom
[initial]: https://raw.githubusercontent.com/NollaGames/noita-modding/aefa190136286588a5ba3e7d6d2be6757c06f03a/README.md
[getting]: https://github.com/NollaGames/noita-modding/blob/7fa7d225d137412d2ab6dc968831776219c12c21/Getting-started.md
[repo-home]: https://github.com/NollaGames/noita-modding/blob/master/Home.md
[publishing]: https://github.com/NollaGames/noita-modding/blob/master/Publishing-mods.md
[tools]: https://noitagame.com/modding/
[mods404]: https://noitagame.com/mods
[availability]: https://archive.org/wayback/available?url=noitagame.com/modding/
[modwiki]: https://noita.wiki.gg/api.php?format=json&action=parse&page=Modding&prop=wikitext
[early-wiki]: https://web.archive.org/web/20191115000651id_/https://noita.gamepedia.com/Modding
[jan-wiki]: https://noita.fandom.com/api.php?action=parse&oldid=6725&format=json&prop=wikitext
[jun4-wiki]: https://noita.fandom.com/api.php?action=parse&oldid=8484&format=json&prop=wikitext
[jun7-wiki]: https://noita.fandom.com/api.php?action=parse&oldid=8505&format=json&prop=wikitext
[oct-unpack]: https://steamcommunity.com/app/881100/discussions/3/1696095260992468418/?ctp=5
[wak]: https://noita.wiki.gg/wiki/Modding:_Data.wak
[wak-history]: https://noita.wiki.gg/api.php?format=json&action=query&prop=revisions&titles=Modding%3A+Data.wak&rvdir=newer&rvlimit=3&rvprop=ids%7Ctimestamp%7Cuser&redirects=1
[restrictions]: https://noita.wiki.gg/api.php?format=json&action=parse&page=Mod+Restrictions&prop=wikitext%7Crevid&redirects=1
[restrictions-history]: https://noita.wiki.gg/api.php?format=json&action=query&prop=revisions&titles=Mod+Restrictions&rvdir=newer&rvlimit=3&rvprop=ids%7Ctimestamp%7Cuser&redirects=1
[install]: https://noita.wiki.gg/wiki/How_to_install_mods
[install-history]: https://noita.wiki.gg/api.php?format=json&action=query&prop=revisions&titles=How+to+install+mods&rvdir=newer&rvlimit=3&rvprop=ids%7Ctimestamp%7Cuser&redirects=1
[restrict-mod]: https://steamcommunity.com/sharedfiles/filedetails/?id=3440115864
[patcher]: https://github.com/NathanSnail/noita_engine_patcher
[patcher-history]: https://github.com/NathanSnail/noita_engine_patcher/commits/main/
[modworkshop]: https://modworkshop.net/mod/38530/post/241384?page=1
[releases]: https://noitagame.com/release_notes/
[apr08]: https://noitagame.com/release_notes/20240408/
[apr30]: https://noitagame.com/release_notes/20240430/
[jan25]: https://noitagame.com/release_notes/20250125/
[epilogue]: https://store.steampowered.com/news/posts?appids=881100&enddate=1618510196
[teto]: https://tamakoma.com/blog/noita-mod-angry-teto/
[formats]: https://noita.wiki.gg/wiki/Technical:_File_Formats
[folders]: https://noita.wiki.gg/wiki/Guide:_Noita_folders
[eye-wiki]: https://noita.wiki.gg/wiki/Eye_Messages
[eye-archive]: https://web.archive.org/web/20260901204837/https://noita.wiki.gg/wiki/Eye_Messages
[aalto]: https://gamesnow.aalto.fi/lectures-2021-2022/past-lectures/
[baba]: https://www.youtube.com/watch?v=v7ICYHL5MD4
[press]: https://noitagame.com/press/index.html
[devlog]: https://nollagames.itch.io/noita/devlog
[font]: https://steamcommunity.com/sharedfiles/filedetails/?id=2098567286
[rtf]: https://github.com/Kribylet/noita_ALIEN/blob/master/Noita-ModdingAgreement-v100.rtf
[lua]: https://noita.wiki.gg/wiki/Modding:_Lua_API
[guides]: https://noita.wiki.gg/wiki/Category:Modding
[environment]: https://noita.wiki.gg/wiki/Modding:_Making_a_custom_environment
[audio]: https://noita.wiki.gg/wiki/Modding:_Audio
[materials]: https://noita.wiki.gg/wiki/Modding:_Making_a_custom_material
[perks]: https://noita.wiki.gg/wiki/Modding:_Making_a_custom_perk
[spells]: https://noita.wiki.gg/wiki/Modding:_Making_a_custom_spell
[emitters]: https://noita.wiki.gg/wiki/Modding:_Image_Emitters
[fog]: https://noita.wiki.gg/wiki/Modding:_Fog_of_War
[tags]: https://noita.wiki.gg/wiki/Modding:_Tags_System

CHECK_SUMMARY step=2241 info=24 confirmed=8 partly=15 wrong=0 unreachable=0 notfact=1 known=11 ideas=5 new_sound=3 duplicate=1 tested=1 contradicted=0 vague=0 best_promise=3 padded=6
