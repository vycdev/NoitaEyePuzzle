# Check of GATHER_2170 (Codex checker, GPT-6, 2026-12-02 14:57:27–15:02:28 UTC)

## Summary

All four Information items are supported by the cited sources.\
The earliest ordinary build in the cited archive already defines radioactive gold, with different English, Russian and Finnish display names.\
The same build contains the Sampo comment and orb-count naming logic already documented for October 2020.\
The two egg patch notes document enemy egg shots and hatching. The October hotfix documents an offline Daily Run fallback.\
Two changelog bodies were already covered in step 2164, so the seven listed sources include at most five new bodies.\
The Ideas table contains only a placeholder. The sheet's date, author and link to the Eye Messages remain open.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 1 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 7 | 7 | 2 prior changelog bodies counted as new |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2170-1 | Radioactive gold in the earliest ordinary indexed build | CONFIRMED | `materials.xml` lines 6206–6212 define a child of `gold` with `name="gold_radioactive"`, `danger_radioactive="1"` and `status_effects="RADIOACTIVE"`. The localization key links to CSV line 1295, which reads `toxic gold`, `радиоактивное золото` and `hohtava kulta` in the English, Russian and Finnish fields. The Finnish field is headed `fi-es` in this file. The index puts the untagged manifest at 24 September 2019, 15:00:50 UTC, tied with a separate streamer snapshot. These are asset definitions. [Materials][materials] · [Localization][csv] · [Build index][index] |
| F2170-2 | Sampo name and orb-based selection in the same build | CONFIRMED · ALREADY KNOWN | Line 1 reads `-- todo - change the color of the sampo`. Lines 3–11 get the run's orb count, clamp it to 0–13 and form the display name and description keys. The range gives 14 slots (13 − 0 + 1). The comment and naming behavior were already recorded for October 2020. The September 2019 snapshot adds an earlier date. [Initializer][sampo] · [Lore clues][lore] · [A36 in the idea ledger][a36] |
| F2170-3 | Patch notes document egg shots and hatching | CONFIRMED | The November 29 changelog fixes a crash “when enemies shot eggs.” The April 28 changelog separately lists “Eggs have been updated” and a bugfix that says creatures hatched from eggs used to drop gold. These entries leave the sheet's bird unidentified. Step 2164 covered both changelog bodies for other details. Its note does not record these egg lines. [November notes][nov] · [Feast notes][feast] · [Earlier source rows][prior] |
| F2170-4 | Offline Daily Run update and scope of the hotfix | CONFIRMED | The October 19 hotfix lists “Offline Daily Run” under updates and tells players to “turn off online features” to use the fallback. The full hotfix contains zero leaderboard announcements. The claim is confined to this page. [October hotfix][hotfix] |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1-5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | The note's lone table row explicitly says “None.” | — | — | — |

## Sources spot-check

| # | result |
| --- | --- |
| S2170-1 | Reached the pinned raw XML. The material block is at the cited lines, and the archive index identifies the build. [Materials][materials] · [Build index][index] |
| S2170-2 | Reached the pinned raw CSV. The cited row contains all three scoped locale values. [Localization][csv] |
| S2170-3 | Reached the pinned raw Lua body. It contains the quoted first line and the complete initializer. [Initializer][sampo] |
| S2170-4 | Reached the complete official changelog. All 41 changelog entries match the itch.io copy already read as S2164-20 after whitespace normalization. The headings use November 29 and November 28 respectively. [Official notes][nov] · [Earlier itch.io copy][priornov] · [Step 2164][prior] |
| S2170-5 | Reached the complete official changelog. All 81 changelog entries match the publisher's Feast devlog already read as S2164-22 after whitespace normalization. [Official notes][feast] · [Earlier Feast devlog][priorfeast] · [Step 2164][prior] |
| S2170-6 | Reached the complete official hotfix, including the Offline Daily Run update. [October hotfix][hotfix] |
| S2170-7 | Reached the transcription, which credits Waite's 1893 `Hermetic Museum`, volume II, and contains Chapter III. A case-insensitive search with normalized whitespace gave zero literal hits for “neither wise nor” in the transcription. [Open Entrance][open] |

All seven rows point to distinct, readable bodies within this note, and their locators support the stated reading scopes. The two source problems are duplicated changelog text across gathering steps. The build index was also previously cited by S2156-1 and appears outside the seven-row Sources table. [Earlier build inventory][priorbuild]

The linked 1896 Turba OCR likewise gave zero literal matches after whitespace normalization. The March 30 Epilogue notes mention a new type of gold nugget without naming it. Both are ancillary observations outside the numbered Information items. [Turba OCR][turba] · [Epilogue notes][epilogue]

## Padding and counting

The tables contain seven source rows, four Information rows and zero Ideas. Two of the seven sources repeat earlier changelog bodies. Step 2164 cited those bodies for other changes, so F2170-3 adds the egg details to the written record. F2170-2 adds an earlier build date, and F2170-4 documents an offline mode alongside its page-specific leaderboard check. Zero Information or Idea items look padded. The phrase-search negatives sit outside the counted Information table.

[materials]: https://raw.githubusercontent.com/WUOTE/noita-builds-data/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/materials.xml
[csv]: https://raw.githubusercontent.com/WUOTE/noita-builds-data/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/translations/common.csv
[sampo]: https://raw.githubusercontent.com/WUOTE/noita-builds-data/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/entities/animals/boss_centipede/sampo_init.lua
[index]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md#L246-L247
[nov]: https://noitagame.com/release_notes/20191129/
[feast]: https://noitagame.com/release_notes/20200428/
[hotfix]: https://noitagame.com/release_notes/20201019/
[open]: https://le-miroir-alchimique.blogspot.com/2017/12/philalethes-george-starkey-open.html?m=0
[turba]: https://archive.org/stream/turbaphilosophor00gratiala/turbaphilosophor00gratiala_djvu.txt
[epilogue]: https://noitagame.com/release_notes/20210330/
[priornov]: https://nollagames.itch.io/noita/devlog/112202/noita-update-7
[priorfeast]: https://nollagames.itch.io/noita/devlog/141630/noita-feast-update
[priorbuild]: ../gather/GATHER_2156.md#sources
[prior]: ../gather/GATHER_2164.md#sources
[lore]: ../LORE_CLUES.md#exact-october-assets
[a36]: ../IDEAS.md#ranked-follow-up-backlog

CHECK_SUMMARY step=2170 info=4 confirmed=4 partly=0 wrong=0 unreachable=0 notfact=0 known=1 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
