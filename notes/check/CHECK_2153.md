# Check of GATHER_2153 (Codex checker, GPT-6, 2026-12-02 15:43:47–15:51:22 UTC)

## Summary

All eight information rows are supported by their cited sources.

The pinned WUOTE index jumps from July 27 to October 15, 2020, and both July 9 entries point to the same tree.

The launch files document a buried-eye teleporter route. The sampled scene lists give no explicit reference that dates the Eye panels.

The museum paper confirms the launch-era additions and explains how developers helped date the exhibition’s 150-plus entries.

The buried-eye route and the interview’s date and duration were already recorded. The interview page adds a clear three-person roster.

The interview page supplies no transcript, but an earlier repository pass machine-transcribed the remaining audio. The note contains zero glyph hypotheses.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 8 | 8 | 8 | 0 | 0 | 0 | 0 | 2 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 9 | 9 | 1 scope wording issue (S2153-9) |

For novelty I used the note’s parent commit, `9dd6b192d`, and searched the fact and developer registers, idea ledger, research map, README and prior gathering notes. The known count marks rows with a material finding already in the record. Smaller overlaps are identified in the evidence.

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2153-1 | July-to-October archive gap and duplicate July 9 tree | CONFIRMED | Index lines 115–119 place July 27 immediately before October 15 in chronological order. The manifest directory maps both July 9 builds, `7945241100034807357` and `972689480950177232`, to tree `13243f9858b705969decc24ec830b2df3e0cd4ff`. The gap is in this pinned archive. [Index][index], [manifest directory][manifests] |
| F2153-2 | Same mountain background registration | CONFIRMED | July 9 line 34 and October 15 line 36 both say `filename="data/biome_impl/hidden/mountain_text.png" x="700" y="-440"`. The July 27 XML is byte-identical to July 9. The files give no explicit parallel-world Eye panel name. [July 9 XML][jul-scene], [July 27 XML][fix-scene], [October 15 XML][launch-scene] |
| F2153-3 | Buried-eye material scene and teleporter spawn added in the sampled interval | CONFIRMED | Launch lines 29 and 612 contain the spawn registration and `data/biome_impl/snowcave/buried_eye.png`. Lines 1175–1176 define the function and load the outbound entity. Both cited literals are absent from the July 9 script and its byte-identical July 27 copy. The room name was familiar from the earlier art survey. The dated script comparison adds evidence. [July 9 script][jul-snow], [July 27 script][fix-snow], [launch script][launch-snow], [earlier art survey](../ENVIRONMENTAL_KEYS_20261025.md) |
| F2153-4 | Buried-eye outbound and return travel route | CONFIRMED · ALREADY KNOWN | Outbound XML lines 6–9 mark both axes absolute and give `(3895, 4510)`. Lines 141–142 list regular and unstable teleportation liquids. Chamber line 186 loads `teleport_snowcave_buried_eye_return.xml`. These support the stated inference about the intended route. The earlier marathon documented the distinct secret teleporter and its return-coordinate handling. The absolute target and liquid fields add specific launch evidence. [Outbound XML][tele], [liquid fields][liquids], [chamber script][chamber], [prior tests, candidates 9 and 23](../RAPID_FIRE_MARATHON_20261025.md) |
| F2153-5 | July localization listings and launch inventory gap | CONFIRMED | Both July inventories list `translations/common.csv` and `translations/common_dev.csv`. The complete launch root listing has 30 entries and no `translations` directory. This is coverage of WUOTE’s launch snapshot. The October 16 restoration line is independently confirmed and was already logged. [July 9 inventory][jul-tree], [July 27 translations][fix-trans], [launch root][launch-dir], [official hotfix][hotfix], [earlier localization lookup](../HISTORICAL_LOCALIZATION_LOOKUP_20261016.md) |
| F2153-6 | Workshop and Vault exhibition phases | CONFIRMED | Printed p. 174 identifies “Enter the Workshop, 2020-2021,” describes additions and fixes in the lead-up to official release, and says the game was filled with “things for players to discover.” It identifies “Enter the Vault, 2021” as the final patching phase in the exhibition chronology. [Printed p. 174][paper-174] |
| F2153-7 | Dated entries and consultation of developer notes | CONFIRMED | Printed pp. 173–174 describe seven timelines with “over 150 entries,” each with a timestamp. Printed p. 177 says the researchers lacked access to Noita’s GitHub and developers consulted their “development notes on GitHub” when asked to confirm a date or resolve a contradiction. Step 2150 had covered seven timelines and the research collection. The entry count and the date-checking procedure add detail. [Printed p. 173][paper-173], [printed p. 174][paper-174], [printed p. 177][paper-177], [GATHER_2150 S2150-10](../gather/GATHER_2150.md#sources) |
| F2153-8 | Museum interview roster, event date and upload | CONFIRMED · ALREADY KNOWN | The official `shortDescription` names Annakaisa Kultima as interviewer and gives “21.11.2021” and “Arvi Teikaria, Olli Harjolaa ja Antti Tiihosta.” Watch metadata gives publication on December 9, 2021, and 6,963 seconds, which is exactly 1:56:03. The earlier report and receipt record the same interview, event date, duration and publication date. The exact three-name publisher roster adds detail. The earlier event preview also listed Petri Purho. [Official watch page][interview], [event preview][preview], [earlier interview check](../OUTSIDE_CRIB_20261116.md), [earlier metadata receipt](../../results/outside_crib_1342_20261116/sources.json) |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |

The Ideas table contains zero entries. The reference to I2152-2 points to an earlier note, and the proposed February 3 scene-list read is a source follow-up without a glyph prediction.

## Sources spot-check

I checked all nine rows against primary material. The July 27 and October 15 recursive GitHub API calls returned HTTP 403 with a rate-limit message. GitHub’s pinned manifest directory gave both tree IDs, and the pinned directory pages and file bodies covered the claims in those rows. This resolved both access failures. All nine sources plausibly supplied the stated readings.

| ID | Check |
| --- | --- |
| S2153-1 | The public recursive tree returned 200 and declared `truncated: false`. It includes the two text paths and both CSVs. The manifest directory confirms the same-tree July 9 alias. [Tree][jul-tree], [manifest directory][manifests] |
| S2153-2 | The pinned July 27 tree and complete relevant subdirectories confirm the text paths, translations and absence of the later buried-eye teleporter and chamber files. Both matching text bodies were opened. [Pinned tree][fix-dir], [buildings directory][fix-buildings], [biome scripts directory][fix-scripts] |
| S2153-3 | The pinned launch directories list the buried-eye scene and both teleport entities, the chamber script and six cave filenames, `eye.png` and `eye_01.png` through `eye_05.png`. The launch root lists no translations directory. [Pinned tree][launch-dir], [Snowy Depths assets][launch-snow-assets], [buildings][launch-buildings], [biome scripts][launch-scripts], [cave assets][launch-caves] |
| S2153-4 | Both cited scene XML bodies were opened. The registration matches and the July 27 body matches July 9 byte for byte. [July 9][jul-scene], [July 27][fix-scene], [October 15][launch-scene] |
| S2153-5 | Both cited Snowy Depths scripts were opened. The spawn and scene literals are present in October. July 27 matches July 9 byte for byte. [July 9][jul-snow], [July 27][fix-snow], [October 15][launch-snow] |
| S2153-6 | The actual XML contains the target and both material checker fields. The July listings lack the path. [XML][tele], [liquid fields][liquids] |
| S2153-7 | The chamber’s `spawn_teleporter` function loads the return entity. The July listings lack the chamber script. [Chamber script][chamber] |
| S2153-8 | The Aalto PDF returned 200. Its cover and title page date it to August 2024, and the cited printed pages include the timeline and method passages. The same paper had previously been cited for other passages. [Aalto PDF][paper-174], [earlier source entry](../SOURCES.md#museum-design-archive-checked2026-10-09) |
| S2153-9 | The watch HTML returned 200 and exposed the publisher description, dates and zero caption tracks. The separate public caption-list endpoint returned HTTP 429 on this check. Scope correction for “remaining speech was unavailable as text” — the publisher page supplies no transcript, and a pre-existing repository report documents machine transcription for 23:24–1:56:03 with acknowledged recognition errors. [Watch page][interview], [caption list][captions], [prior machine-transcription report](../OUTSIDE_ASR_CPU_20261117.md) |

No listed row is a search-results page or a duplicate of another listed row. The second July 9 manifest is a same-tree alias and was excluded from the count. The official caption-list endpoint is an uncounted ancillary route.

## Padding and counting

The note contains nine source rows, eight Information rows and zero Idea rows. Nine is correct under its convention of counting each text path once. There are eleven distinct versioned documents across those rows if July and October variants of the two text paths are each counted. The index and manifest directory are additional uncounted locators. The introduction’s “eight new items” overstates novelty, since two rows materially overlap the earlier record.

I counted zero padded rows. The absence claims are bounded and accompany concrete path, text or inventory evidence. F2153-3 dates the scene registration across the sample, and F2153-4 adds the target, material checks and return call. The printed checkpoint differences between UTC elapsed and reported awake time are at most 0.001 seconds after rounding.

[index]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md#L113-L119
[manifests]: https://api.github.com/repos/WUOTE/noita-builds-data/contents/Builds-data-contents?ref=c9b2e8f532cd8c71408e22fb3695fb2125db2fab
[jul-tree]: https://api.github.com/repos/WUOTE/noita-builds-data/git/trees/13243f9858b705969decc24ec830b2df3e0cd4ff?recursive=1
[fix-dir]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5246750520913292821
[fix-trans]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5246750520913292821/translations
[fix-buildings]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5246750520913292821/entities/buildings
[fix-scripts]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5246750520913292821/scripts/biomes
[launch-dir]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504
[launch-caves]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome_impl/caves
[launch-snow-assets]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome_impl/snowcave
[launch-buildings]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/entities/buildings
[launch-scripts]: https://github.com/WUOTE/noita-builds-data/tree/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes
[jul-scene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/biome/_pixel_scenes.xml#L34
[fix-scene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5246750520913292821/biome/_pixel_scenes.xml#L34
[launch-scene]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/biome/_pixel_scenes.xml#L36
[jul-snow]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/7945241100034807357/scripts/biomes/snowcave.lua
[fix-snow]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/5246750520913292821/scripts/biomes/snowcave.lua
[launch-snow]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes/snowcave.lua#L610-L617
[tele]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/entities/buildings/teleport_snowcave_buried_eye.xml#L4-L10
[liquids]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/entities/buildings/teleport_snowcave_buried_eye.xml#L135-L145
[chamber]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/2326595580679356504/scripts/biomes/snowcave_secret_chamber.lua#L185-L187
[hotfix]: https://nollagames.itch.io/noita/devlog/187588/hotfixes-oct-16-2020
[paper-173]: https://aaltodoc.aalto.fi/server/api/core/bitstreams/57945adc-1ced-476c-8098-a6bae8abedcf/content#page=18
[paper-174]: https://aaltodoc.aalto.fi/server/api/core/bitstreams/57945adc-1ced-476c-8098-a6bae8abedcf/content#page=19
[paper-177]: https://aaltodoc.aalto.fi/server/api/core/bitstreams/57945adc-1ced-476c-8098-a6bae8abedcf/content#page=22
[interview]: https://www.youtube.com/watch?v=-g7ecK9L7_c
[preview]: https://www.v2.fi/uutiset/pelit/35068/Suomen-pelimuseossa-sunnuntaina-Noita-paiva--luvassa-mm-pelintekijoita-pelimusiiikkia-ja-pikapelausta/
[captions]: https://www.youtube.com/api/timedtext?type=list&v=-g7ecK9L7_c

CHECK_SUMMARY step=2153 info=8 confirmed=8 partly=0 wrong=0 unreachable=0 notfact=0 known=2 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
