# Check of GATHER_2150 (Codex checker, GPT-6, 2026-12-02 15:47:31–15:58:55 UTC)

## Summary

All twelve numbered findings are supported at the level at which they are attributed.  
The May 29, 2020 beta already had the new orb-room scenery and display settings carried by the June 24 public build.  
The April 21, 2021 beta changed just one of 19 orb-room emitter files, `05_02.png`. The Lava Lake Lua routes both slime basins to that image's emitter.  
The asset change is a strong lead for the reported missing number. Its identity and the exact edit still need visual evidence.  
The generator attribution survives as gonzo's account in a community export. The linked recording returned HTTP 404.  
The Finnish Epilogue 2 brief omits the specific secret additions listed by PCGamesN.  
The proposed clock rule earns 2/5. Its exact two-residue prediction applies to each fixed displacement in a fixed additive coordinate.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 12 | 12 | 12 | 0 | 0 | 0 | 0 | 0 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 1 | 1 | 1 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 14 | 14 | 1 |

The ALREADY KNOWN count covers complete numbered findings. Earlier facts embedded in a finding or its explanation are flagged separately below. I searched the pre-note commit `e9a3a1e05` across `EYE_FACTS.md`, `DEV_STATEMENTS.md`, `IDEAS.md`, `research-map.json`, `README.md` and earlier gathering notes.

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2150-1 | May 29 beta precedes the public orb-room graphics change | CONFIRMED | The catalogue dates May 28 test at 16:55:22 UTC, May 29 beta at 23:14:32 UTC and June 24 public at 16:55:29 UTC. The first interval is 30h 19m 10s. The May 29 tree adds `orbroom_visual.png` and changes the scenery and background PNGs. The June 24 file metadata matches those May 29 assets. All 12 room XMLs switch `background_use_neighbor` from `1` to `0` and are identical between May 29 and June 24. Room 05 Lua loads the new visual layer in both builds. **ALREADY KNOWN in part** from the June 24 patch announcement. The beta date and file matches are new. [Build catalogue][builds], [May 28][may28], [May 29][may29], [June 24][jun24], [GATHER_2144, F2144-9](../gather/GATHER_2144.md#information) |
| F2150-2 | Only the April 21 `05_02.png` emitter asset changes | CONFIRMED | The catalogue gives April 20 at 17:06:39 UTC and April 21 at 20:51:57 UTC, a gap of 27h 45m 18s. All four pinned emitter directories list the same 19 entries. Raw GitHub HEAD ETags differ only for `05_02.png` between April 20 and April 21 (`650209b3…` to `829f5733…`). All 19 agree between April 21 and both April 22 builds, and `05_02.xml` points to that PNG. **ALREADY KNOWN in part** for the missing-number patch and the likely passage. The exact changed asset is new, and its metadata leaves the numeral unresolved. [April 20][apr20-emit], [April 21][apr21-emit], [April 22 beta][apr22b-emit], [April 22 public][apr22-emit], [GATHER_2144, F2144-10](../gather/GATHER_2144.md#information), [GATHER_2146, F2146-14](../gather/GATHER_2146.md#information) |
| F2150-3 | Wand Cave and Lava Lake routing | CONFIRMED | May 29 room 05 is tagged Wand Cave and uses `x + 198`, slime and `05_02.xml` on the right. May 29 room 07 is tagged Lava Lake and uses blood, snow and sand routes. April 21 room 05 uses sand and `07_03.xml` at both offsets, and room 07 uses slime and `05_02.xml` at both. The April 20 copies already contain those later routes. **ALREADY KNOWN in part** for the literal material-to-file links. The dated left-right placement is new. [May 29 room 05][may29-05], [May 29 room 07][may29-07], [April 21 room 05][apr21-05], [April 21 room 07][apr21-07], [LORE_CLUES](../LORE_CLUES.md#exact-october-assets) |
| F2150-4 | Moon book added with localized text | CONFIRMED | The April 20 book directory lacks `book_moon.xml` and its pinned raw URL returns 404. The April 21 directory includes it, with `item_name="$item_book_moon"` and `ui_description="$itemdesc_book_moon"`. **ALREADY KNOWN in part** for book XML using localization keys generally. The specific Moon file and appearance window are new. [April 20 books][apr20-books], [April 21 Moon XML][moon], [LORE_CLUES](../LORE_CLUES.md#exact-october-assets) |
| F2150-5 | Teikari on Add Trigger combinations | CONFIRMED | The September 23, 2022 post names Add Trigger and related utility spells. Teikari says he preferred predictable behaviour and that the Lua-side implementation skipped some otherwise crucial C++ routines, enabling unintended combinations. [Post 526469462][spells] |
| F2150-6 | Power Plant as a digging landmark | CONFIRMED | In the June 20, 2023 reply, Teikari recalls the Vault left of the starting area, required to reach the boss “or something like that,” with the Power Plant on the surface “as a hint to dig down.” [Post 532637614][plant] |
| F2150-7 | Reviewer's account of a request to withhold story details | CONFIRMED | The March 8, 2021 review's “Son of a Witch” section says “tekijöiden pyynnöstä en avaa sitä tämän enempää,” meaning he will leave further details unexplained at the developers' request. The advice about other directions comes from Kuorikoski. [Pelit review][pelit] |
| F2150-8 | Baba Files Taxes sprites, scoring and surprise | CONFIRMED | The February 22, 2023 interview has Teikari describe PNG forms, hard-coded signature box locations and heavier penalties for missing source pixels. The closing discussion credits Braid for distinct insights across puzzles and explains why surprise appeals to him. [Game Developer][taxes] |
| F2150-9 | Baba shortcut design and changes after launch | CONFIRMED | The November 7, 2024 automatic transcript says alternate solutions to harder puzzles could “skip the intended insights or aha moments.” In the post-launch discussion Teikari describes watching player streams and “moving puzzles or removing puzzles.” [Draknek & Friends transcript][draknek] |
| F2150-10 | Museum research collection | CONFIRMED | Kultima's February 21, 2022 post lists “23 early prototypes, 180+ builds of the game,” interviews and development notes as research materials for the 2021 exhibition. It also describes seven timelines. [Curator's account][curator] |
| F2150-11 | Case-sensitive Switch font fault | CONFIRMED | The December 16, 2021 changelog says “certain uppercase symbols could break the hand-drawn font.” It separately lists previously impossible levels under level adjustments. [Teikari's Switch update][font] |
| F2150-12 | Gonzo's account of an image-emitter generator | CONFIRMED | The export records the named attachment at 16:35 on April 23, 2025, the claimed Earthquake use at 16:40 and the claimed use for the “rest of the image emitters” at 16:41. Alexander disputes the Earthquake attribution earlier in the exchange and suggests an older tool version may have rounded. The export establishes who made the report. An HTTP HEAD request to the attachment returned 404. The export itself was previously listed, but that entry describes reading May–July windows. [April 23 export][circle], [GATHER_2133, S2133-95](../gather/GATHER_2133.md#sources) |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | ---: | --- | --- |
| I2150-1 | Add 11 per glyph and an additional 8 at each 32-glyph boundary | NEW AND SOUND | This is a fixed periodic increment added to the same plaintext contribution in both copies, in a fixed additive coordinate. The earlier wheel rejection allows up to two interior error boundaries shared within families. The regular rotor uses a constant step. The small-wheel result covers eight fixed orders with a dense plaintext interval of at most 34 positions, and GATHER_2134 uses unwrapped periods 2–10. Those scopes leave this rule open. [Piecewise wheel](../WHEEL_PIECEWISE.md#model-and-error-timing), [958-REG](../MARATHON64_20261103.md), [Small-wheel preflight](../PERIODIC_SMALL_WHEEL_PREFLIGHT_20261016.md), [GATHER_2134, I2134-7](../gather/GATHER_2134.md#ideas) | 2 | For a fixed forward displacement `d = 32q + s`, the label offset in the declared coordinate is `11d + 8q` or `11d + 8(q+1)` mod 83. For `s > 0`, it takes the second value exactly when the starting clock residue is at least `32-s`. It changes by ±8 at a crossing by only one clock. For `s = 0`, the offset is always `28q` mod 83. The two-residue claim is per displacement. | Once independently anchored copies are available, predeclare one label coordinate, clock origin and copy set. Check the formula on a small synthetic example, use the training copies to select one phase out of 32 and require the exact ±8 changes in held-out windows with unequal crossings. Compare with a constant-step model and shifted false copies. About 45–75 minutes after anchors are available. |

The motivating arithmetic is `360/32 = 11.25`, `32 × 11 = 352` and `360 − 352 = 8`. An idealized ring placed that way has 31 gaps of 11° and one closing gap of 19°. The existing art audit reports 18.5° for the largest measured centre spacing. No cause of the gap follows from the subtraction. [Outer-ring measurements](../ALTAR_PARTITION_SOURCE_20261023.md)

## Sources spot-check

| # | body and plausibility |
| --- | --- |
| S2150-1 | Confirmed. The catalogue dates game builds. The commit history separately dates the data import to February 4, 2023. The March 6 commit adds catalogue entries. Direct anonymous GitHub REST history and tree requests returned rate-limit 403. The public GitHub commit history, pinned directories, raw Lua/XML and HEAD metadata provided the checks above. [Catalogue][builds], [Commit history][commits] |
| S2150-2 | Confirmed. The page URL returned HTTP 403 directly. The public MediaWiki API followed its redirect to `Modding: Data.wak` and exposed the source text for XMLs, backgrounds, translations and `orbroom`. [Wiki API][wiki] |
| S2150-3 | Confirmed. The Wayback capture and current page both name Olli Harjola, March 20, 2020, `data_wak_unpack.bat` and `translation_fi`. Two views of one document. [Capture][getting-archive], [Current page][getting] |
| S2150-4 | Confirmed. README lines 6–7 say to unpack `data.wak` and separately copy `data/translations/`. [Xkeeper0 README][xkeeper] |
| S2150-5 | Confirmed. The README calls for unpacked assets and `common.csv`. The named generator writes enemy, perk and spell entries into `src/icons.json`. [ipeterov README][ipeterov], [Generator][icons] |
| S2150-6 | Confirmed. Author-filtered page 2 contains both newly cited replies and the February 2024 secret-attribution exchange. The page and the February posts were already in the repository's source record. [Forum page][forum], [DEV_STATEMENTS](../DEV_STATEMENTS.md#source-receipts-and-continuation) |
| S2150-7 | Confirmed. The review body displays Kuorikoski's byline and the quoted paragraph. [Pelit][pelit] |
| S2150-8 | Confirmed. Kerr's article contains the interview passages and separately mentions the secret ending in editorial prose. [Game Developer][taxes] |
| S2150-9 | Confirmed. The episode page displays its date, transcript, both design passages and the Noita development discussion. [Draknek & Friends][draknek] |
| S2150-10 | Confirmed. The post contains both the research collection and seven-timeline passages. [Curator's account][curator] |
| S2150-11 | Confirmed. The patch article contains the typography fix and separate level changes. [Teikari's blog][font] |
| S2150-12 | Confirmed. The public Edge excerpt contains the left-at-start hint and daily practice runs under “HIDDEN DEPTHS.” [Pocketmags][edge] |
| S2150-13 | Confirmed. The article describes new secrets, presents the update as the last batch of official content at the time and links to the Steam change list. [Gamesear][gamesear] |
| S2150-14 | Confirmed for PCGamesN, with one problem in the supplemental comparison. The Finnish Pelit article covers the same update in broad terms. It lists spells, enemies, secrets, bosses and an area, without specifying the secret quest, easter egg or three secret spells in the English report. [PCGamesN][pcgn], [Pelit brief][pelit-epilogue] |

All 14 listed rows have substantive bodies. No row is search results or a duplicate of another listed row. S2150-6 reprises a previously read source with two new passages. The additional source for F2150-12 is a previously listed export and is outside the 14-row source table.

## Padding and counting

The note's counts match its tables at 14 source rows, 12 information rows and one idea. “Fourteen new public sources” overstates source novelty because the earlier record already covers S2150-6. Some rows group routes to the same underlying source. The Pelit brief is an additional publication mentioned under S2150-14, and the Earthquake export was counted in an earlier note. I counted **0 padded items**. The build, routing and Moon XML findings are separately checkable. The blocked leads are outside the Information table. The printed checkpoint interval from 13:55:48 to 14:14:49 is 19m 01s, consistent with the note's rounding.

The audit used public text and file metadata. No Eye input or glyph images were opened, and no proposed test was run.

[builds]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md
[commits]: https://github.com/WUOTE/noita-builds-data/commits/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/
[may28]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/4802484467781872004
[may29]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/367467144378482554
[jun24]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/8202869329837007798
[apr20-emit]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/3887255063395930573/particles/image_emitters/orbrooms
[apr21-emit]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5928739636451927776/particles/image_emitters/orbrooms
[apr22b-emit]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7133704448318045119/particles/image_emitters/orbrooms
[apr22-emit]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5216866469007282729/particles/image_emitters/orbrooms
[may29-05]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/367467144378482554/scripts/biomes/orbrooms/orbroom_05.lua
[may29-07]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/367467144378482554/scripts/biomes/orbrooms/orbroom_07.lua
[apr21-05]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5928739636451927776/scripts/biomes/orbrooms/orbroom_05.lua
[apr21-07]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5928739636451927776/scripts/biomes/orbrooms/orbroom_07.lua
[apr20-books]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/3887255063395930573/entities/items/books
[moon]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5928739636451927776/entities/items/books/book_moon.xml
[spells]: https://forums.somethingawful.com/showthread.php?goto=post&postid=526469462#post526469462
[plant]: https://forums.somethingawful.com/showthread.php?goto=post&postid=532637614#post532637614
[pelit]: https://www.pelit.fi/artikkelit/noita-noidan-keha/
[taxes]: https://www.gamedeveloper.com/design/the-mechanics-and-banal-brilliance-of-baba-files-taxes
[draknek]: https://zencastr.com/z/1skOmSFP
[curator]: https://aakoosgamelab.com/2022/02/21/2021-a-very-noita-year/
[font]: https://www.hempuli.com/blog/index.php?rule=id&ruleid=546
[circle]: https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-novel-1063583558154854521.md#L9246-L9352
[wiki]: https://noita.wiki.gg/api.php?action=parse&page=Data.wak&redirects=1&prop=wikitext&format=json
[getting-archive]: https://web.archive.org/web/20200910162823id_/https://github.com/NollaGames/noita-modding/wiki/Getting-started
[getting]: https://github.com/NollaGames/noita-modding/wiki/Getting-started
[xkeeper]: https://github.com/Xkeeper0/noita-data#noita-data
[ipeterov]: https://github.com/ipeterov/noita-progress#what-to-do-when-a-new-version-of-the-game-is-released
[icons]: https://github.com/ipeterov/noita-progress/blob/HEAD/scraper/generate_icons_json.py
[forum]: https://forums.somethingawful.com/showthread.php?threadid=3899511&userid=181987&perpage=40&pagenumber=2
[edge]: https://pocketmags.com/au/edge-magazine/christmas-2020/articles/noita
[gamesear]: https://www.gamesear.com/indie-games/the-highly-destructive-action-roguelike-noita-has-just-received-its-final-epilogue-update
[pcgn]: https://www.pcgamesn.com/noita/epilogue-2-steam
[pelit-epilogue]: https://www.pelit.fi/artikkelit/noita-sai-uutta-sisaltoa-paivityksessa/

CHECK_SUMMARY step=2150 info=12 confirmed=12 partly=0 wrong=0 unreachable=0 notfact=0 known=0 ideas=1 new_sound=1 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=2 padded=0
