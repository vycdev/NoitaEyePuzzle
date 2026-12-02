# Check of GATHER_2173 (Codex checker, GPT-6, 2026-12-02 14:53:35–14:58:37 UTC)

## Summary

Both information items accurately describe fixes recorded in Nolla Games’ release notes.

The October 22, 2020 hotfix attributes crashes on certain text displays and language switches to a corrupted translation file.

The April 8, 2024 Epilogue 2 notes confirm a language-dependent display issue affecting tablet and book text.

The affected writing is unnamed in both entries, and neither entry mentions the Eye Messages.

All ten release-note bodies are accessible. Four links point to fragments missing from the official index, and the dated release pages work.

The receipt accounts for 30 seconds of reading against a 120-minute minimum. The note records zero ideas.

## Counts

| | In note | Checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 |

| | In note | Checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | Listed | Checked | Problems |
| --- | ---: | ---: | ---: |
| Sources | 10 | 10 | 4 missing fragment targets |

## Information items

| # | Item | Verdict | Evidence |
| --- | --- | --- | --- |
| F2173-1 | Corrupted translation file caused text or language-switch crashes | CONFIRMED | The October 22, 2020 BUGFIX entry specifies certain in-game text or “switching to some languages” and gives the cause as “a translation file was corrupted”. The file and the affected text are unnamed. [Nolla’s dated hotfix](https://noitagame.com/release_notes/20201022/) |
| F2173-2 | Tablet and book text displayed incorrectly in some languages | CONFIRMED | The April 8, 2024 BUG FIXES entry reads “Text in tablets and books didn't display correctly in all languages”. The entry gives neither an affected title nor the date the defect began. It occurs twice in the official index under the two April 8 headings and once in the cited devlog. [Nolla’s devlog](https://nollagames.itch.io/noita/devlog/711710/noita-epilogue-2-update), [official release index](https://noitagame.com/release_notes/) |

I searched `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`, `notes/IDEAS.md`, `data/research-map.json`, `README.md` and the 42 earlier gathering notes for distinctive wording, dates and source IDs. Both matches in the current `IDEAS.md` were introduced with GATHER_2173 in commit `976f93a4a`. Step 2144 had already recorded when the wiki imported the Epilogue 2 changelog. Its finding concerns the import timestamp. I found no earlier record of either specific bug report. [Step 2173 ledger entry](../IDEAS.md#daily-summary-on-november-30-2026-utc-for-step-2173), [GATHER_2144, F2144-11](../gather/GATHER_2144.md#information)

## Ideas

| # | Idea | Verdict | Pointer or reason | Promise 1–5 | Sharpest prediction | Cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | The note's single Ideas row states that zero ideas were identified. | — | — | — |

## Sources spot-check

I opened all ten listed bodies. Each contains the described passage, making the reads plausible. The saved receipt covers seven distinct bodies in three timed batches. The April 30, August 12 and January 25 bodies have no separate timed receipt. [Reading receipt](../../results/gather_2173_20261130/READING.md)

| # | Result |
| --- | --- |
| S2173-1 | October 20 BUGFIX reports an orb-pickup crash with Suomi selected. The cited hash is printed as link text in the index and has no fragment target. [Dated hotfix](https://noitagame.com/release_notes/20201020/) |
| S2173-2 | October 22 UPDATE and BUGFIX lines include small text edits, translation fixes and the crash in F2173-1. The cited hash has no fragment target. [Dated hotfix](https://noitagame.com/release_notes/20201022/) |
| S2173-3 | October 29 UPDATE and BUGFIX lines within PATCH include the unspecified wrong sprite information. The post time is 23:08 UTC and the attached version time is 11:05 UTC. The tagged changelog entries match the official copy in order. [Publisher devlog](https://nollagames.itch.io/noita/devlog/191250/noita-10-update-14-oct-29-2020), [official copy](https://noitagame.com/release_notes/20201029/) |
| S2173-4 | November 24 MISC. IMPROVEMENTS says localizations are up to date. BUG FIXES reports one unspecified broken text entry. The cited hash has no fragment target. [Dated release](https://noitagame.com/release_notes/20201124/) |
| S2173-5 | December 1 BUG FIXES gives an unnamed new item its correct name and reports two localization fixes. The cited hash has no fragment target. [Dated hotfix](https://noitagame.com/release_notes/20201201/) |
| S2173-6 | GENERAL lists the unnamed secret quest and audio redactions. BUG FIXES contains F2173-2. The post time is 17:08 UTC and the attached version time is 15:26 UTC. The tagged changelog entries match the official copy in order. [Publisher devlog](https://nollagames.itch.io/noita/devlog/711710/noita-epilogue-2-update), [official copy](https://noitagame.com/release_notes/20240408/) |
| S2173-7 | April 30 BUG FIXES describes long item names spilling outside the info box. The post time is 12:42 UTC and the attached version time is 12:05 UTC. [Publisher devlog](https://nollagames.itch.io/noita/devlog/723342/bugfixes-apr-30-2024) |
| S2173-8 | August 12 BUG FIXES lists the camera-bounds crash and XML parsing issue. The post time is 17:46 UTC and the attached version time is 19:01 UTC. [Publisher devlog](https://nollagames.itch.io/noita/devlog/780904/bugfixes-aug-12-2024) |
| S2173-9 | January 25 MODDING raises the entity-tag limit from 256 to 512. The post time is 14:45 UTC and the attached version time is 14:23 UTC. [Publisher devlog](https://nollagames.itch.io/noita/devlog/874512/bugfixes-jan-25-2025) |
| S2173-10 | The GitHub file and its raw text both show two unspecified secret adjustments under POLISH. The archive index associates build `7282613779344055764` with December 14, 2020 at 17:05:57 UTC, a build listing time. [Archived beta notes](https://github.com/acidflow-noita/noita-wayback-machine/blob/main/NOITA_BUILDS_RELEASE_NOTES/7282613779344055764/_release_notes.txt), [archive index](https://github.com/acidflow-noita/noita-wayback-machine) |

The four fragment URLs load the same official index and refer to four distinct dated bodies. The official and itch.io copies of the October 29 and April 8 bodies each receive one row, and the beta archive index supplies supporting metadata for S2173-10. There are zero search-result rows and zero duplicate bodies among the ten rows. [Official release index](https://noitagame.com/release_notes/)

## Padding and counting

The ledger’s ten sources, two information items and zero ideas match the note. The Ideas placeholder, the closing list of unread routes and the source-row observations about absent clue details add zero items. Both information rows describe distinct positive findings. **Zero items are padded.** [GATHER_2173](../gather/GATHER_2173.md), [Step 2173 ledger entry](../IDEAS.md#daily-summary-on-november-30-2026-utc-for-step-2173)

The three receipt intervals recalculate to 10 + 15 + 5 = 30 seconds. The 120-minute target is 7,200 seconds, leaving 119 minutes 30 seconds uncredited. [Reading receipt](../../results/gather_2173_20261130/READING.md)

CHECK_SUMMARY step=2173 info=2 confirmed=2 partly=0 wrong=0 unreachable=0 notfact=0 known=0 ideas=0 new_sound=0 duplicate=0 tested=0 contrad=0 vague=0 best_promise=0 padded=0
