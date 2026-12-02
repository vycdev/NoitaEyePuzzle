# Check of GATHER_2192 (Codex checker, GPT-6, 2026-12-02 14:32:22–14:36:26 UTC)

## Summary

All nine Information rows are supported by the cited sources.
The New Game Plus script checks the orb-count boundaries and the distance from the mountain marker before playing the cue, setting the flag and calling the transition.
The alchemist callback sets the same flag that eight spell definitions require, and its two branches differ in whether they load a full-health pickup.
The Epilogue 2 warning concerns existing saves, with permanent progress left unspecified. The March 2023 hotfix really does print “Steam Could.”
The Epilogue secrets redaction was already in the record. The New Game Plus hint in that same row adds a distinct fact.
The link to the lore-sheet reward remains unestablished. The gathering note is an incomplete checkpoint with zero separately measured reading minutes and proposes no glyph tests.

## Counts

| | in note | checked | CONFIRMED | PARTLY | WRONG | UNREACHABLE | NOT A FACT | ALREADY KNOWN |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Information | 9 | 9 | 9 | 0 | 0 | 0 | 0 | 1 |

| | in note | checked | NEW AND SOUND | DUPLICATE | ALREADY TESTED | CONTRADICTED | VAGUE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ideas | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| | listed | checked | problems |
| --- | ---: | ---: | ---: |
| Sources | 6 | 6 | 0 |

## Information items

| # | item (short) | verdict | evidence |
| --- | --- | --- | --- |
| F2192-1 | New Game Plus UI hint and redacted secrets | CONFIRMED · ALREADY KNOWN (redaction only) | The March 30 *UI* section says “There's a UI hint to enter New Game+” and gives no trigger or persistence details. The preceding *SECRETS* section is redacted. [Epilogue devlog][epilogue] · [GATHER_2156, F2156-20](../gather/GATHER_2156.md#information) |
| F2192-2 | Pause and Progress menu fields | CONFIRMED | The March 30 *MENUS* section says “Progress menu tracks the most dangerous creature” and separately lists New Game Plus counts and far-away lands in the pause menu. The entries give no secret-language milestone or reset rule. [Epilogue devlog][epilogue] |
| F2192-3 | Miniboss spell drop and unlock changes | CONFIRMED | Under *CREATURES*, “Made a miniboss drop some spells” names no boss. A separate entry says miniboss spell unlocks were moved around. Both are ordinary reward changes with no lore-sheet reference. [Epilogue devlog][epilogue] |
| F2192-4 | New Game Plus flag, sound and transition | CONFIRMED | Lines 22 and 48–52 require fewer than 33 orbs and at least `5 + newgame_n`. Equality with `ORB_COUNT_IN_WORLD` is excluded. Above that boundary, the required count must also be at least `ORB_COUNT_IN_WORLD`. Lines 54–78 use `abs(x − ex) + abs(y − ey) < 32` from the updated entity to the first mountain endpoint, play `event_cues/new_game_plus/create`, set `progress_ngplus` and call `do_newgame_plus()`, in that order. The call site gives no storage lifecycle. [Ending script, lines 19–81][ending-lines] |
| F2192-5 | Four essence flags set `secret_allessences` | CONFIRMED | Lines 39–46 test `essence_fire`, `essence_air`, `essence_water` and `essence_laser` with `and`, then call `AddFlagPersistent`. This block specifies neither a visible reward for the flag nor the caller of the ending script. [Ending script, lines 39–46][essences] |
| F2192-6 | Epilogue 2 save warning | CONFIRMED | The introduction says “your old save games won't survive the update” and advises finishing existing runs first. The official register dates Epilogue 2 to April 8, 2024. The warning leaves permanent unlocks unspecified. [Epilogue 2 devlog][epilogue2] · [Official register][register] |
| F2192-9 | Eight spell definitions use the duplicate flag | CONFIRMED | The eight matching `spawn_requires_flag` fields are at lines 8763, 8800, 8835, 8887, 8937, 8997, 9055 and 9115. Zeta also has `spawn_manual_unlock = true` at line 9117. The alchemist callback adds the same flag at line 31. These declarations and the setter leave later spawn behavior open. [Gun actions][gun] · [Alchemist callback][alchemist] |
| F2192-8 | Alchemist drops and persistent flags | CONFIRMED | Lines 14–32 make four spell item calls in either branch and load the key after the branch. Only the branch without the prior flag loads `heart_fullhp.xml`. The callback then adds `card_unlocked_duplicate` and `miniboss_alchemist`. The callback gives no menu mapping or later-run loot rules. [Alchemist callback][alchemist] |
| F2192-7 | Steam entry counted as a secret | CONFIRMED | Under *BUG FIXES*, the March 11, 2023 post says “Steam Could was counted as a secret in the Progress menu,” with “Could” in the original. It establishes such a classification and leaves the intended membership and persistence unspecified. [March 11 hotfix][hotfix] |

## Ideas

| # | idea (short) | verdict | pointer or reason | promise 1–5 | sharpest prediction | cheapest test, cost |
| --- | --- | --- | --- | --- | --- | --- |
| — | — | — | The note's single placeholder records zero proposed ideas. | — | — | — |

## Sources spot-check

| # | Check |
| --- | --- |
| S2192-1 | Nolla's March 30, 2021 devlog opens with the April 2 hotfix block and contains the claimed Secrets, UI, Creatures, Items, Menus and progress-logging passages. The quoted changes are in the March 30 body. [Epilogue devlog][epilogue] |
| S2192-2 | Nolla's Epilogue 2 post contains the save warning in its introduction and a spell-unlock fix in *BUG FIXES*. The linked official register independently supplies the April 8, 2024 release heading. [Epilogue 2 devlog][epilogue2] · [Official register][register] |
| S2192-3 | The March 11, 2023 post has both the claimed *BUG FIXES* and *GENERAL* sections. The Steam entry is in *BUG FIXES*. [March 11 hotfix][hotfix] |
| S2192-6 | The pinned raw archive file returned HTTP 200 and contains all eight matching definitions, including Zeta's manual-unlock field. [Gun actions][gun] |
| S2192-5 | The pinned raw archive file returned HTTP 200 and contains the complete 33-line death callback. [Alchemist callback][alchemist] |
| S2192-4 | The pinned raw ending script returned HTTP 200 and contains the claimed passages within lines 1–150. The linked WUOTE index lists manifest `90479188171354545` at March 30, 2021 15:59:22 UTC and describes an independent extraction of `data.wak`. [Ending script][ending] · [Archive index][archive] |

Each row points to a distinct body containing the described passages. The six rows include two supporting links, both checked. The cited manifest row in the archive index was consulted. The note lists other definitions reached from that index as unread.

## Padding and counting

The tables contain six source rows, nine Information rows and zero Ideas. That matches the companion step entry. The source rows contain eight distinct URLs when the two supporting links are included. The separate timing checkpoint records zero measured reading minutes. [Step 2192 entry](../IDEAS.md#daily-summary-on-november-30-2026-utc-for-step-2192) · [Reading checkpoint](../../results/gather_2192_20261130/CHECKPOINT.md)

Targeted searches of `EYE_FACTS.md`, `DEV_STATEMENTS.md`, `IDEAS.md`, `research-map.json`, `README.md` and the 61 earlier numbered gathering notes found one direct overlap within the Information rows, the secrets redaction in F2192-1. The count of one known item refers to that partial overlap. The later GATHER_2210 and GATHER_2213 entries echo the hint and hotfix and postdate this note. The aggregate register also confirms the opening's October 2020 statement about new progress displayed at the end of a run. That statement appears outside the Information table. [Prior redaction coverage](../gather/GATHER_2156.md#information) · [Later hint coverage](../gather/GATHER_2210.md#information) · [Later hotfix coverage](../gather/GATHER_2213.md#information) · [Official register][register]

Zero rows look padded. F2192-4 and F2192-5 describe different branches or conditions in one script. F2192-9 checks independent spell definitions, while F2192-8 checks the callback that writes the flag. The negative clauses qualify affirmative evidence within the same rows.

[epilogue]: https://nollagames.itch.io/noita/devlog/240051/noita-epilogue-update
[epilogue2]: https://nollagames.itch.io/noita/devlog/711710/noita-epilogue-2-update
[register]: https://noitagame.com/release_notes/
[hotfix]: https://nollagames.itch.io/noita/devlog/500951/bugfixes-mar-11-2023
[gun]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/90479188171354545/scripts/gun/gun_actions.lua#L8758-L9117
[alchemist]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/90479188171354545/entities/animals/boss_alchemist/death.lua#L1-L33
[ending]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/90479188171354545/entities/animals/boss_centipede/ending/sampo_start_ending_sequence.lua#L1-L150
[ending-lines]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/90479188171354545/entities/animals/boss_centipede/ending/sampo_start_ending_sequence.lua#L19-L81
[essences]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/Builds-data-contents/90479188171354545/entities/animals/boss_centipede/ending/sampo_start_ending_sequence.lua#L39-L46
[archive]: https://github.com/WUOTE/noita-builds-data/blob/c9b2e8f532cd8c71408e22fb3695fb2125db2fab/README.md#L35

CHECK_SUMMARY step=2192 info=9 confirmed=9 partly=0 wrong=0 unreachable=0 notfact=0 known=1 ideas=0 new_sound=0 duplicate=0 tested=0 contradicted=0 vague=0 best_promise=0 padded=0
