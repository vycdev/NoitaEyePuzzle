# Check of GATHER_2156 (Codex checker, GPT-6, 2026-12-02 15:30:55–15:45:05 UTC)

## Summary

The note is generally reliable. I confirmed 35 of its 36 information rows and opened the bodies for all 51 source rows.
The pinned WUOTE index and tree listing reconcile to 239 manifest entries, 230 available directories and 174 distinct root trees.
The build text distinguishes the cave decoration, the Evil Eye pickup and the five book-triggering eyespots. The prior October 15, 2020 native trace still sets the earliest confirmed Eye-panel build.
The October 19 preview is credited to FurySquared. Its description places the session before 1.0, with the exact build still unidentified.
The June 23 Cauldron video appeared 105 days after the reported March 10 find, beyond the note’s three-month window.
The Helsinki records place Harjola in the autumn 2014 course. September 25 follows from the timetable and lecture number.
The note proposes zero new glyph ideas.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 36 | 36 | 35 | 1 | 0 | 0 | 0 | 7 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 51 | 51 | 2 |

## Information items

I searched the named repository files and earlier gathering notes for distinctive terms and checked prior coverage against the pre-2156 record. **ALREADY KNOWN** marks a substantive overlap, including rows that add new dates or source details. Archive-wide continuity and literal-search claims use the retained TSVs for scope. I independently joined the full index to the root listing, checked selected snapshot metadata and opened the relevant XML and Lua bodies.

| # | item (short) | verdict | Evidence |
| --- | --- | --- | --- |
| F2156-1 | Archive inventory and dates | CONFIRMED | I counted 239 index rows, joined every dated row to the root listing and reproduced the receipt. The API gives 230 directory entries with 174 distinct tree IDs, leaving nine unmatched index entries dated February 27–March 6, 2023. The last matching row is manifest `654912509375559664` at 17:11:48 UTC on April 23, 2021. [Index][index] · [Roots][roots] · [Dated join][inventory-receipt] |
| F2156-2 | Stable cave background object | CONFIRMED · ALREADY KNOWN in part | September 24, 2019 Forest XML names the background. The first, last and seven intervening or same-timestamp inventory checks each show `dabbae3d3e0b556dfe0fc63ce4250f004548e2b5` once, under that path. The path receipt records first and last with no change or identical object under another path. The background’s native placement role and matching May and October dependency were already recorded. [First tree][first] · [Forest][first-forest] · [Last tree][last] · [Path events][path-receipt] · [Placement trace](../EYE_PLACEMENT_TRACE_20261025.md#seeded-cell-search-and-luaxml-contribution) · [Research map](../../data/research-map.json#L3825) |
| F2156-3 | Six launch cave decorations | CONFIRMED · ALREADY KNOWN in part | The July 27 tree lacks the six paths. The launch and April 23 trees agree on all six IDs and the event receipt lists no intermediate changes. Both launch XML files put plain `eye.png` in a `CaveStructure` with `count_max="3"`. The scoped literal receipt logs no numbered references. GATHER_2153 already lists the six launch filenames and the absence of an explicit message reference in its selected text. [July 27 tree][july-tree] · [Launch tree][retail] · [Forest][forest] · [Hills 2][hills] · [Path events][path-receipt] · [Literal receipt][literal-receipt] · [GATHER_2153](../gather/GATHER_2153.md#already-covered) |
| F2156-4 | February beta scene lists and pillar | CONFIRMED | The three February 3 bodies have no explicit Eye Message panel entry. The ordinary list names the pillar, `evil_eye.xml` and adjacent-parallel-world music-machine copies. The January 21 and February 3 tree metadata agree on the two pillar IDs, and both differ in the February 18 tree. [Ordinary][febscene] · [Laboratory][feblab] · [New Game+][febplus] · [January list][jan21scene] · [February 18 tree][feb18-tree] · [Path events][path-receipt] |
| F2156-5 | Literal-reference scope and map | CONFIRMED · ALREADY KNOWN in part | I recounted the match receipt. Its 146 background rows cover 76 distinct XML paths, with zero Lua or scene-list matches, and the two plain-decoration rows are Forest and Hills 2. Both references are present in the February 3 XMLs. Selector line 46 gives `BIOME_MAP="data/biome_impl/biome_map.png"`. The archive receipt defines the 3,430-object search and reports zero panel-name hits. Prior work documents the October native trace and a narrower scene-list nonfinding. [Selector][febmagic] · [Literal receipt][literal-receipt] · [Search scope][archive-receipt] · [GATHER_2153 F2153-2](../gather/GATHER_2153.md#information) · [Placement trace](../EYE_PLACEMENT_TRACE_20261025.md) |
| F2156-6 | Moved MJK forum and secret board | CONFIRMED | The December 26 capture shows the Secret Levels Discussion child board and five journey boards. MJK’s signed January 27, 2008 notice gives the replacement address and makes the old forum “read only”. [Moved forum][smf] · [Move announcement][move] |
| F2156-7 | Level 58 removal and conversion | CONFIRMED | At 17:50:18 as displayed, moderator Bubba’s reply 32 says to remove the indicated numbers first and then use a tutorial conversion. Daisy-croatia replies “thanks, got it” at 22:25:57 that evening. [Levels 51–60][levels51] |
| F2156-8 | Level 66 column lengths | CONFIRMED | Reply 50 at 21:34:18 on December 18, 2008 says the answer is a number and directs attention to relationships between column lengths. [Levels 61–70][levels61] |
| F2156-9 | Relayed August Cauldron caution | CONFIRMED | Carver’s opening dated entry records DunkOrSlam asking the authors over Twitter DM on August 27, 2021. It quotes the caution and explicitly leaves the respondent’s identity unknown. This verifies Carver’s report of the exchange. [Carver’s document][cauldronorigin] |
| F2156-10 | FuryForged’s Cauldron video | PARTLY | The description calls it unsolved and links the day-of-year table of Cauldron contents. The publication timestamp, 09:00:02 at UTC−07, converts to June 23 at 16:00:02 UTC. The relevance column says “within three months of discovery”. June 23 is 105 days after the March 10 find reported by a player on March 11, or three months and 13 days later. Wayback returned 429 on this supplementary thread, and the public comment API supplied the dated reply. The first finder and exact discovery date remain open. [Video description][cauldronvideo] · [March 11 comment API][march11-comment] · [GATHER_2146 F2146-16](../gather/GATHER_2146.md#information) |
| F2156-11 | Harjola’s AMA replies | CONFIRMED | The archive binds both handles to NollaOlli and shows 18:23:55 and 19:20:04 UTC on September 21. He says there are “probably some secrets both above and below ground” and gives a spoiler-limited answer about the protagonist and story. [Surface reply][amasurface] · [Story reply][amastory] |
| F2156-12 | Teikari’s handcrafted encounters | CONFIRMED | Hempuli’s 19:24:43 UTC reply says puzzle-like handcrafted bits exist and he would like to add more during Early Access. The 18:42:03 UTC reply names a fire-mage’s laboratory. [Puzzle reply][amapuzzles] · [Encounter reply][amalab] |
| F2156-13 | Pre-release hidden exploration | CONFIRMED | Bell links the find to Sarah Northway, mentions a hidden feature she reported broken, quotes Harjola on digging “for like two hours”, and quotes Purho refusing hints. The article separately describes the Baba tribute. [Bell’s interview][rps] |
| F2156-14 | Social post and blog timestamps | CONFIRMED · ALREADY KNOWN in part | The archived tweet has NollaGames, status ID `1178016734843936768`, the full binary line and epoch `1569696050` (18:40:50 UTC). The live blog body gives the same line, and its public read API gives GMT 18:43:53. The January archive marks the same clock reading with `-04:00`, yielding 22:43:53 UTC, a four-hour metadata discrepancy. The official blog, UTC timestamp and BACKGROUND reading were already in the ledger. [Tweet][twitter-background] · [Live blog][backgroundblog] · [Read API][blog-read] · [January capture][oldbackground] · [Developer ledger](../DEV_STATEMENTS.md#harjolapurho-source-continuation--october-10-2026) |
| F2156-15 | September 25 distant surprises | CONFIRMED | Manifest `2320651155710549771` is indexed at 17:40:11 UTC. Its first patch text says “Two surprises to find in far corners of the world” and separately announces a secret tablet use. The earlier nearby archived release-note files are blank. [Shipped note][sep25] · [Release-note index][acid] |
| F2156-16 | March 9 and 10 beta wording | CONFIRMED | The three March 9 manifest note files compare byte-for-byte identical and include the fix for an unnamed secret feature. The index puts the next entry at March 10 18:45:30 UTC and its new block begins with the redacted spell. Neither passage identifies the Cauldron. [March 9][mar09] · [March 10][mar10] · [Release-note index][acid] |
| F2156-17 | Teikari’s insertion-date caveat | CONFIRMED · ALREADY KNOWN in part | In post `537966622`, Teikari explicitly vacillates between Epilogue and 1.0, recalls four informal major-secret contributions and disclaims knowing exactly when the Eyes were added. The post and its authorship and knowledge limits were already in the ledger. The pre-2156 entry did not log this specific dating caveat. [Forum post][hemp-date] · [Developer ledger](../DEV_STATEMENTS.md#developers-own-written-posts) |
| F2156-18 | Level 5 moving background object | CONFIRMED | Administrator Mikko’s reply 3, March 22 at 18:42:41 as displayed, says something is moving on the background and points to the main-menu tutorial. [Levels 1–10][levels1] |
| F2156-19 | Baba Is You patch HX | CONFIRMED | The post metadata gives August 7, 2019 at 18:40:48 UTC. Its level adjustments say a misleading section was blocked off in A Way Out? and Another Way, with misleading words covered in Hidden Path. [Patch HX][baba] |
| F2156-20 | Launch and Epilogue secrets text | CONFIRMED | The launch text says “New secrets..”. Epilogue has a redacted secrets block and lists Paha Silmä among its items. The pickup XML is present in the January 13 archive, before the public Epilogue notes. [Launch][oct15release] · [Epilogue][epiloguenotes] · [January 13 item][jan13-pickup] · [Path events][path-receipt] |
| F2156-21 | Evil Eye platform and creature effects | CONFIRMED | The January 19 ordinary list adds `platform_wide.xml` placements relative to January 13. February pickup XML points to the state callback. Its body finds platforms within 200 units, enables tagged components and adds a collision child when enabled. The creature check looks for a `LightComponent` tagged `magic_eye_check`. [January list][jan19scene] · [Pickup XML][febelexml] · [State script][eyestate] · [Platform XML][febplatform] · [Creature check][ethereal] |
| F2156-22 | Dark moon and altar scene changes | CONFIRMED | The New Game+ diff adds `moon_dark.xml`, two essence altars and two essence eaters. Against March 10, the March 12 ordinary file adds east and west copies of both altars and both eaters, and changes main-world eater heights by −15 each. The diffs contain no Cauldron entry. [February New Game+][febplus] · [March 10 New Game+][mar10ng] · [March 10 ordinary][march10-ordinary] · [March 12 ordinary][mar12scene] |
| F2156-23 | Five eyespots and book trigger | CONFIRMED | Five fixed entries name entities a–e at the February 22 20:29:47 UTC manifest. The archive comparison brackets the eyespot files between February 18 and 22. Entity a gives `book_s_a` and the check loads the stored book filename when both `player_unit` and `tripping_extreme` are found nearby, then removes the spot. [Scene list][feb22scene] · [Entity a][feb22spot] · [Trigger][spotcheck] · [Comparator receipt][comparators] |
| F2156-24 | GOG builds and preview witnesses | CONFIRMED | The named Windows Master versions are adjacent in GOGDB’s table. The YouTube description says the session used a press version the day before 1.0. Frech’s October 14 article says he used the release build and had played for a few hours. Neither gives a build ID or documents Eye panels. The information row calls the uploader a creator. The named attribution in S2156-34 needs correction. [GOGDB][gogbuilds] · [Press description][press-preview] · [Preview article][press-review] |
| F2156-25 | Blue Baba Is You markers | CONFIRMED | In the April 22 reply Teikari says both blue markers use the default colour for object levels. [Forum reply][baba-markers] |
| F2156-26 | Liquid Cave scene pool | CONFIRMED | The July 27 tree has zero matching panel files and the launch tree has nine, one material plus eight numbered backgrounds. The callback table is byte-identical across the five listed Lua revisions. The biome XML uses `background_cave_04_alt.png` and names the Lua file. [July tree][july-tree] · [Launch tree][retail] · [Lua][liquid-lua] · [Biome XML][liquid-xml] · [Comparator receipt][comparators] |
| F2156-27 | Ten snow-castle path moves | CONFIRMED | I matched ten flat `snowcastle_paneling_*` entries in the first tree to ten entries under `snowcastle/` in the January 22 tree, all with the same IDs. The moved `paneling_03.png` ID is `11424d3b286386487b1d4b4d81d61908b3c1e20c`. January’s XML comment shows the new form and the publisher reports reorganizing the biome implementation directory. [January 22 tree][jan22-tree] · [Scene list][jan22scene] · [Release notes][jan24notes] · [Comparator receipt][comparators] |
| F2156-28 | Itch versions and launch timestamps | CONFIRMED | The two posts give “along with other surprises”, version 39 at July 15 11:04 UTC and version 40 at October 15 16:48 UTC. The indexed WUOTE build is 16:59:04 UTC. The displayed clock minutes differ by 11, with the Itch time given only to the minute. [Announcement][itchannounce] · [Launch][itchlaunch] · [WUOTE index][index] |
| F2156-29 | Purho on terrain and the bottom | CONFIRMED | The interview metadata gives April 5, 2019 at 14:33 UTC. Purho describes fixed biome progression with terrain pieces selected randomly and declines to say what is at the bottom. [Loginova interview][loginova] |
| F2156-30 | Snowy Depths puzzle rooms | CONFIRMED | The script registers `load_puzzle_capsule` and `load_puzzle_capsule_b` and dispatches to separate randomized scene tables. The January 24 update names new puzzle rooms in Temple of the Art and Snowy Depths. [Snowy Depths Lua][jan22snow] · [January 24 notes][jan24notes] |
| F2156-31 | Harjola’s 2014 lecture date | CONFIRMED · ALREADY KNOWN in part | The blog lists Harjola and Vuorinen under lecture IV and the department lists Thursdays 16:00–18:00 in B123, September 4 through October 16. The first four scheduled Thursdays are September 4, 11, 18 and 25. September 25 is a calendar inference. Honkala profiles Harjola before Vuorinen and mentions September 2014 elsewhere, despite the displayed January 20, 2014 date. The earlier gathering notes already record the lecture account. [Organizer][helsinki-blog] · [Timetable][helsinki-plan] · [Honkala][helsinki] · [GATHER_2144 F2144-6](../gather/GATHER_2144.md#information) |
| F2156-32 | Different streamer map and biome list | CONFIRMED | The 18:51:20 UTC AMA reply says the streamer build ends after four areas and lacks several side areas. The 15:00:50 UTC September 24 index has an untagged ordinary row and a row labelled streamers. Their map blob IDs begin `d44594ec` and `e8ee2439` respectively. The bridge entry occurs only in the ordinary XML of this pair. [AMA reply][amastreamer] · [Index][index] · [Ordinary XML][first-biomes] · [Streamer XML][streamer-biomes] · [Path events][path-receipt] |
| F2156-33 | March 17 Cauldron witness and date discussion | CONFIRMED · ALREADY KNOWN in part | The archived post and comment metadata convert to 14:19:34 and 20:20:33 UTC respectively. The poster says they found it on an NG+ orb hunt. The commenter links Void Liquid to the day of the month. The June capture says the contents vary with the date and are Void Liquid or nothing. The thread and date-dependent contents were already recorded, with the timestamps and specific comment adding detail. [March 17 capture][mar17] · [June wiki capture][june08] · [GATHER_2146 S2146-43 and S2146-46](../gather/GATHER_2146.md#sources) |
| F2156-34 | Modded progress and achievements | CONFIRMED | The November 29 forum reply quotes the question about in-game progress and says mods prevent Steam achievements. Its broad wording is in that context. The prior native trace separately records the mod-used early return. [Forum post][novmods] · [Placement trace](../EYE_PLACEMENT_TRACE_20261025.md#seeded-cell-search-and-luaxml-contribution) |
| F2156-35 | Holiday surprises and stream event | CONFIRMED | Teikari’s December 23 reply says there will be surprises over the next few days after discussing a beta material-reaction bug. The December 21 note names the Holiday Mood stream event. The sources give no connection between those two statements. [Holiday reply][holiday] · [December 21 notes][dec21] |
| F2156-36 | December secret-hunting support | CONFIRMED | December 17 adds audio on triggering an unnamed new secret. The next beta entry in the index, dated December 21, announces unnamed items to ease secret searches and retains the earlier block below it. [December 17 notes][dec17] · [December 21 notes][dec21] · [Manifest index][acid] |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | ---: | --- | --- |
| — | — | — | The Ideas table has no entries. I2146-2 and I2154-2 are explicit references to earlier ideas. The three follow-up routes seek public provenance and provide no predictions about the published glyphs. | — | — | — |

## Sources spot-check

I opened every listed source group, S2156-1 through S2156-51. For GitHub file links I retrieved the body at the pinned commit. I accessed the Helsinki timetable through the web reader after direct HTTPS timed out. Every row leads to an existing body that could plausibly have been read. There are zero search-result-only rows and zero duplicate rows. S2156-22 expressly groups two versions of the launch announcement as one source. The March and December release-note pairs share older sections in cumulative files and each has a distinct current block.

| # | Body checked |
| --- | --- |
| S2156-1 | The pinned manifest index and public API build directory tree reconcile to the retained join. [Index][index] · [Tree API][roots] |
| S2156-2 | Forest XML, the cave-eye structure and maximum of three. [Forest][forest] |
| S2156-3 | Hills 2 XML, the same decoration, count and cave background. [Hills 2][hills] |
| S2156-4 | Ordinary scene list, Snowy Ruins pillar, pickup and the comment about directly adjacent parallel worlds. [Ordinary scenes][febscene] |
| S2156-5 | Mountain lake splice and laboratory range buffered scene. [Laboratory scenes][feblab] |
| S2156-6 | Seven spliced scene files, twelve backgrounds, commented snow-castle example and empty active buffered list. [New Game+ scenes][febplus] |
| S2156-7 | Archived forum index, secret child board and five journey boards. [Forum index][smf] |
| S2156-8 | Replies 32, 33 and 37 give the level 58 hint, confirmation and unusual level 56 format. [Levels 51–60][levels51] |
| S2156-9 | Replies 48 and 50 give the first-three-column suggestion and numeric-answer hint. [Levels 61–70][levels61] |
| S2156-10 | Text export gives the relayed August caution and the Acceleratium account without naming the original finder. [Carver’s document][cauldronorigin] |
| S2156-11 | The watch-page metadata includes the complete Cauldron description and day-of-year link. [FuryForged video][cauldronvideo] |
| S2156-12 | Archived main post and dated developer replies under the declared handles. [AMA][ama] |
| S2156-13 | Bell’s named interview contains the tribute, tester account and digging exchange. [Interview][rps] |
| S2156-14 | Twitter capture includes status, timestamp and binary line in the original post body. [Capture][twitter-background] |
| S2156-15 | **Counting detail.** The complete body has five `BUGFIX`-labelled lines. The first gives a loading workaround, so there are four other fixes plus that workaround. Both the surprises and tablet entry are present. [Shipped notes][sep25] |
| S2156-16 | All three March 9 bodies compare equal. The nonfunctional-secret line is present. [Beta notes][mar09] · [Index][acid] |
| S2156-17 | March 10 block has the redacted spell, jungle statue, Tannerkivi and potion changes. The March 9 content follows. [Beta notes][mar10] |
| S2156-18 | February 23 post contains the informal arrangement, uncertain dating and earlier authorship claims. [Forum post][hemp-date] |
| S2156-19 | Old-forum archive preserves the signed announcement, date, new address and read-only notice. [Move announcement][move] |
| S2156-20 | Opening hints rule, Mikko’s level 5 reply and the instruction to keep letters in order. [Levels 1–10][levels1] |
| S2156-21 | Patch HX shows the two blocked areas and the Hidden Path word covers. [Itch patch][baba] |
| S2156-22 | Publisher copy and official release notes both carry the new-secrets announcement. The publisher page supplies the version and minute. [Official notes][oct15release] · [Itch launch][itchlaunch] |
| S2156-23 | Redacted secrets block and named Evil Eye item appear in separate sections. [Epilogue notes][epiloguenotes] |
| S2156-24 | Pinned January, February and last XML bodies show the availability, callbacks and light tag. The last change in the path receipt is February 10, and the final body adds `_enabled="0"` to the beam-child sprite relative to February 3. [February XML][febelexml] · [Last XML][last-pickup] · [Path events][path-receipt] |
| S2156-25 | January 19 and February 3 copies compare byte-identical. The callback switches tagged platform components and creates or removes children. [January script][eyestate] · [February script][feb-state] |
| S2156-26 | Platform has a disabled tagged emitter and a disabling script reference. The scene list instantiates it. [Platform][febplatform] · [Scene list][febscene] |
| S2156-27 | Nearby light-tag check changes creature components and loads a blue poof effect. [Creature script][ethereal] |
| S2156-28 | New Game+ list adds the dark moon, two altar scenes and two eaters. [March 10 New Game+][mar10ng] |
| S2156-29 | March 12 ordinary list diff adds the parallel copies and adjusts the eater Y coordinates. [March 10 ordinary][march10-ordinary] · [March 12 ordinary][mar12scene] |
| S2156-30 | Scene list has five fixed entries with five distinct eyespot entity paths. [February 22 ordinary][feb22scene] |
| S2156-31 | Entity a has the particle emitter, callbacks and `book_s_a`. Entity e holds `book_s_e`. [Entity a][feb22spot] · [Entity e][feb22-e] |
| S2156-32 | Lua finds the two tags, resolves the book path and removes the spot. [Book trigger][spotcheck] |
| S2156-33 | GOGDB catalogue gives the adjacent 2020 Windows Master rows and their dates and versions. [Build history][gogbuilds] |
| S2156-34 | **Wrong attribution.** The watch page and YouTube oEmbed identify the uploader as FurySquared. The description confirms the press-session timing and Twitch integration. [Video][press-preview] · [YouTube metadata][press-oembed] |
| S2156-35 | Frech’s dated byline and article text give the release-build preview and the few hours played. [DualShockers][press-review] |
| S2156-36 | Teikari answers the marker question and discusses same-layer screens and the shortcut hotfix. [Forum reply][baba-markers] |
| S2156-37 | Lua registers the panel callback and pairs a common material with eight numbered backgrounds and an empty background entry. [Liquid Cave Lua][liquid-lua] |
| S2156-38 | Biome XML specifies the Lua path, alternate 04 background and `background_use_neighbor="0"`. [Liquid Cave XML][liquid-xml] |
| S2156-39 | Scene list changes the terrain path conventions and the comment gives the new paneling location. [January 22 scenes][jan22scene] |
| S2156-40 | Publisher announcement has the undefined surprises and the tagged version 39 time. [September 22 announcement][itchannounce] |
| S2156-41 | Interview describes the stable outline, randomly chosen pieces and Purho’s spoiler refusal. [Interview][loginova] |
| S2156-42 | Update 9 announces the puzzle rooms and directory reorganization. [January 24 update][jan24notes] |
| S2156-43 | Two registrations and separate weighted scene tables, each with a blank placement entry. [Snowy Depths Lua][jan22snow] |
| S2156-44 | August 26 blog lists lectures I–VII, the pair in IV and a note about posting recordings. Section IV has no recording link. [Course blog][helsinki-blog] |
| S2156-45 | Full university timetable, lines 97–100, gives course 582523, Olli Sinerma, dates, Thursday hours and room. [Department schedule][helsinki-plan] |
| S2156-46 | March 22 archive preserves the March 17 NG+ report, identification, earlier-thread link and date speculation. [Reddit capture][mar17] |
| S2156-47 | Historical wiki revision 19611 describes the room and stone tablet, modded reload and date-dependent contents. [Wiki capture][june08] |
| S2156-48 | November 29 progress question and Steam-achievement restriction in the dated forum post. [Forum reply][novmods] |
| S2156-49 | December 23 forum post names a beta material-reaction bug and alludes to later holiday surprises. [Forum reply][holiday] |
| S2156-50 | December 17 release file has the guiding alchemy reaction and secret-trigger audio. [Beta notes][dec17] |
| S2156-51 | December 21 release file has the items, side area, enemies and stream event, with December 17’s block retained. [Beta notes][dec21] |

## Padding and counting

The declared counts match the numbered rows exactly. I count one padded information row, F2156-5. Its corpus coverage and map selector are checkable details, but its standalone relevance mainly repeats F2156-2 through F2156-4 and the older native finding while counting a scoped literal nonfinding as further information. The scene contents, item mechanics and dated public statements each contribute distinct facts.

The reported awake-time calculation also checks out. The two monotonic values differ by 4,349.269 seconds (72 minutes 29.269 seconds). Subtracting the stated 675 seconds of overhead yields 3,674.269 seconds (61 minutes 14.269 seconds). This verifies the arithmetic using the reported overhead.

[archive-receipt]: ../../results/gather_2156_20261130/ARCHIVE.md
[inventory-receipt]: ../../results/gather_2156_20261130/BUILD_INVENTORIES.tsv
[path-receipt]: ../../results/gather_2156_20261130/PATH_EVENTS.tsv
[literal-receipt]: ../../results/gather_2156_20261130/LITERAL_REFERENCES.tsv
[comparators]: ../../results/gather_2156_20261130/COMPARATOR_PATHS.tsv
[july-tree]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/0a6af024cc2034d3d2f24563c15ef7c23b634a9a?recursive=1
[feb18-tree]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/510c8d4a41f1c38d0fdd21deb7cffdc06068adee?recursive=1
[jan22-tree]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/657f951629668109ca73853aa00d8f44e4ddbe97?recursive=1
[blog-read]: https://devlog.noitagame.com/api/read?id=188006360798
[press-oembed]: https://www.youtube.com/oembed?url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3DC7_Rmg8OvUs&format=json
[jan13-pickup]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/734915989539451582/entities/items/pickup/evil_eye.xml
[last-pickup]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/654912509375559664/entities/items/pickup/evil_eye.xml
[feb-state]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022/scripts/items/evil_eye_state.lua
[march10-ordinary]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/3312316990929522692/biome/_pixel_scenes.xml
[feb22-e]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/220293001107118426/entities/buildings/eyespot_e.xml
[index]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md
[roots]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/84d2c33ac01fdf768b886779748f94e6fe589f98
[first]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/b3ebcbb6b768fcf54a54010cf9919d99d8705bfc?recursive=1
[first-forest]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/biome/forest.xml#L1-L7
[last]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/568372baed14ca8e4a7447c4866f4efae9c7b484?recursive=1
[retail]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/12897da64470be93671037a97503fec31ea32acd?recursive=1
[forest]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome/forest.xml#L89-L101
[hills]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome/hills2.xml#L87-L99
[jan21scene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/9193772350277839333/biome/_pixel_scenes.xml#L123
[febscene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022/biome/_pixel_scenes.xml#L123-L158
[feblab]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022/biome/_pixel_scenes_laboratory.xml
[febplus]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022/biome/_pixel_scenes_newgame_plus.xml
[febmagic]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022/magic_numbers.xml#L46
[smf]: https://web.archive.org/web/20081226050707id_/http://www.mjkgames.com/smf/index.php?action=forum
[levels51]: https://web.archive.org/web/20081226074509id_/http://www.mjkgames.com:80/smf/index.php?topic=25.msg2213;topicseen
[levels61]: https://web.archive.org/web/20081226074514id_/http://www.mjkgames.com:80/smf/index.php?topic=26.msg2212;topicseen
[cauldronorigin]: https://docs.google.com/document/d/1a6Li2ENd-2fKyJ8TBe4X8X89Py9aSTBO_4Oal_wm6A8/export?format=txt
[cauldronvideo]: https://www.youtube.com/watch?v=1yvFbiBRssA
[ama]: https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/
[amasurface]: https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/#f0za4dw
[amastory]: https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/#f0zeqck
[amapuzzles]: https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/#f0zf472
[amalab]: https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/#f0zbn80
[amastreamer]: https://web.archive.org/web/20200314091552id_/https://www.reddit.com/r/Games/comments/d7cqjz/we_are_nolla_games_the_team_behind_the_upcoming/#f0zcek6
[first-biomes]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/biome/_biomes_all.xml#L30-L42
[streamer-biomes]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/1552813324587133003/biome/_biomes_all.xml#L30-L42
[rps]: https://www.rockpapershotgun.com/the-noita-devs-on-how-to-make-a-fun-game-when-everything-is-falling
[twitter-background]: https://web.archive.org/web/20190928184204id_/https://twitter.com/NollaGames/status/1178016734843936768
[backgroundblog]: https://devlog.noitagame.com/post/188006360798/huge-thanks-to-all-of-you-for-your-support-and-the
[oldbackground]: https://web.archive.org/web/20200106131603id_/https://devlog.noitagame.com/post/188006360798/huge-thanks-to-all-of-you-for-your-support-and-the
[acid]: https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/README.md
[sep25]: https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/NOITA_BUILDS_RELEASE_NOTES/2320651155710549771/_release_notes.txt
[mar09]: https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/NOITA_BUILDS_RELEASE_NOTES/682975964127299663/_release_notes.txt
[mar10]: https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/NOITA_BUILDS_RELEASE_NOTES/3312316990929522692/_release_notes.txt
[hemp-date]: https://forums.somethingawful.com/showthread.php?goto=post&postid=537966622#post537966622
[move]: https://web.archive.org/web/20081027224538id_/http://mjkgames.16.forumer.com:80/a/new-forum_post359.html
[levels1]: https://web.archive.org/web/20080514005916id_/http://www.mjkgames.com:80/smf/index.php?topic=20.msg864;topicseen
[baba]: https://hempuli.itch.io/baba/devlog/93850/patch-august-7th
[oct15release]: https://noitagame.com/release_notes/20201015/
[epiloguenotes]: https://noitagame.com/release_notes/20210330/
[febelexml]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022/entities/items/pickup/evil_eye.xml#L83-L115
[eyestate]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/1158853762702911095/scripts/items/evil_eye_state.lua#L3-L24
[febplatform]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/6416285317607400022/entities/misc/platform_wide.xml
[ethereal]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/9193772350277839333/scripts/animals/ethereal_check.lua#L5-L29
[jan19scene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/1158853762702911095/biome/_pixel_scenes.xml#L155-L175
[mar10ng]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/3312316990929522692/biome/_pixel_scenes_newgame_plus.xml
[mar12scene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/8195781492877315643/biome/_pixel_scenes.xml#L113-L195
[feb22scene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/220293001107118426/biome/_pixel_scenes.xml#L208-L212
[feb22spot]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/220293001107118426/entities/buildings/eyespot_a.xml
[spotcheck]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/220293001107118426/scripts/buildings/eyespot_check.lua
[gogbuilds]: https://www.gogdb.org/product/1310457090#builds
[press-preview]: https://www.youtube.com/watch?v=C7_Rmg8OvUs
[press-review]: https://www.dualshockers.com/noita-roguelike-first-impressions/
[baba-markers]: https://forums.somethingawful.com/showthread.php?goto=post&postid=494449598#post494449598
[liquid-lua]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes/liquidcave.lua#L349-L466
[liquid-xml]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome/liquidcave.xml#L1-L20
[jan22scene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2432204065973118473/biome/_pixel_scenes.xml#L62-L76
[jan24notes]: https://nollagames.itch.io/noita/devlog/120960/noita-update-9
[jan22snow]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2432204065973118473/scripts/biomes/snowcave.lua#L1039-L1048
[itchannounce]: https://nollagames.itch.io/noita/devlog/180795/noita-10-release-date#files
[itchlaunch]: https://nollagames.itch.io/noita/devlog/187222/noita-10-release#files
[loginova]: https://80.lv/articles/noita-a-game-based-on-falling-sand-simulation
[helsinki]: https://www.pelit.fi/artikkelit/pelit-peliala-ii-pelinkehittajien-konferenssi-suomessa/
[helsinki-blog]: https://pelikurssi2014.blogspot.com/2014/08/luennot-tulevat-tanne-kuhan-ne-on.html
[helsinki-plan]: https://archive.cs.helsinki.fi/www-edit.cs.helsinki.fi/opinnot/syksy14opetus.html
[march11-comment]: https://api.pullpush.io/reddit/search/comment/?ids=gqm19th
[mar17]: https://web.archive.org/web/20210322085006id_/https://www.reddit.com/r/noita/comments/m71gad/never_found_this_before_anyone_familiar_with_it/
[june08]: https://web.archive.org/web/20210608031019id_/https://noita.fandom.com/wiki/Cauldron_Room
[novmods]: https://forums.somethingawful.com/showthread.php?goto=post&postid=510317962#post510317962
[holiday]: https://forums.somethingawful.com/showthread.php?goto=post&postid=510965720#post510965720
[dec17]: https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/NOITA_BUILDS_RELEASE_NOTES/7977999868101067448/_release_notes.txt#L11-L13
[dec21]: https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/NOITA_BUILDS_RELEASE_NOTES/6528410496952362151/_release_notes.txt#L1-L20

CHECK_SUMMARY step=2156 info=36 confirmed=35 partly=1 wrong=0 unreachable=0 notfact=0 known=7 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=1
