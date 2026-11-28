# Root census of the Separator16 space move

**The root census recovered neither K24 practice deck.** English exceeded the
carry cap at block 2. Finnish passed the pilot and exceeded the cap at block 3.
The first block alone left 19 English and 14 Finnish masks different from
their planted masks. The sampled refutations in step 1984 did not cover
these surviving possibilities.

## K24 pilot

| Deck | Survivors after blocks 1 → 2 | Root calls, blocks 1 → 2 | Median CPU s per root call, blocks 1 → 2 | New in-cards forced on the planted path, blocks 1 → 2 |
| --- | ---: | ---: | ---: | ---: |
| EN1 | 20 → 2,283 | 256 → 4,607 | .013211 → .047987 | 1 → 3 |
| FI1 | 15 → 51 | 256 → 60 | .014964 → .087945 | 4 → 0 |
| EN1 W4 | 0 → 0 | 256 → 0 | .003376 → — | — |
| EN1 glyph shuffle | 20 → 2,235 | 256 → 4,607 | .013066 → .042961 | — |

Both planted restrictions survived both blocks. The English planted path had
2 then 6 in-cards fixed, and the Finnish path had 7 then 7. Of the 3,840
Finnish block-2 masks, 3,780 contradicted folded memberships or the exact
support size before a native call. None of the 51 survivors gained an in-card
from propagation at that block. English survivors gained up to six.
Neither control produced a key. FI1 passed the threshold of 64, while EN1
and shuffled EN1 exceeded the 256-state carry cap.
[Sealed pilot and force histograms](../results/rootcensus_1986_20261128/STAGE1.json)

## Full census

| Deck | Frontier through last counted block | Total CPU s | Result |
| --- | --- | ---: | --- |
| EN1 | 20 → 2,283 | 398.676 | Capped at block 2 |
| FI1 | 15 → 51 → 1,516 | 233.459 | Capped at block 3 |
| EN1 W4 | 0 throughout 11 blocks | .842 | Exhausted |
| EN1 glyph shuffle | 20 → 2,235 | 384.119 | Capped at block 2 |
| EN1 L1249 | 0 throughout 11 blocks | .881 | Exhausted |
| EN1 wrong crib | 0 throughout 11 blocks | .872 | Exhausted |

Finnish block 3 used 2,870 root calls with a median of .069730 CPU s. Its
planted path survived and gained one in-card, reaching eight fixed in-cards.
No practice survivor fixed all 16 in-cards, and all four controls yielded
zero keys. Both practice caps were frontier caps. The K18 and K12 ladder,
spaces-only diagnostic and fresh plants were gated by the K24 read. The
tracked unsupplied practice read is K36 with jc1966-v2. Stage 2 ended after
1,538.652 awake seconds. The campaign used 1,018.850 CPU seconds across
the practice decks and controls, counting the pilot once.
[Full census](../results/rootcensus_1986_20261128/STAGE2.json) ·
[Tracked row](../results/rootcensus_1986_20261128/TRACKED_ROW.json)

## Method and replay

The root solver saw the opening equality pattern and ciphertext with all key
fields withheld. Coordinates were rotated so the space reader was at zero.
The site order reproduced step 1984's B4, B8 and B12 lists on both decks.
At each block, every mask that agreed with its parent and could still reach
16 in-cards went through one fresh root. The next block inherited the
required and possible memberships. Different surviving prefixes fix different
bits in at least one processed block, so the census can count a whole
overflowing block while carrying at most 256 states. A separate reader can
run once a complete support is fixed.

Intake reproduced the archived Finnish 1,027-character read and both wrong
B8 root refutations, matching the binary and witness hashes. Sixteen
exhaustive toys recovered all 41 legal keys on 22 supports. All 42
support-by-block checks passed across 30 blocks. The synthetic run started at
04:54:15 UTC. It used one native worker with a 6 GiB launch floor and a
2,400 CPU-second budget per deck. The pilot ended after 1,296.229 awake seconds.
[Replay](../results/rootcensus_1986_20261128/STAGE0.json) ·
[Toys](../results/rootcensus_1986_20261128/TOYS.json) ·
[Freeze](../results/rootcensus_1986_20261128/FREEZE.json) ·
[Reproduction](../results/rootcensus_1986_20261128/REPRODUCE.md)
