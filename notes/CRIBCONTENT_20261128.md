# How much opening information does Separator16 need? · Step 1976

**Spaces alone recovered both development decks at 24 and 18 opening cells per message.**
Both 12-cell searches capped without a key.
Each read recovered all 1,027 characters after a single ordinary-letter renaming and
re-encrypted all nine messages exactly. The space move was supplied. The space site,
ordinary reader sites and reset deck were inferred. The supplied move makes this a
ceiling for what the method could do on the puzzle.

| Cells per message (distinct tree cells) | EN1 | FI1 |
| --- | --- | --- |
| 24 (107) | Read · 0.059 CPU s · 1 node · 1 key · 1 replay class | Read · 14.277 CPU s · 14 nodes · 27,736 keys · 1 replay class |
| 18 (69) | Read · 13.134 CPU s · 491 nodes · 1 key · 1 replay class | Read · 210.715 CPU s · 7,756 nodes · 27,736 keys · 1 replay class |
| 12 (39) | Capped · 1,200.000 CPU s · 41,409 nodes · 0 keys · 0 classes observed | Capped · 1,200.000 CPU s · 46,146 nodes · 0 keys · 0 classes observed |

Each case selected its first legal representative, using neutral scores. The
27,736 Finnish key representatives share one plaintext class. K12 left 48
English and 83 Finnish space sites unresolved, with roughly 96% of CPU spent
tracing glyph paths. The C-half anatomy rung was gated because the spaces-only K24 pilot
read both decks. [Freeze](../results/cribcontent_1976_20261128/FREEZE.json) ·
[K24](../results/cribcontent_1976_20261128/K24.json) ·
[K18](../results/cribcontent_1976_20261128/K18.json) ·
[K12](../results/cribcontent_1976_20261128/K12.json)

The baseline matched 56 nodes and witness SHA-256
`ef520137292afb7e5ee8d75acb647b4567082affce4ee778ca183327f44ebaae`.
C-full matched the baseline and four toys byte for byte in the witness stream,
with identical verdicts and node counts. C-space and C-half matched 144
exhaustive checks at K0, K2 and K5 on 24 toys. All planted keys survived,
24 shifted toy schedules exhausted keyless, eight renamings preserved the
counts, and four supplied keys replayed 36 messages. The unknown opening
cells carry ordinary-letter domains. The supplied motion maps reset candidates
to physical reads, so branching on a reset position can determine those
letters up to renaming. [Validation](../results/cribcontent_1976_20261128/STAGE1.json)

## Controls and fresh plants

Both W4, both L1249, both post-fork shuffles and both wrong schedules
exhausted keyless in 0.002–34.357 CPU seconds. The wrong schedules shifted
one space within the crib on each of the nine bodies and agreed at shared
cells. [Controls](../results/cribcontent_1976_20261128/CONTROLS.json)

**4/4 fresh K18 plants read**, each with 1,027/1,027 characters aligned and
exact replay. All four matched shuffles exhausted keyless in 0.014–7.082 CPU
seconds. This passes the opened feasibility threshold. The shuffle for EN2
preserved its 19 adjacent repeats.

| Fresh deck | CPU seconds | Nodes | Keys | Replay classes |
| --- | ---: | ---: | ---: | ---: |
| EN1 | 9.416 | 314 | 1,485 | 1 |
| EN2 | 1.210 | 45 | 13 | 1 |
| FI1 | 59.141 | 558 | 83,532 | 1 |
| FI2 | 753.288 | 23,775 | 235,962 | 2 |

[Fresh plants](../results/cribcontent_1976_20261128/FRESH.json) ·
[Shuffles](../results/cribcontent_1976_20261128/FRESH_SHUFFLES.json) ·
[Seeds](../results/cribcontent_1976_20261128/FRESH_SEEDS.json)

## Wrong-schedule throughput

Eight of ten near misses exhausted keyless. The Finnish one-space shift
and one-space removal capped at 240 CPU seconds. No wrong schedule produced
a legal key. The median was 0.097 CPU seconds overall and 0.032 among
exhaustions. Including caps gives **57.1 guesses screened and 45.6 exhausted
rejections per CPU hour**. At that measured rate, two workers running for
48 hours would screen about 5,477 guesses and exhaust about 4,381. The step
1967 K18 50% / 90% lists need 16.14M / 363.44M Finnish guesses or 5.35B /
102.91B English guesses. The projection uses these ten synthetic near
misses. [Edits](../results/cribcontent_1976_20261128/NEAR_PLAN.json) ·
[Timings and arithmetic](../results/cribcontent_1976_20261128/STAGE5.json) ·
[Step 1967 census](OPENSCHED_20261128.md)

UTC start was November 28 at 01:01:59. Witness verification finished after
62.3 awake minutes. All inputs were synthetic. The source, freeze, seeds
and receipts are tracked. The binaries, inputs, logs and all witness streams
remain locally for replay, at 179 MiB after lossless compression removed
1.34 GB of duplicate raw streams. [Closeout](../results/cribcontent_1976_20261128/CLOSEOUT.json) ·
[Reproduction](../results/cribcontent_1976_20261128/REPRODUCE.md)
