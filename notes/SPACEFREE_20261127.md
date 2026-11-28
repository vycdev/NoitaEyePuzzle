# Separator16 with the space site withheld · Step 1965

**Yes. With only the space move supplied, both development decks read
1,027 of 1,027 synthetic characters at 12 opening letters per message,
or 39 distinct opening-tree cells.** Agreement uses one shared renaming
of ordinary letters outside the crib. Each selected key re-encrypts all
nine messages exactly. At K12, **18 of 20 near misses exhausted keyless**
with a median of 0.074 CPU seconds among exhaustions. Two capped at 240
CPU seconds, and no wrong crib produced a key.

The solver assigns space one reader variable, so known space positions
constrain that site along with the reset and the other readers. It
propagates those constraints to a fixed point before branching in ascending
space-site order. Known spaces still trigger the supplied move.

| Opening letters per message | Distinct cells | EN1 | FI1 |
| ---: | ---: | --- | --- |
| 24 | 107 | Read, 0.036 CPU s, 1 node, 1 key, 1→1 space sites | Read, 13.157 CPU s, 1 node, 27,736 keys, 1→1 space sites |
| 12 | 39 | Read, 1.668 CPU s, 56 nodes, 1 key, 3→1 space sites | Read, enumeration capped at 1,200 CPU s, 100,860 nodes, ≥27,736 keys, 83→6 space sites |
| 9 | 24 | Capped, 1,200 CPU s, 45,579 nodes, 0 keys, 82→82 space sites | Capped, 1,200 CPU s, 38,604 nodes, 0 keys, 83→83 space sites |

Space-site counts are after root propagation and at stop. The final count
includes sites with a verified key and unresolved sites. At K12 EN1 and
FI1 found their first keys in 0.210 and 221.749 CPU seconds. FI1 ended with
one key-bearing site and five unresolved sites. The raw names matched
906 and 1,006 characters at K12 before aligning uncribbed letters. The K9
caps leave the tested model open at that rung.
[Ladder](../results/spacefree_1965_20261127/STAGE2.json) ·
[K24](../results/spacefree_1965_20261127/K24.json) ·
[K12](../results/spacefree_1965_20261127/K12.json) ·
[K9](../results/spacefree_1965_20261127/K09.json)

## Controls and fresh decks

All eight K12 controls finished without finding a key. Both W4, both
L1249, both wrong-language cribs and the EN1 shuffle exhausted. The FI1
shuffle capped at 600 CPU seconds after 25,445 nodes with 41 space sites
unresolved. The frozen within-budget no-key rule passed.
[Controls](../results/spacefree_1965_20261127/CONTROLS.json)

All four fresh decks read 1,027/1,027 and exhausted with one plaintext
pattern after uncribbed renaming. All four matched shuffles exhausted
keyless in 0.073–19.524 CPU seconds. This passes the opened feasibility
rule of three reads out of four.

| Fresh K12 deck | CPU seconds | Nodes | Keys |
| --- | ---: | ---: | ---: |
| EN1 | 26.857 | 909 | 145 |
| EN2 | 23.993 | 938 | 160 |
| FI1 | 29.127 | 1,009 | 10,555 |
| FI2 | 27.067 | 585 | 23,153 |

The fresh wrapper initially inherited a zero-adjacent-repeat assertion.
Generation stopped before any solver case launched. The pushed correction
used step 1941's original handling and reused all four pushed seeds. EN1
had 14 adjacent repeats, which its shuffle preserved by row. The other
three draws had zero.
[Fresh results](../results/spacefree_1965_20261127/FRESH.json) ·
[Shuffles](../results/spacefree_1965_20261127/FRESH_SHUFFLES.json) ·
[Seeds](../results/spacefree_1965_20261127/FRESH_SEEDS.json) ·
[Generator correction](../results/spacefree_1965_20261127/FRESH_GENERATOR_CORRECTION.json)

## Near misses

All 20 planned variants ran, including 18 that preserved the opening
tree. EN1 exhausted 10/10 at a median of 0.530 CPU seconds. FI1 exhausted
8/10 at a median of 0.013 seconds. Its three single-letter variants took
119.216 seconds or capped at 240 seconds. The pooled median implies
about 48,875 rejections per CPU hour at that individual cost. Measured
throughput including both caps was **104 exhausted wrong guesses per CPU
hour**. [All variant timings](../results/spacefree_1965_20261127/NEAR_CASES.md) ·
[Edit plan](../results/spacefree_1965_20261127/NEAR_PLAN.json)

## Validation and closeout

Intake reproduced the two K12 reads and one keyless control with matching
witness digests and 19, 1,564 and 3 nodes. Exhaustive search matched all
72 correct-crib toy runs and 24 wrong-crib runs. Every planted toy key
survived. Eight ordinary-letter renamings preserved verdicts and counts,
and four full keys replayed 36 messages. Two toy text counts exceeded the
native reporting ceiling and were reconstructed from the witnesses.
[Intake](../results/spacefree_1965_20261127/STAGE0.json) ·
[Toy checks](../results/spacefree_1965_20261127/STAGE1.json)

UTC start was November 27 at 22:49:56. The stages took 72.0 awake minutes
with at most two workers. Lossless compression kept all witnesses and
left about 119 MiB of local binaries, inputs, logs and witnesses for replay.
The frozen rules, seeds and near-miss generator are tracked. Every case
used synthetic practice data.
[Freeze](../results/spacefree_1965_20261127/FREEZE.json) ·
[Closeout](../results/spacefree_1965_20261127/CLOSEOUT.json) ·
[Reproduction](../results/spacefree_1965_20261127/REPRODUCE.md)
