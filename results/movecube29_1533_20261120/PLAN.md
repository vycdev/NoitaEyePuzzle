# MOVECUBE29 freeze · step 1533

This is a synthetic Tier 1 development test of L1249 at 29 cards with the floor readers supplied. The two archived misses, one hit, paired suffix shuffle and three previously generated English development plants are fixed in [Stage 0](STAGE0.json). All roots have nine messages and 1,027 characters. The opened 391-letter cases use prefixes 37, 39, 45, 38, 52, 47, 45, 45 and 43. The graded EN1 has one additional character per message. The three existing development seed pairs are pinned through the retained step 1529 seed file. No fresh planting or actual puzzle input is part of this test.

| Root | Role | Known | Five most frequent symbols in rank order |
| --- | --- | ---: | --- |
| 391 opened EN0 | Miss and pilot | 391 | space 76, e 58, h 24, a 23, t 23 |
| 400 graded EN1 | Miss | 400 | space 72, e 38, o 32, t 30, a 27 |
| 391 opened EN1 | Hit | 391 | space 72, o 44, e 38, r 29, i 23 |
| 391 suffix shuffle | Control | 391 | space 76, e 58, h 24, a 23, t 23 |
| dev-en0 | Development | 391 | space 82, h 39, e 36, o 26, t 26 |
| dev-en1 | Development | 391 | space 79, e 47, s 47, t 32, a 24 |
| dev-en2 | Development | 391 | space 72, e 39, h 33, o 27, a 26 |

Counts come solely from each supplied prefix. Ties use the frozen alphabet `abcdefghijklmnopqrstuvwxyz ` in that order. T assumes the existing identity, 3-cycle or two-swap selector. M assumes the existing arc literals for one entire move row. The driver emits the same E+P clauses and phases and passes the pins on each limited SAT call. The shuffle gets oracle pins from the planted key of its unshuffled parent. Frozen references are the [1525 pipeline](../known391_1525_20261120/FREEZE.json), [1529 root audit](../misstrace29_1529_20261120/ROOT_FEATURES.json) and [1493 engine freeze](../known25_1493_20261120/FREEZE.json). The retained prior counts are hash-checked; the experiment uses the frozen C1 scoring assets.

## Pilot and oracle ladder

Start with a single unbranched M3 pilot on 391 opened EN0, seed 1533001. The fixed ladder uses one search with seed 1409 at every combination of T and M, k = 1, 2, 3 and 5, and the first four roots above. Every job has 600 awake seconds including startup and up to 400 distinct certificates. The pilot is separate from the ladder. Record the first timely legal certificate, best character count and C1's independent pick. A rung qualifies if any legal certificate matches at least 1,007 of 1,027 and its key exactly re-encrypts all nine messages. Report the smallest observed per-root and common k for each pin kind, with the separate C1 minima. If neither miss qualifies at M5, stop before the remedy.

## Conditional answer-free split

Open this stage only if both misses qualify at the same T rung with k at most 3 and the M5 stop rule has not fired. Use the smallest such k. Enumerate the entire Cartesian product of the three types for that many prefix-ranked symbols in identity, 3-cycle, two-swap order. Every child gets 2,400 / 3^k awake seconds, seed 1409 and the same per-child 400-text cap. Pool all timely, memory-eligible, physically verified certificates and deduplicate before applying unchanged C1. Cube creation uses solely the prefix counts and type menu. The unmodified 1498 union on each development plant runs lazy B and E+P, 1,200 awake seconds and 400 texts per arm, with the archived watchdog admission and unchanged C1. Use the archived union endpoints for the two known misses.

Success on the complete panel requires at least two C1 rescues in total across the known misses and the development plants, zero wrong C1 picks, a silent shuffle and preservation of every union recovery. A development rescue requires a completed comparator that did not make a qualifying pick. A qualifying pick matches at least 1,007 characters and re-encrypts all nine messages. Silence means zero candidates over the frozen readability floor and no C1 pick; raw legal counts are reported as well. A partial panel cannot pass.

## Resource and run order

Two worker slots, 4 GiB RSS per child, a 6 GiB free-disk launch floor, 25 awake minutes for Stage 0, and 180 awake minutes overall, with four minutes reserved for closeout. Run the two misses through k = 3 first. Give the M5 stop test priority among k = 5 cells. If the remedy opens, reserve its core budget for the two misses, shuffle and dev-en0 with its comparator, and backfill the remaining ladder before the optional development roots. Drop the extra shuffle repeat first, additional development roots beyond dev-en0 second, and the k = 5 rung last. The named panel contains two additional plants beyond dev-en0. No further plant or control seed has been supplied. Each launched job is reaped by its own watchdog, with no signals to other processes. Checkpoint before and after each stage and on every completed ladder or cube child.

Run `~/eyeloop/venv/bin/python -B scripts/mc1533_stage0.py` and then `~/eyeloop/venv/bin/python -B scripts/mc1533_run.py` after this plan reaches origin/main. Root re-exports use the archived binary and byte-exact prefix inputs. The re-export receipts include volatile time and RSS fields. The stage check matches the original full E+P clause counts and verifies physical replay.
