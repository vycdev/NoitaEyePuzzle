# W057 — Longer return checks for private holds (Codex worker, GPT-6.2 Sol, 2026-12-03T09:26:22Z–2026-12-03T09:32:05Z UTC)

## Result

The synthetic sweep found a seven-glyph pattern, `ABACBAB`, that a shared hold produced and the private-hold arm never produced.
Two overlapping lag-three returns and two lag-two returns force a reader to equal its own one-slot advance under private holds.
The contradiction holds for every ring with at least two slots, even when different letters share a reader.
An independent reverse trace reproduced the shared-hold witness. Whether this pattern occurs in the Eyes remains open.

## Test as fixed before running

Protocol recorded at 2026-12-03T09:27:41Z before generating any outputs.

- Use the W010 timing. Each source letter has a fixed reader on an advancing ring. Emit the distinct card at that reader, swap it with a stationary hold, then advance every ring card by one slot. Give each letter its own hold in the private arm. In the matched arm, all letters use one shared hold. Allow coincident readers in both arms. Start with distinct cards in canonical slot order. Any permutation of those cards relabels the output and preserves its equality partition.
- Exhaust ring sizes 2 through 6, alphabet sizes 1 through 3, every named reader map and every length-8 source word. Scan every contiguous window of widths 6, 7 and 8. Represent each window by assigning labels 0, 1, … in order of first appearance. A first return joins consecutive occurrences of the same output card. Keep patterns with at least two such intervals, each of span 3 or 4, whose interiors overlap strictly. Pool pattern presence across the matched menus and compare the two pooled sets by width. Report both differences. Choose the first shared-only pattern by increasing width and numeric lexicographic order, breaking ties between its realizations by ring size, alphabet size, reader tuple, source word and start.
- Reuse W010's forward simulator and independent reverse trace. Cross-check both arms on the first and last word of each reader map, and reverse-trace the full eight-letter realization of the first shared-only pattern. Check the return filter by independently comparing endpoints and intervening symbols on every canonical partition of the three target widths. Reproduce the W010 two-slot lag-two positive and negative controls and its one-slot boundary case.
- Use the release condition to try to exclude the selected pattern for every ring size at least two, with arbitrary alphabet size and reader collisions. The frozen verdict is `SIGNAL` if a replayed shared witness and an analytic private-hold obstruction establish a new distinction. A witness containing W010's already-forbidden `ABAB` alone does not count as a new distinction. If the first shared-only pattern contains `ABAB`, also replay and analyze the first shared-only pattern free of `ABAB`, if present. A finite-only shared witness or an inconclusive control gives `UNCLEAR` for general exclusion. No shared-only pattern with completed controls gives `NOTHING` for the declared comparison. An incomplete search remains unknown. No statistical inference or recovery gate is part of this test.
- Session inputs are the named queue, rules, research brief and data conventions, the targeted ledger and map entries, Gather/Check 2162, W010 and the referenced shared-hold note. The only runnable inputs are synthetic words and the W010 simulator source. The program does not open Eye data. Authorized writes are this note and the W057 script and receipt directories.

The targeted ledger and map search found I2162-2's release observation and the prior shared-hold result, which used conditional suffix constraints. W010 proved the lag-two `ABAB` obstruction and found no occurrence in its prior Eye screen. W057 compares longer overlapping returns on synthetic states. [Original idea](../gather/GATHER_2162.md#ideas), [Checker](../check/CHECK_2162.md), [W010](WORK_W010.md), [Shared-hold analysis](../SHIFTED_HOLDSWAP.md)

## What was run

`python3 -B scripts/work/W057/return_screen.py` ran under Python 3.9.6 from 2026-12-03T09:29:10Z to 2026-12-03T09:30:45Z. One process used 0.098 s for initial controls and 94.899 s for the sweep.
The 15 ring-size and alphabet-size combinations contained 550 reader maps. Each arm ran 2,909,900 map-and-word cases and examined 17,459,400 windows. Both arms reused W010's forward implementation and independent reverse trace. [Script](../../scripts/work/W057/return_screen.py), [Receipt with the grid, pattern differences and replays](../../results/work/W057/return_screen.json)

## Results

| Width | Candidate windows per arm | Private eligible instances | Shared eligible instances | Private partitions | Shared partitions | Shared only | Shared only, free of `ABAB` |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 8,729,700 | 425,736 | 1,252,230 | 11 | 11 | 0 | 0 |
| 7 | 5,819,800 | 596,228 | 1,415,432 | 59 | 65 | 6 | 4 |
| 8 | 2,909,900 | 444,850 | 924,506 | 291 | 338 | 47 | 21 |

Every private partition in the finite menu also occurred under shared holds. The return filters agreed on all 5,220 canonical partitions of widths 6 through 8, including 1,185 qualifying partitions before the encoders' constraints. Forward and reverse outputs agreed in all 1,080 map-boundary cases per arm, and both reproduced the four W010 timing controls. Counts of repeated windows describe the enumerated menu.

The first shared-only pattern in width and lexicographic order was `ABABCAB`, with lag-three returns at positions 2→5 and 3→6. With ring size 2, readers `[0,1]`, common hold 2 and source `[0,0,0,1,0,0,0,0]`, the forward output and reverse initial-slot trace were both `[0,1,2,1,2,0,1,2]`. The window starts at index 1. Its leading `ABAB` invokes W010's arbitrary-ring obstruction.

The first shared-only pattern free of `ABAB` was `ABACBAB`. On the same ring and readers, source `[0,0,0,1,1,1,1,0]` produced `[0,1,2,1,0,2,1,2]`, with the pattern at index 1. Reversing each earlier advance and swap gave those same initial slots. A separate forward replay tracking the position of each card also reproduced both witnesses. The matching symbols in `ABACBAB` have consecutive returns at 0→2 and 2→5 for `A`, and 1→4 and 4→6 for `B`. The two lag-three intervals overlap. These are synthetic card labels.

**Arbitrary-ring proof for `ABACBAB`.** Write `x_t` for the source letter at window position `t` and `r_t` for its fixed reader. After emitting a card at `s`, the private model holds it until the first subsequent use of `x_s`, at time `u`. For the card's first return at `t`, that release must occur strictly between `s` and `t`. The card then advances one slot per step, so `r_t = r_s + (t-u)` modulo the ring size.

1. The return 0→2 forces `x_1 = x_0` and `r_2 = r_0 + 1`. On every ring of size at least two this implies `x_2 ≠ x_1`.
2. The return 1→4 can therefore release only at 3. It forces `x_3 = x_1` and `r_4 = r_1 + 1 = r_2`.
3. Since `x_3 ≠ x_2`, the return 2→5 can release only at 4. It forces `x_4 = x_2` and `r_5 = r_2 + 1`.
4. The return 4→6 forces `x_5 = x_4`, so `r_5 = r_4 = r_2`. This contradicts step 3 on every ring of size at least two.

The proof uses equality of source letters only where a private hold forces it. The two inferred source inequalities follow from distinct sites one slot apart. Readers can otherwise coincide. This proves a new private-hold obstruction beyond `ABAB` and meets the frozen `SIGNAL` rule.

## Limits

The analytic claim concerns `ABACBAB` under fixed readers, disjoint stationary private holds, one card per glyph label and one ring advance after each swap. It applies from any state with distinct cards and any source alphabet size. The partition counts cover the declared finite menu and return filter. Other shared-only partitions may be attainable under private holds with larger rings or alphabets. Occurrence in the Eye bodies and applicability to other hold timings remain unknown. No Eye input or recovery gate was used.

## Next

In a separately authorized screen, check each marker-stripped Eye body for the exact equality partition `ABACBAB` and independently replay any hit. Estimated 15–20 minutes. One exact occurrence would exclude the declared timing within that body.

WORK_SUMMARY id=W057 verdict=SIGNAL readable=no gate=none eye_data=no minutes=6
