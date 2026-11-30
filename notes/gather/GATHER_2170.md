# Gathering 2170 · Lore sheet feature trace

This is an incomplete checkpoint, not the requested two-hour reading pass.
The earliest sampled public build already defines radioactive gold and names a Sampo internally.
Early notes mention eggs and hatching, but do not identify the sheet's bird.
The fragment and proposed encrypted leaderboard remain unresolved.
No readable Eye text appeared.

Lane 1, Tier 1. Read 2026-11-30 UTC. **7 new source bodies, 4 information items, 0 ideas.** These are preliminary counts. Build files are dated by the archive index, not by their own timestamps. The sheet's date, author, intended referents and relationship to the Eye Messages remain unknown.

## Sources

| ID | Source and scope |
| --- | --- |
| S2170-1 | [September 24, 2019 build: materials](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/materials.xml#L6206-L6214); earliest listed ordinary public build. |
| S2170-2 | [Same build: localization](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/translations/common.csv#L1295), English, Russian and Finnish names. |
| S2170-3 | [Same build: Sampo initialization](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/910936296980076528/entities/animals/boss_centipede/sampo_init.lua), initialization body. |
| S2170-4 | [November 29, 2019 official notes](https://noitagame.com/release_notes/20191129/), complete changes. |
| S2170-5 | [April 28, 2020 Feast notes](https://noitagame.com/release_notes/20200428/), complete changes. |
| S2170-6 | [October 19, 2020 hotfix](https://noitagame.com/release_notes/20201019/), complete changes. |
| S2170-7 | [Philalethes, *Open Entrance*](https://le-miroir-alchimique.blogspot.com/2017/12/philalethes-george-starkey-open.html?m=0), a transcription of Waite's 1893 edition; literal phrase search and surrounding chapter III. |

## Information

| ID | Source, date read, exact excerpt and locator | Why it matters |
| --- | --- | --- |
| F2170-1 | S2170-1–2, 2026-11-30: `name="gold_radioactive"`, `danger_radioactive="1"`, `status_effects="RADIOACTIVE"`; localization row `mat_gold_radioactive,toxic gold` and Finnish `hohtava kulta`. | The first indexed build already contains a radioactive gold definition and different display wording. Matching the sheet's Finnish phrase to it is an interpretation; the file alone does not establish availability during play. [Archive dates](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md). |
| F2170-2 | S2170-3, 2026-11-30, line 1: `-- todo - change the color of the sampo`. | The internal name was present in the earliest sampled public build. The script selects names by orb count; its presence does not independently establish a theft narrative. |
| F2170-3 | S2170-4–5, 2026-11-30: “enemies shot eggs”; “Creatures that hatched from eggs”. | The 2019 fix and 2020 update establish egg-related mechanics, not the specific egg-and-bird proposal. |
| F2170-4 | S2170-6, 2026-11-30: “Offline Daily Run” under updates. | A daily mode with an online/offline distinction is documented, but this note announces no leaderboard. This bounded negative does not rule one out elsewhere. |

## Ideas

| ID | Origin, prediction and deferred comparison |
| --- | --- |
| — | None: no new source supports a concrete prediction about the published glyphs. |

## Already covered

The sheet and uncertain attribution are [F2164-20](GATHER_2164.md#information) and [2168](GATHER_2168.md). The October 15, 2020 and March 30, 2021 release bodies and Sampo's fourteen name slots are in [2156](GATHER_2156.md) and [LORE_CLUES](../LORE_CLUES.md). The encrypted local saves in [developer passphrases](../DEVELOPER_PASSPHRASES_20261024.md) do not establish an encrypted public leaderboard.

## Found, not read

The rest of the 1893 Hermetic Museum, Turba edition, museum photography routes, adjacent beta notes, specific bird scenes and public score announcements remain to be read. A literal search of S2170-7 for “neither wise nor” returned no match, which does not exclude other editions or transcription errors. [Waite's 1896 Turba OCR](https://archive.org/stream/turbaphilosophor00gratiala/turbaphilosophor00gratiala_djvu.txt) likewise returned no literal match; it was not read in full. An online daily-run description is not proof of a leaderboard. The authoritative March 30 note calls a gold nugget new but does not name it; it cannot date the earlier radioactive material.

## Checkpoints and limits

Started 20:30:57 UTC; see [checkpoint](../../results/gather_2170_20261130/CHECKPOINT.md). This preliminary pass did not reach 120 minutes of reading and cannot support an exhaustive claim. No experiment, Eye input, sealed material or solver was opened or run.
