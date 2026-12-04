# W218 — Test the Hermetic clauses in seriated digraphs (Codex worker, GPT-6.2 Sol, 2026-12-04 01:34:00–01:49:32 UTC)

## Result

Neither Hermetic clause pair fits one shared vertical-pair chart at the registered E4 opening and E1 ending. All seven distinct widths conflict, including within E1 alone.
With the specified training blocks, E4 supplies zero held-out predictions at every width. The best possible reassignment of whole training blocks supplies only one.
Short edge rows and required double-letter nulls also conflict. No declared preparation survives even independent column reordering inside each block.
The best fixed layout still requires changing at least four paired cells. The test produced no readable Eye text.

## Test as fixed before running

Frozen 2026-12-04T01:35:51Z, before opening either derived Eye input or generating any controls. Use the complete literal strings W001 checked. W001 fixed one letter per glyph, used separate charts, retained punctuation and case, and rejected both alignments. Targeted searches in the idea ledger and research map found the published claim and the source-prefix prediction but no completed shared vertical-pair test at these two anchors. F2141-23/24 supply the two-row convention and width range. This test packs each ordered pair into one glyph and does not apply the historical Playfair square, doubled-letter null insertion, or horizontal ciphertext readout. [W001](WORK_W001.md) · [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [F2141-23/24](../gather/GATHER_2141.md#information) · [I2160-3](../gather/GATHER_2160.md#ideas)

| Tract | Literal | Eye anchor |
|---|---|---|
| E4 | `There is no good that can` | First body cell |
| E1 | `Sublime that which is the lowest, and make that which is the highest, the lowest` | Last body cell |

Uppercase and keep A–Z only. Read canonical forward values from `data/derived/messages.json` and remove raw cell 0 only, as W001 did. Indices are zero-based and intervals half-open. For width \(w\), retain the longest prefix of E4 and suffix of E1 divisible by \(2w\). Record letters and input indices outside these intervals. In each retained block, write the first \(w\) letters above the next \(w\); emit one ordered pair per column, left to right. Test top-first and bottom-first, applying the same order in both tracts. Anchor the resulting pair sequences as a contiguous opening of E4 and suffix of E1. Widths 4–10 give 14 nominal joint settings. Reversing all pair names preserves every equality, so there are seven distinct equality tests. Use width 1 in both orders as a diagnostic control, outside the primary decision. No other anchors, trims, pads, or width changes.

Require one shared injective pair-to-glyph chart. Train it on the first retained complete source block of each tract in source order. The prediction set consists of later cells whose exact pair occurred in either training block. Count eligible positions, distinct eligible pairs, and the subset known only from the other tract. Freeze the training chart before checking those positions. A novel pair can be checked against the shared chart for consistency, but never expands the prediction set. Global chart compatibility requires equality of the pair and glyph partitions, including all novel-pair positions. There must be no chart conflict anywhere, all eligible predictions must be exact, and there must be at least six strictly held-out eligible positions, at least two in each tract. A licensed exact chart must reproduce every covered glyph and invert every covered pair; record a first concrete witness when incompatible.

Run 24 positive controls. The first 14 cover each width/order once and use three complete E4 blocks and four E1 blocks with nonempty partial tails. Ten further plants cycle through widths 4 and 5, use the normalized literal lengths, and cover both orders. Construct distinct training pairs in the two tracts, then plant repeated pairs including cross-tract predictions plus novel pairs. Use a random injective 83-label chart, body lengths of 96, and the same anchors. For a second control derived from each plant, swap two distinct observed labels among its eligible cells within one tract, preserving its glyph histogram and no adjacent repeats, to force two prediction errors at the planted geometry. Run the full menu on each plant and rival. Require 24/24 genuine settings qualified and 0/24 rivals qualified at the genuine setting. Record any other full-menu hits. Generate controls with `random.Random(218120401)`.

Run 399 independent quote-permutation control packets with `random.Random(218120402)`. Shuffle the complete normalized E4 and E1 letter strings separately, preserving each exact length and histogram. Trim and score them only after shuffling and use the same fixed Eye windows and entire 14-setting menu. Also run the width-one diagnostic on the same packets. Count settings with a chart, settings with enough source opportunity, and settings that qualify. The inclusive family tail is (1 + number of packets with any qualified primary setting) / 400 for an observed qualified setting. Credit SIGNAL only with a qualified Eye setting, valid controls and replay, and inclusive tail ≤.05. If no chart is compatible and controls pass, report NOTHING for the exact shared-chart model, with any independent opportunity failure stated separately. If a chart is compatible but no setting clears the qualification and null rule, report UNCLEAR. A failed control or replay prevents a decision. A supplied quote re-expressed by its chart is a crib comparison and carries no decryption or owner-gate credit.

Independently form the grids from the source boundaries using a column walk and compare every covered cell against the CSV and reconstruction from the three physical eyes. Check both directions of equality by pairwise comparisons or first-occurrence partitions independently of the trained dictionary. Record exact source-only prediction opportunities and verify the repeated-pair count using a separate binary train-membership calculation. If the literal opportunities are insufficient, give an exact upper bound based on their actual pair multiplicities and check every choice of one complete training block per tract as a source-only sensitivity calculation. That calculation does not amend the primary split.

## What was run

Ran the three scripts below with Python 3.9.6, in sequence with one process at a time. The receipts preserve input or protocol hashes, seeds, setting-level outcomes and counts. All chart tests label only the prescribed crib inputs. The first invocation stopped before chart comparison because it assumed a numeric value for the removed frame cell. The completed run drops raw index 0 as specified and checks JSON, CSV and physical triangles before scoring.

| Start UTC | Script | Compact receipt | Runtime |
|---|---|---|---:|
| 2026-12-04T01:38:52Z | [seriated.py](../../scripts/work/W218/seriated.py) | [seriated.json](../../results/work/W218/seriated.json) | 2.452 s |
| 2026-12-04T01:43:11Z | [edges.py](../../scripts/work/W218/edges.py) | [edges.json](../../results/work/W218/edges.json) | 21.276 s |
| 2026-12-04T01:46:33Z | [certificates.py](../../scripts/work/W218/certificates.py) | [certificates.json](../../results/work/W218/certificates.json) | 2.511 s |

```sh
python3 -B scripts/work/W218/seriated.py "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
python3 -B scripts/work/W218/edges.py "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
python3 -B scripts/work/W218/certificates.py "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
```

Save standard output from each invocation to the corresponding receipt path to regenerate the inputs for the next command. Runtime and start fields reflect the regeneration.

### Follow-up — Short edge rows and required double-letter nulls

Frozen 2026-12-04T01:40:23Z after the complete-block test, before running these arms. The ACA lesson permits a short final group. The ACA worked example inserts `X` before the second of a vertically doubled letter. Test these as two separate changes to W218, with the same literals, body anchors, shared injective chart, prediction rule, and widths 4–10 in both orders. [ACA worked example](https://www.cryptogram.org/downloads/aca.info/ciphers/SeriatedPlayfair.pdf) · [ACA lesson, pp. 14–15](https://www.cryptogram.org/downloads/LANAKI%20Crypto%20Lessons/LESSON17.pdf)

- Short edge rows. Keep all complete blocks in their primary positions. Pair the entire even remainder as two rows of half its length at the E4 trailing and E1 leading edges. Train only on the two original first complete blocks and hold the short edge rows out. No null or shift. There are 14 nominal settings, seven distinct.
- Required nulls. Prepare each full block from the left. First fill its top row with the next \(w\) source letters. Scan underneath from left to right. When the bottom candidate equals its top partner, emit `X` in the bottom slot without consuming that candidate. An `X/X\` collision makes the block invalid. Otherwise consume the bottom candidate. Stop at an incomplete block. E4 starts at its first source letter and leaves any partial final block out. E1 tests each initial omission of 0 through \(2w-1\) source letters and admits only preparations that consume that entire suffix in at least one full block. Train on the first prepared full block in each tract. This is a fixed local preparation and phase menu for an end-anchored excerpt. The initial omissions do not assert where an original message began. There are 196 nominal width/order/omission settings, 98 distinct before source legality.

Run 14 supplied preparations per arm, one at every width/order, with length-96 bodies, disjoint first-block training pairs, and independently serialized source. Each short-row plant uses nonempty edges. Each required-null plant must insert at least one null in each tract; the declared setting must qualify in all 28 combined controls. Generate plants with `random.Random(218120403)`. Replay the ACA width-six worked plaintext and wire ciphertext exactly as a convention check, using its published square for that check only. Verify the padding implementation via independent enumeration of admissible bottom rows on all two-letter inputs of length 0–10 at widths 1–3, plus each candidate setting in the two literal tracts. Record source indices of omitted characters and inserted nulls, and check each scored cell against the physical triangles and CSV again.

Run another 399 full-quote histogram shuffles with `random.Random(218120404)`. Apply the entire combined follow-up menu to each. Record the count of legal, sufficiently predictive, compatible, and qualifying settings, and the inclusive family tail if any observed setting qualifies. Use the same threshold .05 and require success on the stated controls. This is a follow-up family chosen after the primary result. Any compatible setting below the prediction or null threshold is UNCLEAR. Zero compatibility excludes only these literal preparations. If there are no observed eligible settings, the shuffle outcomes cannot establish a predictive effect.

Also test the exact counter-hypothesis that reordering complete pair positions could rescue the fit. First compare the sorted multiplicities of pairs and glyphs separately in each tract. Then compare the multisets of joint occurrence vectors \((n_{E4}, n_{E1})\) for distinct pair and glyph names. In the fixed covered windows the joint test is necessary and sufficient for some shared injective chart after arbitrary within-tract permutations of output positions. It does not choose a permutation or a chart. Verify the criterion independently by grouping occurrences and by exhaustive short two-tract toys. Use it on the primary and follow-up preparations without treating reordered positions as crib hits.

## Results

### Fixed complete blocks

The normalized lengths were 20 and 64 letters, and the E4 and E1 bodies had 118 and 98 glyphs. The table gives each distinct width. The two orders had identical equality, prediction and conflict counts. E4 always starts at body index 0, and E1 always ends at index 98. A split is the same pair on different glyphs. A merge is the same glyph on different pairs. The counts include within-tract and across-tract comparisons.

| Width | E4 covered cells | E1 first body cell | E4 trailing / E1 leading letters omitted | Held-out E4 / E1 | Splits / merges | Maximum E4 under any training-block choice |
|---:|---:|---:|---|---:|---:|---:|
| 4 | 8 | 66 | `TCAN` / 0 | 0 / 0 | 7 / 5 | 1 |
| 5 | 10 | 68 | 0 / `SUBL` | 0 / 4 | 8 / 5 | 1 |
| 6 | 6 | 68 | `DTHATCAN` / `SUBL` | 0 / 2 | 6 / 4 | 0 |
| 7 | 7 | 70 | `HATCAN` / `SUBLIMET` | 0 / 7 | 11 / 3 | 0 |
| 8 | 8 | 66 | `TCAN` / 0 | 0 / 2 | 7 / 5 | 0 |
| 9 | 9 | 71 | `AN` / `SUBLIMETHA` | 0 / 2 | 3 / 3 | 0 |
| 10 | 10 | 68 | 0 / `SUBL` | 0 / 3 | 5 / 5 | 0 |

Width 4 was the only primary width with a consistent training chart, and its held-out set was empty. At that width, the same E1 glyph value 71 occurs at body indices 67 and 74, raw indices 68 and 75, over distinct pairs `UM` and `IE`. The two tracts also require different glyphs for `GT` at E4 body index 5 and E1 body index 92. Width one had a compatible training chart, zero E4 and two E1 predictions, two prediction errors, and 16 full-chart disagreements.

The source-only oracle enumerated all 47 choices of one complete training block per tract across the seven primary widths. Zero can meet the rule. Widths 6–10 each have just one E4 block. At widths 4 and 5, even the best training choice produces at most one E4 prediction. Width 7 affords the most individual predictions under the frozen split, all seven in E1.

The alternate grid traversal and physical reconstruction replayed 618 covered setting cells. All 24 supplied-chart plants qualified at the declared width in both equivalent orders, with no different width qualifying. The two held-out swaps yielded exactly two forecast errors in each rival and zero rival qualifications anywhere. Across 399 shuffled quote packets, zero primary settings were compatible, zero met the source-opportunity rule, and zero qualified. The inclusive tail would have been 1/400 for a qualified observation. There was no qualified observation, and the shuffle bank had no settings capable of clearing the support requirement.

### Short edge and required-null results

All 28 supplied follow-up preparations qualified at the declared setting and its equivalent row reversal. The ACA worked example reproduced all 36 ciphertext letters. The required-null grid replay agreed on 6,145 finite inputs. The count-vector reordering criterion agreed with exhaustive rearrangements on 6,561 two-tract toys. Physical reconstruction replayed 588 short-row and 526 required-null covered setting cells.

| Arm | Nominal menu | Legal Eye settings | Chart-compatible Eye settings | Eye settings with enough source opportunity | Qualified Eye settings |
|---|---:|---:|---:|---:|---:|
| Short edge | 14 | 14 | 0 | 0 | 0 |
| Required `X` | 196 | 14 | 0 | 0 | 0 |

The short-row variant produced one E4 prediction at width 7 and zero at other widths. The required-null variant produced zero E4 predictions in every legal setting. At width 4, none of the required-null E1 omissions gave a complete preparation. The other widths yielded seven distinct legal width/omission choices in all. In the 399 follow-up shuffle packets, three packets had enough source opportunity in the short-row arm, and zero had enough in the required-null arm. There were zero exact or qualifying matches in either arm.

Allowing arbitrary reordering anywhere inside each tract passes the joint count-vector test in two declared preparations, complete width 9 and short-row width 6. These are exact exceptions to the tract-level histogram obstruction. Both still rule out an aligned shared chart.

### Follow-up — Block-order and transcription-error certificates

Frozen 2026-12-04T01:44:25Z after the edge/null results. Two preparations passed the whole-tract multiplicity test. Tighten this to one count coordinate per declared block, including short edge blocks. Compare the multisets of full count vectors. A mismatch rules out even independently permuting every block's columns before applying the shared chart. Equal multisets characterize existence, since names with the same vector can be paired and their occurrences can be permuted independently within each block. Test all distinct legal preparations from the primary and both follow-up arms, including the primary width-one diagnostic. Rebuild the profiles with bit masks of cell positions and verify on exhaustive binary two-tract toy packets with two independently permutable blocks in each tract.

On the same fixed layouts, calculate how many paired cells must change to leave any consistent partial chart. The deletion cost is one per cell, and all other source and glyph positions remain fixed. Compute the exact maximum-weight matching on the observed pair–glyph incidences, weighting each by the number of cells it occurs in, then subtract the retained weight from the number of covered cells. Independently solve the minimum vertex cover of the graph of disagreeing equality relations. On exhaustive small toy packets, compare both routes with testing every retained subset directly. Run in each tract separately and on the shared chart. The minimum joint deletion count lower-bounds the number of source-letter substitutions that could restore consistency at the same frozen geometry, since one edited source position can change at most one pair. This certificate does not search for modified wording, change a null trigger, infer a decryption key, or update the qualification rule.

### Certificate results

The two tract-histogram passes both failed when the multiplicity vectors kept the declared block boundaries. Across the 21 distinct primary and follow-up preparations, zero permit independent within-block rearrangement with one shared chart. The width-one diagnostic also fails. The profile test agreed with exhaustive reordering on 65,536 toy packets.

The matching and conflict-graph calculations agreed on 12,842 small repair controls and on every Eye preparation. The exact minimum number of cells to delete from the shared chart was 6–10 for the complete blocks, 9–10 for short rows and 4–13 for required nulls. The best joint count was four, at width 9 with either 12 or 13 leading E1 letters omitted in the required-null preparation. Even allowing E1 a separate chart, every setting has a local conflict. The lowest E1-only deletion counts by arm are four, six, and three, respectively.

The supplied literal inputs and concrete conflict witnesses were inspected. No Eye plaintext candidate was produced or called readable.

## Limits

The verdict concerns the two normalized W001 literals, forward body order and the fixed anchors, with one glyph per pair. It covers the declared complete, short-edge, and mandatory-`X` preparations. The short leading row and local end-anchored preparation are explicit tests of an excerpt boundary. The original source pagination, exact author transcriptions, unknown material outside the quotes, alternate anchors, and other pairing or cipher rules remain untested. The deletion numbers describe a frozen geometry. Insertions, deletions, or substitutions that change the prepared block boundaries or null triggers may change that geometry.

All available literal preparations lack the required E4 repeats, and each also fails an exact E1 chart regardless of E4. Block-order checks and repair certificates address the remaining boundary and ordering alternatives that arise from the documented pairing rule. More shuffles of these same literals cannot address the missing source opportunity or the observed chart conflicts. That exhausts the supported follow-ups on the two fixed quotes before the one-hour budget.

## Next

If the claimant's exact transcription or coordinates become publicly available, count guaranteed held-out pair opportunities on those inputs before repeating the fixed-witness replay. Estimated cost is 15 minutes.

WORK_SUMMARY id=W218 verdict=NOTHING readable=no gate=none eye_data=yes minutes=16
