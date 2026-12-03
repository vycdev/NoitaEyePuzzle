# W010 — Find squares and test the private-hold obstruction (Codex worker, GPT-6.2 Sol, 2026-12-03T08:19:08Z–2026-12-03T08:24:16Z UTC)

## Result
Across nine Eye bodies, the scan found no adjacent identical blocks of any length.
It found no adjacent blocks with the same glyph counts at half-lengths three through eight, and no `ABAB`.
The private-hold rule forbids `ABAB` under the declared timing. The shared-hold control produced it.
The Eye data satisfy all three restrictions and therefore leave all three proposals open on this test.

## Test as fixed before running

Protocol recorded at 2026-12-03T08:21:33Z, before opening either derived Eye input or running controls.

- Use the published forward trigram values in `data/derived/trigrams.csv`. Cross-check all raw values against `data/derived/messages.json`. Use E1,W1,E2,W2,E3,W3,E4,W4,E5 and remove only raw index 0 from each panel. Use zero-based body starts and half-open ranges. Compare adjacent arms entirely within a body, including arms ending at its last cell.
- At every legal start, compare literal arms for half-length `h=2..floor(n/2)` and compare sorted arms for `h=3..8`. Count all multiset matches and mark those with a different order. Check distinct-letter `ABAB` separately at every four-cell start. Recount adjacent doubles as a framing check for the already known `h=1` case. For each kind keep counts by body and half-length, smallest `h`, and the first coordinate in panel/start/half-length order. Check the full hit coordinates with a second implementation using lag comparisons and multiplicity counters.
- The private-hold model has a main ring of at least two slots, one fixed reader site per source letter, and one stationary holding slot unique to each letter. All cards have globally distinct glyphs. At each step read and emit the card at the letter's site, swap that site with its private hold, then move every ring card from `i` to `i+1` modulo the ring size. The holds stay fixed and the whole body uses this rule. Reader sites may coincide.
- Verify the implication on every four-letter input word and every reader map, for 2–5 ring slots and 1–3 source letters. Use a canonical distinct-card order since relabelling cards commutes with the updates and preserves all equality tests. Compare a physical deck simulator with an independent reverse trace of emitted card positions. The private control must emit no adjacent double, must exhibit `ABA` at least once, and every `ABA` must have equal first and second source letters with the third reader one advance beyond their reader. It must emit no distinct-letter `ABAB`. Over the same map and word menu, replacing all private holds with one shared hold must allow a distinct-letter `ABAB`; confirm that a sole private hold on a one-site ring also allows it.
- Check the scanners on every length-0-through-8 string over three arbitrary labels and on known fixtures for a literal `ABAB`, a reordered multiset match, an equal-set/unequal-multiplicity decoy, a split-panel `ABAB` decoy, and a square of half-length 8 ending at the last cell. These are deterministic controls. No draws, p-values or claims of enrichment.
- A replayed literal square falsifies literal square-freeness. A replayed multiset square falsifies the corresponding hard multiset ban, with a reordered match distinguishing the predicates. An `ABAB` witness falsifies the private-hold model only if its timing implication passes the proof and controls. Zero witnesses establishes compatibility with the tested predicate. An all-zero screen with passing controls is `NOTHING`; an incomplete scan or a failed control leaves the affected conclusion `UNCLEAR`. No key fitting, plaintext trial or recovery gate is part of this test.

The ledger and map search found the already-known `h=1` result, lag-two returns, and adjacent matches under other rules. Fact 38's `ABA` returns can occur without `ABAB`. The earlier shared-hold exclusion concerns a common reserve and conditional suffix constraints. The research brief's failed interior squares are commuting squares of maps. The queued census concerns adjacent literal glyph blocks, adjacent bags of glyphs and the obstruction for a private reserve. [Gather 2237, I2237-14 and I2237-18](../gather/GATHER_2237.md#ideas), [Check 2237](../check/CHECK_2237.md), [Gather 2162, I2162-2](../gather/GATHER_2162.md#ideas), [Check 2162](../check/CHECK_2162.md), [Shared hold](../SHIFTED_HOLDSWAP.md), [Commuting squares](../COMMUTE_20261107.md)

## What was run

`python3 -B scripts/work/W010/square_screen.py` with Python 3.9.6. Started at 2026-12-03T08:22:57Z and returned at 2026-12-03T08:22:59Z. The script measured 1.329 s for the controls and 0.108 s for the Eye scan and replay. It reused the validated CSV reader in `scripts/fa2101_glyphs.py`. The two published tables agreed on all 1,036 raw glyph values, including the nine discarded framing glyphs. One process completed the full fixed menu. [Script](../../scripts/work/W010/square_screen.py), [Receipt with input hashes and counts](../../results/work/W010/square_screen.json)

## Results

| Panel | Body cells | Literal arms tested, `h≥2` | Multiset arms tested, `h=3…8` | Distinct `ABAB` starts tested |
| --- | ---: | ---: | ---: | ---: |
| E1 | 98 | 2,304 | 528 | 95 |
| W1 | 102 | 2,500 | 552 | 99 |
| E2 | 117 | 3,306 | 642 | 114 |
| W2 | 101 | 2,450 | 546 | 98 |
| E3 | 136 | 4,489 | 756 | 133 |
| W3 | 123 | 3,660 | 678 | 120 |
| E4 | 118 | 3,364 | 648 | 115 |
| W4 | 119 | 3,422 | 654 | 116 |
| E5 | 113 | 3,080 | 618 | 110 |
| **Total** | **1,027** | **28,575** | **5,622** | **1,000** |

Every panel and tested half-length had zero hits in both scans, including zero reordered multiset hits. There was no smallest matching half-length or first witness coordinate for any kind. The framing check also reproduced zero doubles in 1,018 within-body pairs. The `ABAB` check covers the same starts as literal `h=2`, and reordered multiset matches are a subset of the multiset count. There was no decryption output to read.

**Private-hold implication.** After emitting `A` at time `t` on source letter `x`, the unique `A` card sits in `x`'s hold. To emit it at `t+2`, the sole intervening step, `t+1`, must use `x` to release it. That step moves `A` from reader `r(x)` to `r(x)+1` modulo the ring size, so the reader at `t+2` must be there. In `ABAB`, applying this to `ABA` equates the source letters at `t` and `t+1`. Applying it to `BAB` also equates those at `t+1` and `t+2`. The first return would therefore require the same reader to be one slot ahead of itself, impossible on a ring with at least two slots.

**Controls.** The physical simulator and reverse trace agreed on all 19,022 private cases and all 19,022 shared cases. The private cases contained 2,056 `ABA` occurrences satisfying both deductions, zero doubles and zero `ABAB`. For example, with two ring slots and readers `[0,1]`, source `[0,0,0,1]` gives private output `[0,1,2,1]`. Under a shared hold, 332 cases emitted `ABAB`, including source `[0,0,1,0]` yielding `[0,1,0,1]` with those readers. The one-site private ring also yielded `[0,1,0,1]`.

The scanners agreed on all 9,841 arbitrary short strings and all six fixtures. Of the 766 arbitrary strings without doubles, 444 contained `ABAB`. The reordered control `[0,1,2,1,0,2]` produced one multiset match and zero literal matches. The unequal-multiplicity and separate-panel fixtures produced zero hits for their respective target predicates. These are control outcomes, with no frequency inference about the Eyes.

## Limits

The literal conclusion covers the full range of adjacent arm lengths inside the nine declared bodies. Equal-multiset avoidance is checked only at `h=3…8`, with the tested no-double and `ABAB` results also ruling out `h=1,2` under this framing. Larger multiset arms, windows across panel boundaries and alternative glyph orderings were outside the screen. The `ABAB` proof assumes fixed readers, disjoint stationary holds, globally distinct cards and one unit of ring advance after each swap. The Eye result leaves open whether any of the compatible mechanisms can generate all nine messages.

## Next

Extend the private-hold release constraint to first returns after three or four steps. Test whether overlapping returns force an impossible combination of reader offsets, starting with exhaustive small-ring controls. Estimated 30–45 minutes.

WORK_SUMMARY id=W010 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
