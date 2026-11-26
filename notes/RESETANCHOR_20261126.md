# Reset-anchored six-card moves · Step 1818

The supplied reset produced **zero legal keys in four opened W6 practice decks**. The eight-choice lists missed all 86 planted supports, matching step 1809. No complete readable output appeared. [Grades](../results/resetanchor_1818_20261126/STAGE1.json)

| Opened deck | Planted supports in eight choices | Unique supports proved | Full replays | CPU s |
| --- | ---: | ---: | ---: | ---: |
| Floor English | 0/22 | 0 | 0/1 | 900.66 |
| Floor Finnish | 0/21 | 0 | 0/1 | 900.67 |
| Non-adjacent English | 0/24 | 0 | 0/1 | 900.66 |
| Non-adjacent Finnish | 0/19 | 0 | 0/1 | 900.63 |
| Floor English letter shuffle | Keyless by contradiction | — | 0/1 | 1.74 |

The global support searches capped. All local lists filled with eight choices. The joint row searches capped before recording a candidate table, leaving global uniqueness unresolved. Measured CPU time exceeded the nominal cap by 0.63–0.67 seconds per deck. Pure advance matched 50–66 of the first 72 sightings per deck and 14–30 of 739 from clock 32 onward. In the shuffle, messages 1 and 2 require the same glyph at two different sites immediately after the same first update. [Sightings](../results/resetanchor_1818_20261126/ANCHOR_SIGHTINGS.json) · [Shuffle proof](../results/resetanchor_1818_20261126/SHUFFLE_PROOF.json)

## What an anchor proves

Pure advance preserves phase `(s+t) mod 83` for site `s` at clock `t`. A move at clock `k` touches phase `p` if its support includes `(p-k-1) mod 83`. If two sightings of a glyph have different phases, any split between them needs a touch on the starting phase before the split or on the ending phase after it. Otherwise the forward and backward traces put the same card at different positions at the split. The solver uses every split through 24 updates and five splits for longer windows.

A first touch takes the card off its pure path. Re-entry needs a later move into that path, and a permutation moves its destination as well as its source. Equal phases therefore allow zero or at least two touches, including two occurrences of the same letter-position pair. Exhaustive checks found 23,328 matches with two or more touches. [Soundness](../results/resetanchor_1818_20261126/SOUNDNESS.json)

All windows share one at-most-six support per letter. Short windows also require a path through the selected positions. When the joint projection capped, menus used smaller connected letter groups and an exact-six ranking prior. The row solver shared actual destinations across the nine messages. Only uniquely proved supports could restrict it. Other menu choices guided the search. [Protocol](../results/resetanchor_1818_20261126/STAGE1_PROTOCOL.json)

## Checks and scope

The run began at 05:58:51 UTC on November 26. Four archived keys and one fresh W6 key replayed all nine messages each. Twenty further keys passed all 141,521 clauses and 17,587 paths. Brute force agreed on 165,888 touch windows and 4,152 candidate toy keys. Step 1574 studied first-sighting votes under a narrower law, and step 1806 used bounded reset clauses and held-row lists. [Preflight](../results/resetanchor_1818_20261126/STAGE0.json) · [Overlap](../results/resetanchor_1818_20261126/STAGE0_OVERLAP_FOLLOWUP.json)

Stage 1 used all reset names, reader sites and letters. The 3/4 gate kept Stages 2 and 3 closed. Reset-name errors after voting, release and final solving were unmeasured. No Eye messages were used. Five exports totaling 111,342 bytes remain for replay. [Retention](../results/resetanchor_1818_20261126/RETENTION.json)

| Date | Step | Solver | Model | Known letters | Result | Budget |
| --- | --- | --- | --- | ---: | --- | --- |
| 2026-11-26 | 1818 | Reset trajectories and shared-row SAT | W6, 83 cards, sites and reset supplied | 1,027 | 0/4 replays, 0/86 support hits, shuffle keyless | 900 nominal CPU s per deck, two workers |

NEXT: Test which withheld letters are forced by exact replay on archived W4 practice certificates.
