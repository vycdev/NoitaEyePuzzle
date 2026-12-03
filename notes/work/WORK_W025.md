# W025 — Price four removals in monotone copy maps (Codex worker, GPT-6.2 Sol, 2026-12-03T08:36:47Z–2026-12-03T08:43:41Z UTC)

## Result

The 18 original Eye copy-window maps needed 16–25 aligned deletions to become increasing in canonical base-5 order.
The 12 displacement groups produced zero four-deletion repairs, as did all 399 matched target-rank draws.
The fixed windows rule out an increasing map with up to four corrupt aligned sites in this chart.
Source copying, other rank charts and broader repair models remain open.

## Test as fixed before running

Fixed at 2026-12-03T08:38:11Z. Use the 18 original windows in the “One
diagnostic Eye application” table of [Copy cores](../COPY_CORES_20261105.md).
Use the CSV indices and canonical trigram values in
[`data/derived/trigrams.csv`](../../data/derived/trigrams.csv). Drop CSV
index 0, the message-specific header, from each of the nine messages in
E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Use zero-based half-open
body coordinates. Check CSV base-5 values and indices, the nine body
lengths, and equality-pattern agreement within each window. Allow only
the recorded positions and ascending base-5 order. No trims, alignment
shifts, reversals or alternative charts enter the menu.

Count the multiplicity of each aligned label pair. Sort unique pairs by
source rank, then find the maximum-weight chain strictly increasing in
both source and target rank. Strictness prevents two different pairs
from sharing either rank. Retaining a pair allows retaining all its
occurrences, so width minus the chain weight is the exact minimum
number of aligned deletions. Report a witness for each optimum.

Group the 18 windows by ordered message pair and signed displacement
`target_start - source_start`. Score each of the 12 groups by its
minimum window cost. Use the count of groups whose minimum is 1–4 as
the sole test statistic. Report all zero-cost windows and groups
separately. Draw 399 null menus with Python `random.Random(20261203025)`.
For each group in first-window order, permute the sorted union of target
labels uniformly, with independent permutations across groups and draws
and one shared permutation within each group. Hold source ranks and all
aligned sites fixed. This preserves the complete target repeat pattern,
within-group target overlap and each window's richness. Apply the same
group minimum and count to each draw. Use the inclusive upper tail
`p = (1 + # null counts >= Eye count) / 400`. SIGNAL requires at least
two groups with cost 1–4 and p ≤ .05. Zero positive groups yields NOTHING
for the 1–4 variant on these windows in this chart. A positive count
short of the joint rule is UNCLEAR. Zero-cost cases are descriptive and
receive no credit toward the positive-cost rule.

Before CSV access, check the optimizer against exhaustive aligned
deletions on every ordered pair of sequences of lengths 0–4 over three
ranks, 256 cases of lengths 5–10 seeded with `random.Random(20261203024)`
(alternating independent targets and relabelled sources), and six
ten-site plants with 0–5 disjoint adjacent swaps in the target plus a
repeated-pair case. The exhaustive test uses direct signs of all
retained comparisons, including equality. After accessing the fixed
windows, independently enumerate deletion masks through cost four for
each Eye window and check each reported optimum witness by direct
comparison. Any failed validation blocks interpretation.

The targeted checks in `notes/IDEAS.md` and `data/research-map.json`
found no completed test of this statistic. The [2240 gathering
note](../gather/GATHER_2240.md#ideas-none-run) and [checker
audit](../check/CHECK_2240.md#ideas) record I2240-4 and I2240-24 as
unrun. Step 1071 trimmed the same original windows to audit ciphertext
copy cores. Eye Facts 67 tested digit translations, digit permutations
and affine maps. None of those tests computes a tie-preserving
monotone deletion cost. The 246 aligned pairs cited in the gathering
note refer to a repaired panel. W025 uses the original 18 windows
specified in the queue.

Preflight correction at 2026-12-03T08:41:15Z. The first run stopped at the
header check before any window or null scores were computed. The shared
glyph 66 belongs to CSV index 1, the first body position. The frame check
now expects 66 there. The index-0 drop, window coordinates, rank order,
null and decision rule were fixed as before. [Row layout](../ROWLAYOUT_20261126.md)
· [Framing implementation](../../scripts/rl1824_layout.py#L136).

## What was run

Ran `python3 -B scripts/work/W025/monotone_copy_maps.py` with Python
3.9.6 and one process. The scored run began at 2026-12-03T08:41:28Z and
ended at 2026-12-03T08:41:31Z. It took 3.03 seconds, including 0.52 seconds
for the synthetic controls. The menu covered 18 observed windows with
515 aligned positions counted with window multiplicity, 7,182 permuted
window scores and 4,788 group permutations. The compact receipt records
the input and script hashes, both seeds, every optimum witness and all
399 rows of group minima. A second execution reproduced every
deterministic receipt field. [Script](../../scripts/work/W025/monotone_copy_maps.py)
· [Receipt](../../results/work/W025/monotone_copy_maps.json).

## Results

The exhaustive deletion oracle agreed on all 7,381 short sequence pairs,
256 seeded pairs and seven plants. The Eye witnesses passed direct
comparison, including ties. An independent conflict-mask check exhausted
all 503,549 deletion sets of sizes 0–4 across the 18 Eye windows, with
zero valid sets.

| Window | Aligned spans | Width | Distinct pairs | Exact deletions |
|---:|---|---:|---:|---:|
| 0 | E1[52:77] → E2[64:89] | 25 | 22 | 16 |
| 1 | W1[61:86] → E2[36:61] | 25 | 20 | 18 |
| 2 | W1[28:56] → E2[33:61] | 28 | 21 | 21 |
| 3 | W1[59:86] → E2[69:96] | 27 | 22 | 17 |
| 4 | W1[31:56] → E2[71:96] | 25 | 20 | 17 |
| 5 | E3[62:90] → E4[71:99] | 28 | 25 | 18 |
| 6 | E3[62:90] → W4[74:102] | 28 | 25 | 21 |
| 7 | E3[62:90] → E5[72:100] | 28 | 25 | 21 |
| 8 | E4[67:101] → W4[70:104] | 34 | 27 | 24 |
| 9 | E4[81:107] → W4[84:110] | 26 | 23 | 18 |
| 10 | E4[56:89] → E5[57:90] | 33 | 30 | 25 |
| 11 | E4[67:97] → E5[68:98] | 30 | 25 | 21 |
| 12 | E4[70:98] → E5[71:99] | 28 | 25 | 20 |
| 13 | E4[71:99] → E5[72:100] | 28 | 25 | 20 |
| 14 | W4[67:100] → E5[65:98] | 33 | 28 | 24 |
| 15 | W4[73:101] → E5[71:99] | 28 | 25 | 20 |
| 16 | W4[74:102] → E5[72:100] | 28 | 25 | 20 |
| 17 | W4[33:66] → E5[32:65] | 33 | 27 | 22 |

Window 0's best chain retains nine sites through seven distinct pairs.
Pairs 71→41 and 74→57 each retain two tied sites. Windows 10 and 17
retain eight and eleven sites, respectively. These witnesses describe
glyph ranks.

The duplicate groups 8/9, 10–13 and 14–16 have minima 18, 20 and 20.
Across the 12 groups the minima span 16–22. Zero windows and zero groups
have cost zero. Zero groups have cost 1–4. All 399 null menus likewise
give zero groups at cost zero and zero at cost 1–4. The inclusive upper
tail is `400/400 = 1.0`.

## Limits

The exact bound is for aligned deletions in the 18 original windows and
the canonical increasing chart. The null conditions on those windows and
their label patterns, with independent rank permutations between
groups that can still share messages or spans. Its count is zero
throughout the finite sample. Other alignments, larger edits and the
relationship of the windows to hidden text remain unresolved. The
screen yielded glyph chains only.

## Next

If an independently documented glyph order surfaces, predeclare that
single order and rerun the same fixed-window screen (30 minutes).

WORK_SUMMARY id=W025 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
