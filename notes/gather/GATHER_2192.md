# Gathering 2192 · How Noita acknowledges progress

Nolla says new progress is displayed after a run.
A later update added a hint for entering New Game Plus and expanded the progress menu.
A dated game script sets a persistent flag and plays a sound in a qualifying New Game Plus transition.
The connection between the lore sheet's secret-language reward and these examples is unestablished.
No readable Eye text appeared.

Lane 1, Tier 1. **Incomplete reading checkpoint:** the required 120 minutes of separately measured active reading have not been reached. This is not a completed source pass.

## Sources

| ID | Distinct body and date; passage read 2026-11-30 UTC |
| --- | --- |
| S2192-1 | Nolla, [Epilogue update](https://nollagames.itch.io/noita/devlog/240051/noita-epilogue-update), March 30, 2021, with April 2 hotfix at top. Read secrets, UI, creature, item, menu and progress-logging entries. |
| S2192-2 | Nolla, [Epilogue 2 update](https://nollagames.itch.io/noita/devlog/711710/noita-epilogue-2-update), April 8, 2024 per [official release notes](https://noitagame.com/release_notes/). Read introduction and general and bug-fix entries on saves and spell unlocks. |
| S2192-3 | Nolla, [March 11, 2023 hotfix](https://nollagames.itch.io/noita/devlog/500951/bugfixes-mar-11-2023). Read bug-fix and general sections. |
| S2192-6 | Nolla game data, [gun action definitions](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/90479188171354545/scripts/gun/gun_actions.lua), entries naming `card_unlocked_duplicate` in the same March 30, 2021 manifest. |
| S2192-5 | Nolla game data, [alchemist death definition](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/90479188171354545/entities/animals/boss_alchemist/death.lua), complete script from the same March 30, 2021 manifest. |
| S2192-4 | Nolla game data, [ending sequence](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/90479188171354545/entities/animals/boss_centipede/ending/sampo_start_ending_sequence.lua), lines 1–150. The [archive index](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md) associates manifest 90479188171354545 with March 30, 2021 15:59:22 UTC. This is an independently hosted extraction, not Nolla's own archive. |

## Information

| ID | Source, read date and brief exact excerpt | Finding and relevance |
| --- | --- | --- |
| F2192-1 | S2192-1, 2026-11-30: “There's a UI hint to enter New Game+”. | Nolla describes an in-game hint; the same notes redact the secrets section. This entry alone specifies neither the exact trigger nor its persistence. |
| F2192-2 | S2192-1, 2026-11-30: “Pause menu displays NG+ counts” and “Progress menu tracks the most dangerous creature”. | The stated interface shows a mode count and a separate creature record. The notes do not identify a secret-language milestone or describe reset behavior. |
| F2192-3 | S2192-1, 2026-11-30: “Made a miniboss drop some spells” and “Moved miniboss spell unlocks around”. | Optional bosses can have concrete spell rewards; the note leaves that miniboss unnamed and does not tie the drop to the sheet. |
| F2192-4 | S2192-4, 2026-11-30: `newgame_orbs_required = 5 + newgame_n` and `AddFlagPersistent( "progress_ngplus" )`. | In this script, a qualifying orb-count branch and distance under 32 from the mountain endpoint calls the persistent flag, plays the New Game Plus sound and invokes the transition. The complete boolean condition also has the `ORB_COUNT_IN_WORLD` boundary and an upper bound of fewer than 33; do not reduce it to the formula alone. The code names a persistent flag; its storage lifecycle is not independently established by this read. |
| F2192-5 | S2192-4, 2026-11-30: `AddFlagPersistent( "secret_allessences" )`. | The ending script sets this named flag when four named run flags, fire, air, water and laser, are all true. The text does not show a corresponding visible award or establish what starts this script. |
| F2192-6 | S2192-2, 2026-11-30: “old save games won't survive the update”. | Nolla warned that existing saves would not survive this 2024 update. This statement does not specify whether permanent progress is included in “save games”; do not generalize it into a reset rule. |
| F2192-9 | S2192-6, 2026-11-30: `spawn_requires_flag = "card_unlocked_duplicate"`. | The Alpha, Gamma, Tau, Omega, Mu, Phi, Sigma and Zeta definitions name the same flag that the alchemist callback sets. Zeta also declares a manual unlock; these definitions alone do not show the engine consumer or guarantee an item will spawn in a later run. |
| F2192-8 | S2192-5, 2026-11-30: `HasFlagPersistent( "card_unlocked_duplicate" )` and `AddFlagPersistent( "miniboss_alchemist" )`. | On the death callback, both branches create four spell items and the key; only the branch without the prior duplicate flag also loads a full-health pickup. The callback then adds two persistent flags. This script alone does not establish how the flags are displayed or prove a later-run loot pool. |
| F2192-7 | S2192-3, 2026-11-30: “Steam Could was counted as a secret in the Progress menu”. | The maker's bug-fix wording independently confirms a secrets count or classification in the progress interface; it does not supply the intended set of secrets or the relevant persistence rules. |

## Ideas

| ID | Origin | Prediction about glyphs | Future test and cost |
| --- | --- | --- | --- |
| — | None | No source provides a specific independent prediction about published glyphs. | None proposed. |

## Already covered

The 1.0 launch body was already credited in [GATHER_2156](GATHER_2156.md); its October 15, 2020 note says “New progress is displayed at the end of a run”. The unnamed arcane action, February 2020 secret reward, lore sheet, and the museum interview from 23:24 through its end are covered in [GATHER_2164](GATHER_2164.md). The developer's November 2020 statement about mods and progress is in [GATHER_2156](GATHER_2156.md). The 2023 DiGRA paper's introduction, research project, streaming and conclusion were read in [GATHER_2176](GATHER_2176.md). The sheet's own date, author and relationship to a particular feature remain unknown.

## Found, not read

The [archived build index](https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md) locates other game definitions. The current [localization CSV](https://github.com/ipeterov/noita-progress/blob/master/common.csv) was located but not read. A [community code commentary](https://noita.wiki.gg/wiki/New_Game_Plus/Code_Breakdown) is a locator and is not used as evidence for the dated 2021 build. Later Hapatus, Grimrock II and Druidstone bodies remain unread.

## Checkpoint and limits

See [timing and next passage](../../results/gather_2192_20261130/CHECKPOINT.md). No experiment, Eye input, sealed or private material, game, solver or key fit was opened or run.
