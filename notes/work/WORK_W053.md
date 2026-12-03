# W053 — Try the Genoese stock name pair as a literal crib (Codex worker, GPT-6.2 Sol, 2026-12-03 09:21:34–09:25:57 UTC)

## Result

I tested the two documented Genoese stock names in both role orders at four starts and three gaps.
None of the 216 Eye placements matched both names, and no two bodies shared a compatible map.
The adjacent Ls in `GUILLELMUS` require an adjacent glyph repeat under this substitution. All 216 placements had different glyphs at those cells.
The exact spellings fail under the declared framing and map. Other name forms and encoders remain open.

## Test as fixed before running

Frozen at 2026-12-03T09:23:13Z before reading the Eye CSV or generating controls.

F2266-58 documents the spellings `Guillelmus` and `Martinus` as conventional creditor and debtor names in a fourteenth-century Genoese formulary. The 0–2 cell separation is the queue's test hypothesis. The source establishes the roles and spellings. [Gathered fact](../gather/GATHER_2266.md#L776) · [Checker](../check/CHECK_2266.md#L87)

Targeted searches of `notes/IDEAS.md` and `data/research-map.json` found no earlier test of this literal pair. W014 tested three different salutations and their petitions at separate opening and closing slots. W053 reuses its CSV framing and relation check for a contiguous two-name template with explicit cross-name prediction. The sole experimental input file is `data/derived/trigrams.csv`. The queue, rules, brief, data conventions, gathering note, checker and prior screen provide context. Owned writes are this note, `scripts/work/W053/` and `results/work/W053/`. [W014](WORK_W014.md)

Read bodies in E1, W1, E2, W2, E3, W3, E4, W4, E5 order. As in W014, discard raw trigram index 0 from each panel, so body offset 0 is glyph 66. Test exactly `GUILLELMUS` then `MARTINUS`, and the reverse role order. For both, cross starts 5, 9, 20 and 24 with gaps 0, 1 and 2. Require both names in full inside the half-open interval [0,48), with the first name starting at the declared offset and the second starting after the gap. Skip every gap glyph. This gives 24 settings, 216 individual body placements and 864 unordered distinct-body comparisons per packet, including pairs whose individual placements fail.

At each placement train a one-to-one letter–glyph map using only the first name. For every occurrence in the second name of a letter present in the first, require the trained glyph. Extend the map across the second name, enforcing both forward consistency and injectivity. Require one setting and a single injective union for two different bodies. Independently recount first- and second-name compatibility, trained predictions and each local and cross-body decision directly from the coordinate equations. Replay all named cells of any accepted shared witness under its one map. Record both individual fields, joint placements and shared pairs by setting. Independently check the two adjacent L cells of the literal `GUILLELMUS` at each placement. The previously documented no-double property predicts zero literal matches if it holds at those coordinates. [Current Eye facts](../EYE_FACTS.md)

Before opening the Eye CSV, test one nine-body packet of 48 cells per body at start 9, gap 2, creditor first. Use Python `random.Random(5301)` to sample two disjoint maps for the sorted union of the crib letters from glyphs 0–82. Reserve the smallest unused glyph for corruption and fill each body with 48 distinct draws from the remaining glyphs, in body order. Plant the pair in E1 and W1 under the first map and in E2 under the disjoint map. The target setting must accept all three individually and exactly the E1/W1 shared pair, with zero other shared pairs across the menu. Next replace only the I in W1's second name with the reserved glyph. At the target setting both W1 names must still be individually consistent, while the first-name prediction and full pair fail in W1. E1 and E2 must still pass individually and the full menu must yield zero shared pairs. The plant must retain the literal double L, which an injective map necessarily encodes as an adjacent glyph repeat.

Use 199 independent source-side null draws with `random.Random(20261203053)`. For each draw, freshly shuffle the positions within `GUILLELMUS` and within `MARTINUS`, in that order. This preserves each name's length and letter histogram. Keep the Eye packet fixed and use that one permuted name pair in the entire two-order menu. Draw with replacement and retain all draws. Record each draw's local and shared counts by setting, and whether either shuffled name retains any adjacent repeat. The statistic is the maximum compatible shared-pair count across the 24 settings. Report the tie-inclusive upper tail as (1 + null maxima at least as large as observed) / 200.

After the controls pass, zero shared pairs gives NOTHING for this literal template. A nonzero statistic with exact replay and inclusive tail at most .05 gives a conditional SIGNAL. A compatible pair above .05 or discrepant control gives UNCLEAR. The supplied Latin names are crib inputs, so their replay supplies a consistency check. If credible sustained English or Finnish appears, stop widening and verify it by exact re-encryption and independent replay. This screen tests a fixed literal and carries no recovery-gate credit.

## What was run

`python3 -B scripts/work/W053/stock_name_crib.py` completed in 2.714 seconds on one process with Python 3.9.6. It scanned the 24 settings on each of 202 packets, comprising the mapped plant, its one-cell corruption, the Eye packet and 199 source-side shuffles of the Eye test. The nine Eye bodies had 98, 102, 117, 101, 136, 123, 118, 119 and 113 cells in natural order, totaling 1,027. The end of the last tested placement was body offset 44, exclusive. Every setting fit. There were no caps. [Script](../../scripts/work/W053/stock_name_crib.py)

The 54,329-byte receipt contains the input hash, settings, per-body Eye checks, exact double-L coordinates and glyphs, plant witnesses and all 199 shuffle draws and scores. The independent equation check agreed on 43,632 local placements and 174,528 two-body comparisons across the 202 packets. An additional raw CSV coordinate check reproduced all 216 literal double-L obstructions. [Receipt](../../results/work/W053/crib.json)

## Results

| Order | Body placements | First name alone | Second name alone | Whole-pair matches | Compatible shared pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| GUILLELMUS → MARTINUS | 108 | 0 | 79 | 0 | 0 |
| MARTINUS → GUILLELMUS | 108 | 75 | 0 | 0 | 0 |

Counts are per placement, so a first-name window recurs across the three gap choices. In the reverse order, none of the 75 first-name matches predicted every required occurrence of the shared letters in the second name. `MARTINUS` has eight distinct letters, so a standalone match requires only eight distinct glyphs in the window. There was no compatible Eye pair or candidate plaintext to read.

The adjacent Ls are at within-name offsets 3 and 4. In E1 at start 5 with `GUILLELMUS` first, those body offsets are 8 and 9, with glyphs 61 and 42. Every placement had unequal glyphs at the required L cells, spanning 144 distinct body-coordinate pairs after duplicate checks across gap settings are removed. There were zero adjacent glyph repeats among the 423 adjacent pairs in the nine 48-cell prefixes.

At start 9 and gap 2, the positive plant recovered the E1/W1 shared map and replayed all 36 named cells exactly. E2 passed both names on its own under a disjoint map. The W1 corruption changed its second-name I at body offset 25 from glyph 54 to glyph 1. Both W1 names still passed their standalone checks. The trained first-name map required 54, and the corruption reduced the shared-pair count from one to zero across the menu.

All 199 shuffles had zero whole-pair body matches and zero shared pairs. Of these, 126 retained an adjacent repeated letter in the shuffled names and 73 had none. The Eye maximum was 0 and the tie-inclusive tail was 200/200 = 1.00.

## Limits

The deterministic obstruction closes only the two literal spellings at the declared starts and gaps under a shared one-to-one letter–glyph map. Different spellings, letter grouping or state-dependent encodings remain open. The shuffle comparison is conditional on the observed Eye packet and the two name histograms. Shuffling can remove the mandatory adjacent repeat, so the null does not preserve that specific feature of the literal crib. The Eye data supplied no readable text or recovery-gate credit.

## Next

Spend about 30 minutes checking the same source tradition for independently attested abbreviations or alternate spellings of both roles. Any variant crib would need a separate fixed menu before another Eye comparison.

WORK_SUMMARY id=W053 verdict=NOTHING readable=no gate=none eye_data=yes minutes=4
