# Gathering step 2153 · Early public Eye scene references

We read nine distinct documents and recorded eight new items about the build archive and the museum record.
The last July snapshot and the October 15 launch snapshot have no intervening August or September entry in this archive.
The launch text documents a buried-eye teleporter in the Snowy Depths, while the sampled scene lists give no explicit Eye Message reference.
The museum chronology describes late additions for players to discover, and the interview page names three participants but supplies no transcript.
No readable Eye text appeared, and the sources yielded no new glyph hypothesis to test.

Lane 1, Tier 1 gathering. All sources below were read on **November 30, 2026 UTC**. The count includes three distinct inventories, four text paths across the sampled builds and two museum documents. Different snapshots of the same text path count once. The [compact receipt](../../results/gather_2153_20261130/RECEIPT.json) pins dates, paths, public URLs and the sampled text objects.

## Sources

| ID | Public source | Reading and scope |
| --- | --- | --- |
| S2153-1 | WUOTE [July 9, 2020 09:41:34 UTC beta inventory][jul09tree] | First listed July build. The 09:41:50 beta resolves to the same tree. The inventory includes the ordinary scene list, Snowy Depths script and translations. |
| S2153-2 | WUOTE [July 27, 2020 10:41:37 UTC fix inventory][jul27tree] | Last listed pre-launch snapshot. It agrees with the first July tree on the two text paths read at both ends of the range, and lacks the later Snowy Depths teleporter paths. |
| S2153-3 | WUOTE [October 15, 2020 16:59:04 UTC retail inventory][oct15tree] | Launch snapshot. It lists the buried-eye files and six separately named cave eye assets. It has no translations directory. Inventory paths and object identifiers were read. |
| S2153-4 | Nolla build data in WUOTE, [July 9][jul09scenes] and [October 15][oct15scenes] `biome/_pixel_scenes.xml` | Both text bodies were read. The July 27 inventory points to the July 9 text object. Both name a mountain background, and neither explicitly names the parallel-world Eye Messages. |
| S2153-5 | Nolla build data in WUOTE, [July 9][jul09snow] and [October 15][oct15snow] `scripts/biomes/snowcave.lua` | Read the named placement and spawn references as text. July 27 points to the July 9 object. The launch script names the buried-eye scene and its teleporter. |
| S2153-6 | Nolla build data in WUOTE, [October 15 outbound teleporter XML][oct15tele] | The entity defines an absolute destination and checks for teleportation liquids. Both July inventories lack this entity path. |
| S2153-7 | Nolla build data in WUOTE, [October 15 secret chamber script][oct15chamber] | The return teleporter is explicitly loaded by the chamber script. Both July inventories lack this script path. |
| S2153-8 | Kultima, Ojanen and Nylund, [*Noita – A Long Journey of a Game Idea*, August 2024][paper], printed pp. 171–179 | The curators' written account describes the seven exhibition phases, what was added around launch, and how the dated entries were assembled. The previously cited source was revisited for these passages. |
| S2153-9 | Finnish Museum of Games, [official creator interview watch page][interview], published December 9, 2021 | Publisher's description was read as text. It identifies the November 21 interview, its interviewer and its three interviewees. The remaining speech was unavailable as text. |

## Information

| ID | Kind and dated finding | Short exact excerpt and source, read November 30, 2026 | Relevance |
| --- | --- | --- | --- |
| F2153-1 | Archive coverage. In the pinned index, July 27 is followed by October 15. The two July 9 rows resolve to one archive tree. | “27 July 2020 – 10:41:37 UTC” and “15 October 2020 – 16:59:04 UTC”. [Pinned locator][index], [July 9 tree][jul09tree], [July 27 tree][jul27tree], [launch tree][oct15tree]. | The selected archive cannot provide an August or September text bracket. The two July 9 entries do not supply independent scene evidence. |
| F2153-2 | Build text. July 9 and October 15 explicitly register the same named background at the same coordinates in the ordinary scene list. July 27 points to the same July XML. None of those XML texts explicitly names a parallel-world Eye panel. | `filename="data/biome_impl/hidden/mountain_text.png" x="700" y="-440"`. [July 9, line 34][jul09scenes], [July 27 tree][jul27tree], [October 15, line 36][oct15scenes]. | The XML establishes a background reference and a position. Its filename supplies no glyph identity or date for the Eye panels. |
| F2153-3 | Build text. By October 15 the Snowy Depths script contains a named buried-eye material scene and an explicit teleporter spawn. Neither literal appears in the July 9 text or the byte-identical July 27 text. | `"data/biome_impl/snowcave/buried_eye.png"` and `"spawn_buried_eye_teleporter"`. [October 15, lines 29 and 612][oct15snow], [July text][jul09snow], [July 27 tree][jul27tree]. | This establishes a bounded change in the recorded scene script. The text itself supplies no Eye Message reference. |
| F2153-4 | Build text and inference. The October 15 outbound entity specifies absolute coordinates and teleportation liquids. The secret chamber script explicitly loads a return entity. The pair of source roles identifies a travel route. | `target.x="3895"`, `material="magic_liquid_teleportation"` and `EntityLoad("data/entities/buildings/teleport_snowcave_buried_eye_return.xml", x, y)`. [October 15 entity, lines 4–10 and 141][oct15tele], [chamber script, line 186][oct15chamber]. | The configuration and return call explain what the named teleporter is for. They do not establish that its scene displays an Eye Message. |
| F2153-5 | Archive coverage. July 9 and July 27 inventory both translation CSVs. The October 15 tree has no `translations/` directory. | `"path": "translations/common.csv"` and `"path": "translations/common_dev.csv"`. [July 9][jul09tree], [July 27][jul27tree], [October 15][oct15tree]. | WUOTE supplies a dated July inventory and no launch-day localization body to follow here. The developer's October 16 restoration note was already logged. |
| F2153-6 | Curators' account, published 2024. The `Enter the Workshop` phase spans 2020–21 and places official release in a period of continued additions, fixes and new things to discover. The next phase describes final patching in 2021. | “things for players to discover”. [Printed p. 174][paper]. | This describes the pace of late development. It assigns no Eye insertion date and names no author of the panels. |
| F2153-7 | Curators' account, published 2024. The seven timelines used over 150 dated entries. The researchers say the developers referred to their own development notes when resolving date disputes, while the researchers lacked repository access. | “over 150 entries” and “development notes on GitHub”. [Printed pp. 174 and 177][paper]. | The written account describes selected events and the basis for dating them. It offers no public link to those developer notes or a complete secret-by-secret chronology. |
| F2153-8 | Museum publisher's description, December 9, 2021. Kultima interviewed Arvi Teikari, Olli Harjola and Antti Tiihonen at the November 21 event. The 1:56:03 recording has a later publication date. | “21.11.2021” and “Arvi Teikaria, Olli Harjolaa ja Antti Tiihosta”. [Official watch page][interview]. | The publisher identifies who is in the recording, which is firmer than the event preview's roster. The description supplies no new developer statement about the Eyes. |

## Ideas

| ID | Origin | Prediction on published glyphs | Rough cost of future check |
| --- | --- | --- | --- |

Zero new ideas. The scene labels, archive gaps and exhibition chronology supply no rule that predicts a feature of the published glyphs. No check was run. The step 2152 reading-list entry about periods 65–82 retains the origin and cost given in [its own report](GATHER_2152.md#ideas).

## Already covered

- Step 2144 dates the public orb-room graphics and missing-number patch notes. Step 2146 covers the older orb-room inscriptions and the tentative numeral and room identification. Step 2150 traces the May–June 2020 art change and April 2021 emitter change. This pass does not use those features to date the Eye Messages. [2144](GATHER_2144.md#information), [2146](GATHER_2146.md#information), [2150](GATHER_2150.md#information)
- The October 15 packed constants and the map's earlier finding about six later-only eye decorations are existing results. The current archive read only observed the six `biome_impl/caves/eye*.png` filenames and found no explicit message reference for them in the selected text. The scene chronology gains no new panel date from those paths. [Research map](../../data/research-map.json), [Eye facts](../EYE_FACTS.md)
- The prior developer register records the October 16 hotfix that restored the CSVs. The museum exhibition dates, some undisclosed secret design history, the 2024 paper's archive description and the curator's February 2022 post were already logged. The new museum facts above concern specific written chronology passages and the official interview description. [Developer statements](../DEV_STATEMENTS.md), [source register](../SOURCES.md), [2150](GATHER_2150.md#already-covered)
- The February 7–9, 2021 public community-document captures and the partial museum translation timed through 23:24 already have separate coverage. The original summit replay and general player discussion were outside this lane's reading. [2152](GATHER_2152.md#information), [museum interview baseline](../OUTSIDE_CRIB_20261116.md)

## Skimmed, locator and blocked routes

| Route | Outcome and count treatment |
| --- | --- |
| [Pinned WUOTE index][index] and [archive manifest directory][inventory-locator] | Read as date and tree locators, uncounted. July 15 is indexed between the July 9 and 27 snapshots. October 16 is the first later listed day. The same-tree second July 9 row and same-object July 27 scene and Snowy Depths texts add no source count. |
| October 15 `scripts/biomes/default.lua` and `scripts/biome_scripts.lua` | Targeted text skim gave no identifying reference. The default script matches the July object in the inventories. These skims are uncounted. |
| [Exhibition wiki page][wiki] | Direct browser text fetch returned 403. The site's public [MediaWiki text endpoint][wikirevision] returned revision 79431. It is a link collection, uncounted. Its gallery points to photographs of the exhibition. No gallery images were opened. |
| [Finnish exhibition page][museum] and [current English exhibition listing][museum-en] | Existing museum overview and its English counterpart. The old English Studio URL linked by the wiki returned 404. The current pages give an overview of development and secrets. The curators' paper supplied the detailed written phases. Overview and English counterpart are uncounted here. |
| [Curator's 2022 post][curator] and its linked [Nolla studio site][nolla] | Previously counted curator account, reread for links. The studio site is an uncounted locator. The written timeline and exhibition pages identify no specific public maker posts about those phases to follow. The paper mentions internal developer notes without giving a public link. |
| [Official interview][interview] and [publisher caption list][captionlist] | The indexed watch route failed, but the public watch HTML returned 200, matched the video ID and exposed zero caption tracks. The public list returned HTTP 200 with an empty body. Exact-title and video-ID searches located wiki pointers and the existing partial translation, with no publisher transcript for the remainder. The watch description counts once as S2153-9. |
| [Current Amara locator][amara] | Returned Amara's generic service page. The archived partial translation remains covered by the existing local note and was not counted again. |

## Not yet visited

- Read the ordinary scene list and any explicitly named text references in [WUOTE's February 3, 2021 beta][feb03], the build named in the February 7 community document. A 20–30 minute text-only pass can compare those references with the October 15 receipt. A missing entry would establish coverage of the selected text only.
- The [exhibition gallery][gallery] holds photographs of the boards, and the complete board wording was unavailable in the written sources used here. The period from 23:24 to 1:56:03 of the museum interview still lacks a verified published transcript.

## Checkpoints

| Stage | UTC and awake time |
| --- | --- |
| Start and baseline | Start 14:40:37.634 UTC, monotonic 1,572,548.752 s. Budget 7,200 awake seconds. Pulled main before reading. Local and remote HEAD both resolved to `9dd6b192de5e67e056087a5d6158faa75fcd3d04` and the ledger was clean before the fold. Checkpoint 14:41:19.975 UTC at 42.341 awake seconds. The only pending file, step 2152, supplied three rows and was removed after verifying the fold. |
| Build history | Stage clock 14:41:19.975 UTC. Read the first July and launch texts, then the last July inventory as the nearest available earlier bracket. Checkpoint 14:43:24.311 UTC at 166.677 awake seconds. |
| Museum | Stage clock 14:43:24.311 UTC. Checkpoint 14:44:53.762 UTC at 256.129 awake seconds. |
| Closeout | Stage clock 14:45:31.201 UTC at 293.568 awake seconds. The twenty-entry shortlist adds I2152-2 for its bounded 18-period check. The provenance map links this report. Temporary source bodies and metadata were deleted from `generated/gather_2153/`. No later input was kept. Documentation and map-check checkpoint 14:48:52.248 UTC at 494.615 awake seconds. |

Reading was limited to the listed archive metadata and relevant text, the museum routes and the existing research record. No source code was executed and no image, game binary, glyph array, frozen or sealed input was opened. No cipher experiment, solver, repair, fitting or Eye measurement ran.

[index]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md
[inventory-locator]: https://api.github.com/repos/WUOTE/noita-builds-data/contents/Builds-data-contents?ref=c9b2e8f532cd8c71408e22fb3695fb2125db2fab
[jul09tree]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/13243f9858b705969decc24ec830b2df3e0cd4ff?recursive=1
[jul27tree]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/0a6af024cc2034d3d2f24563c15ef7c23b634a9a?recursive=1
[oct15tree]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/12897da64470be93671037a97503fec31ea32acd?recursive=1
[jul09scenes]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/biome/_pixel_scenes.xml#L34
[oct15scenes]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome/_pixel_scenes.xml#L36
[jul09snow]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/scripts/biomes/snowcave.lua
[oct15snow]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes/snowcave.lua#L610-L617
[oct15tele]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/entities/buildings/teleport_snowcave_buried_eye.xml#L4-L10
[oct15chamber]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes/snowcave_secret_chamber.lua#L185-L187
[paper]: https://aaltodoc.aalto.fi/server/api/core/bitstreams/57945adc-1ced-476c-8098-a6bae8abedcf/content#page=19
[wiki]: https://noita.wiki.gg/wiki/Noita_-_The_Long_Journey_of_a_Game_Idea
[wikirevision]: https://noita.wiki.gg/api.php?action=parse&oldid=79431&prop=wikitext&format=json&formatversion=2
[museum]: https://www.vapriikki.fi/nayttelyt/noita-peli-idean-pitka-matka/
[museum-en]: https://www.vapriikki.fi/en/the-museum/the-finnish-museum-of-games/temporary-exhibitions/
[curator]: https://aakoosgamelab.com/2022/02/21/2021-a-very-noita-year/
[nolla]: https://nollagames.com/
[interview]: https://www.youtube.com/watch?v=-g7ecK9L7_c
[captionlist]: https://www.youtube.com/api/timedtext?type=list&v=-g7ecK9L7_c
[amara]: https://amara.org/videos/oeoVQnw4NUPd/en/3864866/
[gallery]: https://imgur.com/a/hCLm0Ed
[feb03]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022
