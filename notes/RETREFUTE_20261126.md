# Return constraints for wrong reader sites · Step 1849

**The refuter ruled out none of the wrong reader sites on the 840-letter practice deck.** The true E site at 7 survived, and all 79 wrong sites reached the search cutoff. The E/T split removed zero bits. The glyph-shuffled control rejected all 80 E sites. The power rule kept both 720-letter English misses and their Finnish control out of the reader. Zero new readable text appeared. [Power decision](../results/retrefute_1849_20261126/STAGE2.json) · [Reader disposition](../results/retrefute_1849_20261126/STAGE3.json)

| Date | Step | Solver and version | Known letters and result | Budget |
| --- | ---: | --- | --- | --- |
| 2026-11-26 | 1849 | 83-card L1249, `rr1849-v1` against the reader frozen at `c97c7f58c` | 840 supplied. 0/79 wrong E branches refuted, true branch retained. Shuffle 80/80 refuted. 720 reader gated. | 4.9 awake s per SAT call, target 5 CPU s per branch. Pair propagation up to 80 CPU s per deck. The conditional 1,200 reader CPU s per 720-letter deck was unused. |

## Constraint and validation

Step 1849 adds timed first- and last-touch bounds for partial 83-card layouts to earlier work on complete 29-card layouts and return-based ranking. The pinned 840-letter archive key replayed all 1,027 glyphs in both directions across nine messages. [Pins](../results/retrefute_1849_20261126/STAGE0.json) · [Pushed freeze](../results/retrefute_1849_20261126/PROTOCOL.json)

Starting from site `p`, a glyph that escapes every move reaches `p − g` modulo 83 at a return of gap `g`. If the endpoint sites disagree with that displacement, the forward ray must hit the support of the first move that changes the glyph’s position. The backward ray must hit the support of the last such move. Both rays use the same fixed support for each letter. The SAT formula enforces the identity, three-cycle and two-swap shapes and joins exact card paths for gaps up to 12. It uses returns within contiguous supplied portions of individual messages. [Implementation](../scripts/rr1849_refuter.py)

Exhaustive key enumeration across 360 layouts on 7-, 9-, 11- and 13-card toys kept all 48 feasible layouts and rejected all 312 infeasible layouts. Eight full-size English and Finnish layouts at 840 and 720 letters survived with checked legal witnesses, including two previously certified ciphertext-equivalent witnesses and one planted key resliced to 720. The 48 randomly chosen legal site changes all capped. Propagation over all 3,671 spacing-legal single-site changes rejected 36. All 36 violated the same forced A-to-R return after two identity moves, repeated across three Finnish openings. [Toy audit](../results/retrefute_1849_20261126/STAGE1_TOYS.json) · [Practice audit](../results/retrefute_1849_20261126/STAGE1.json)

## 840-letter branch sweep

| Input | E sites refuted | Survivors | Mean / max CPU s per E site | E/T pairs refuted |
| --- | ---: | ---: | ---: | ---: |
| Practice | 0/80 | 80 capped | 4.795 / 5.075 | 0/6,162 |
| Within-message glyph shuffle | 80/80 | 0 | 0.161 / 10.378 | 6,162/6,162 |

The true pair was E at 7 and T at 80. Pair propagation on the practice deck took 0.679 CPU seconds. The shuffle’s pair closures were inherited from the single-site certificates. A separate proof replay checked all 80 shuffle refutations and 96,375 proof additions. The slowest shuffle branch included proof checking. The practice-deck caps leave key existence unresolved for its wrong branches. [Practice census](../results/retrefute_1849_20261126/STAGE2_CONTROL.json) · [Shuffle census](../results/retrefute_1849_20261126/STAGE2_SHUFFLE.json)

The run started at 15:06:44 UTC and reached the power decision after 1,648.4 awake seconds. Initial discovery listed filenames under `results/`. Subsequent content reads used named synthetic packets and receipts. The two proof streams are retained for replay of this baseline. The owner recovery gate remains unused. [Closeout](../results/retrefute_1849_20261126/CLOSEOUT.json)

NEXT: Test a shared-reset glyph-position matching bound on partial reader layouts on a fresh 840-letter practice deck.
