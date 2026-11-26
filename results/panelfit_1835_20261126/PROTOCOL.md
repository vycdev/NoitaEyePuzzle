# Step 1835 frozen practice-deck audit

The question is whether the current 83-card, 27-reader L1249 and W4
practice deck laws cover the measured Eye statistics jointly under the
audited book priors. The four reference cells cross move law with language.
They inherit the exact nine body lengths, common reset, five opening-tree
nodes and 18 projected copy windows. The book priors alternate the two
PG1810 editions in each language. Practice generation uses the original
normalization, letter encoding and middle-half excerpt selection.
Draw one plaintext per case and retry independently drawn whole keys
until the nine bodies naturally have zero adjacent doubles. No row is
conditioned or repaired. Reference L1249 uses the step 1817 adapter and
W4 uses the step 1784 adapter carried into 1791. Step 1822 uses the same
L1249 generator with a different seed namespace and crib mask.

## Measurement

The one eligible Eye input is the committed public trigrams CSV. Pin it by
the prior checksum and git blob metadata. At measurement remove only c0
from each message, retain the terminal glyph and conventional opening,
and verify the published order and lengths and E2 terminal 34. All
statistics accept the same nine ciphertext bodies. A simultaneous
permutation of all 83 glyphs leaves them unchanged. Independently
renaming each message would erase common-reset cross-message evidence.

| Family | Exact components |
| --- | --- |
| Adjacent doubles | Within-message equal neighbours, all 1,018 cells, with opening multiplicities as in fact 79. |
| Flatness | Pooled normalized Gini–Simpson, (1 − sum of squared counts / 1,027²) / (1 − 1/83), as in fact 79. |
| Empty domains | Count glyphs with empty strict floor-reader domains at depth 18. After merging equal reset-prefix trie nodes, for each glyph repeated at least twice intersect the sets of (floor(83s/27) + clock) mod 83 for its occurrences, s=0,…,26. Unrepeated glyphs have an unrestricted domain. |
| Return profile | Count equal glyph endpoints at each positive gap, with a shared pair counted once when its later endpoint is in a shared prefix. Include all 83 modulo-83 bins, total, Pearson dispersion about the constant opportunity-weighted rate, and exact gaps 2–12. |
| Post-fork aligned matches | Equality at the same clock, from each pair's first mismatch inclusive. Counts through 8, 16 and 32 clocks and the shorter end for all 36 pairs and the first declared pair at each of the five opening-tree nodes. Include the five-node H16 count without E1/W1. |
| Fork-local offset matches | Fact 84's six-clock window at each fork, with either endpoint in that window, masking both sides of the 18 practice copy windows. Count ±1 matches in both orientations once per coordinate pair for each message pair, and retain the same-clock secondary with the same mask. |
| Near-cycle lags | Exact within-message lags 82 and 84, with the shared-prefix deduplication used for the return profile. |
| Cross-message offset one | All unordered message pairs, both orientations, exact one-clock differences. Keep pairs with at least one endpoint at or after the pair’s original fork. Merge repeated comparisons of the same two prefix-trie nodes. This gives 6,418 distinct opportunities. |
| Raw short returns | Count all within-message literal equalities at gaps 2, 3 and 4, retaining opening and copy multiplicities to reproduce fact 38. The opening-deduplicated counterparts are included in the return profile. |
| Pooled growth | First-occurrence ranks are assigned independently in each whole body. Pool rank types across the nine 30-clock suffix segments starting at each body's last fork. Record cumulative distinct ranks at clocks 5, 10, 15, 20, 25 and 30 (fact 103). |
| Local distinct curves | Drop a body's longest prefix shared with any earlier body. Compute within-body cumulative distinct glyph counts and their across-body population mean and SD at clocks 10, 20, 30, 50 and 70 (fact 103). |

## Joint test and controls

For each cell use 320 fresh decks to estimate a mean and population SD
per component, and 320 independent decks to calibrate. Use a scale floor
of 1 glyph for count-valued coordinates, 0.1 for dispersion and local
distinct summary coordinates, and 1e-9 for flatness. Define T as the largest
absolute standardized deviation across all components. Test by an
inclusive plus-one upper rank among the 320 calibration maxima at
p ≤ .05. Each named family's corrected p uses its own maximum against the
same joint calibration maxima. A component percentile is its calibration
midrank, and a family departure percentile is its maximum standardized
deviation's midrank against the calibration distribution for that family.
Each cell's test is two-sided and corrected over all components. Claim
the four-cell mixture is outside jointly only when every cell rejects;
name common directional statistics only when the same family is flagged
with the same direction in every cell. Cell-specific flags are reported
with that scope. The ten independent held-outs per cell must flag at most
once against their own cell. Each positive control has 10 per language
and must flag against both small-move reference laws on at least eight
of ten. Floor-reader L1249 and non-adjacent free permutations both use
natural zero doubles, avoiding a trivial rejection from this condition.
Free permutations are uniform on all 27 rows, including letter zero.
Every cell alternates the two audited books and retains a fixed text
during retries. Namespaced SHA-256 seeds and attempt caps are in the code.

Any control failure closes Eye measurement. After a pass, score the CSV
once with the pushed freeze and report the four cells. All measurements
are ciphertext comparisons. No recovery attempt is part of this protocol.
If any cell has a corrected flag, try two named changes on new decks, with
100 per cell per change. The first uses the existing template source rule
with a 3/4 substitution probability at each split and the same 18
projections. The second uses the W8 move law with the current sources and
bank. Run the same test with 50 fit and 50 calibration decks per changed
cell. Recommend the first change that clears every corrected flag and
introduces none, or keep the current panels. These are finite source and
deck prior comparisons.

One worker, a 9,000-second macOS awake cap, and per-stage checkpoints.
Only explicit published notes, code, known summary receipts, four audited
public books, and the gated CSV are inputs. Historical packets and other
clones are outside the input scope.
