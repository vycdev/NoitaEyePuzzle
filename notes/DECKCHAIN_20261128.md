# Starting deck from coincidences · Step 2006

**The coincidence search did not rebuild a Separator16 deck closely enough to try the reader.** 0/4 sheets passed the combined score and distance rule. The closest deck was 67 transpositions away. 3/4 plants beat the stronger optimized control. The reader stayed gated, with 0/4 plants attempted and zero readable text. [Pilot](../results/deckchain_2006_20261128/STAGE1.json) · [Reader checkpoint](../results/deckchain_2006_20261128/STAGE2.json)

| Practice sheet | Optimized score | Planted deck score | Final transpositions | Closest checkpoint |
| --- | ---: | ---: | ---: | ---: |
| English 1 | 2,827,980 | 1,770,226 | 73 | 72 |
| English 2 | 2,835,693 | 1,928,397 | 71 | 68 |
| Finnish 1 | 2,859,240 | 1,897,142 | 67 | 67 |
| Finnish 2 | 2,942,447 | 1,881,142 | 69 | 69 |
| English matched shuffle | 2,795,685 | — | — | — |
| Finnish matched W4 | 2,828,767 | — | — | — |

The English shuffle preserved the opening tree, each body's glyph counts and zero adjacent repeats. Finnish W4 used the same text, starting deck and readers as Finnish 1. All six outputs were sealed before grading. The pilot used 1,797.049 process CPU seconds across two workers. dr2003-v1 at baa324048 matched origin and was selected with deck repair enabled. The 900-CPU-second reader stage stayed closed with zero reader CPU seconds. [Seal](../results/deckchain_2006_20261128/STAGE1_SEAL.json)

The eight known-key sheets exposed the scoring failure before the freeze. Their true decks scored 35.2–53.2% of the best tested values without the phase cap and 59.8–69.7% with it. All eight missed the 98% score diagnostic. The capped score was frozen and pushed at `91bedd933` before drawing the four held-out pilot plants. The two oracle passes used 416.236 search CPU seconds. [Uncapped check](../results/deckchain_2006_20261128/STAGE0_UNCAPPED.json) · [Final oracle](../results/deckchain_2006_20261128/STAGE0.json)

## Advance and rotating-frame model

Every body resets to `D_0`. At zero-based time `t`, a letter `l` emits `D_t(r_l)`. After an ordinary letter, `D_{t+1}(d)=D_t(d+a)`. A space leaves `D_{t+1}(d)=D_t(M(d)+a)`, where `M` pulls each destination from its source after the advance and moves exactly 16 sites. All positions are modulo 83. In stationary coordinates `F_t(x)=D_t(x-at)`, ordinary steps leave `F` unchanged. A space replaces `F_{t+1}(x)` with `F_t(M(x-a(t+1))+a(t+1))`. A glyph untouched by earlier spaces reads at `D_0^{-1}(g)-at`.

For every nonzero `a`, the affine change `f(d)=a^{-1}d+b` takes `d+a` to `f(d)+1`, sends each reader to `f(r_l)`, and conjugates the space move to `fMf^{-1}`. It preserves the full trajectory, emission sequence, 16 moved sites, and the no-double conditions relative to the advance. The 1,910 toy gauge replays, eight full-size key checks and 72 planted-distance checks agreed. Step 2003's withheld-advance enumeration checks 82 equivalent physical relabelings of the same unit key. A supplied physical deck, as in its repair ladder, fixes the labels and changes what can be varied. [Oracle](../results/deckchain_2006_20261128/STAGE0.json)

The ledger had no exact repeat. Earlier searches used Eye columns (1156 and 1183), a frame audit (1531), geometric decks (1998) or letter frequencies (1942).

The search pooled `D_0^{-1}(g)-t` across the nine unit-advance bodies, counted each shared-prefix cell once, and downweighted late cells. Each phase's mass was capped at one twenty-seventh of the total to limit the influence of concentrated fits. A proposal updates the contributions of just the swapped or moved glyphs. Each fit used 24 random starts and 12 perturbed incumbents. [Protocol](../results/deckchain_2006_20261128/PROTOCOL.json)

| Solver and family | Known letters | Starting deck and advance | Chained reads | Budget per sheet |
| --- | ---: | --- | --- | --- |
| dc2006-v1 + dr2003-v1 (gated), Separator16 | 0 | Both withheld | 0/4 observed, 0 attempted | 300 deck-search CPU s, 900 reader CPU s, two workers |

The awake clock started at 09:42:10 UTC. The pilot checkpoint was 2,666.627 awake seconds later. The inputs were synthetic bodies with archived framing. This was a feasibility test for the crib-free path in eh1991-v1. The owner recovery panel had zero trials. The local retention manifest lists 2.97 MiB of binaries, public source copies, packets, evaluator answers and sealed outputs. The protocol, seeds, recovered decks and grades are tracked. [Retention](../results/deckchain_2006_20261128/RETAINED.json) · [Reproduction](../results/deckchain_2006_20261128/REPRODUCE.md) · [Tracked row](../results/deckchain_2006_20261128/TRACKED_ROW.json)

NEXT: Test exact recovery of the starting deck on fresh synthetic sheets with the space times supplied and the 16-card move withheld.
