# W031 — Bound the seed alphabet for two LZW Clears (Codex worker, GPT-6.2 Sol, 2026-12-03T08:56:56Z–2026-12-03T09:04:20Z UTC)

## Result

The deadline test rules out a 27-entry seed for all 56 W008 marker pairs in both directions, even with separate charts for each body.
One forward pair, (53, 63), passes with 30 entries, a separate chart per body, and an omitted initial code in E3.
Sharing the chart across all nine bodies requires at least 65 seed entries in the better direction.
Eighty-seven of 199 matched shuffles tied or exceeded the one-pair survivor count (p = .440). Greedy encodability and plaintext remain unknown.

## Test as fixed before running

Fixed at 2026-12-03T08:58:55Z, before opening the Eye CSV or the W008 survivor receipt.

Use the canonical E1, W1, E2, W2, E3, W3, E4, W4, E5 bodies in `data/derived/trigrams.csv`, trimming CSV index 0 from each panel as W008 did. Read the W008 survivor and corpus digest receipt from `results/work/W008/screen.json`, and reuse `scripts/work/W008/screen_clear.py` to validate input and replay the duplicate-pair screen. Require exactly the same 56 unordered global Clear-label pairs and corpus digest before grading. Test both orientations, reversing each trimmed body separately. Every occurrence of either reserved label starts a new reset segment. Empty segments contribute no constraints. A body can omit zero or one initial data code in the oriented stream before any visible Clear. No omission carries through a Clear, including a leading Clear.

Use zero-based compact data indices with the Clear codes removed from the numbering. With a seed of D entries and actual phrase position j within a segment, a visible data code has index at most D+j−1. At j=0 the bound is the last seed code. At j≥1 it allows the one next-index decoder case. Take the minimum j for each label across all its occurrences and reset segments. Test a fixed injective chart per body, then one fixed injective chart pooled across all bodies. For a profile, sort labels by (deadline j, label), assign zero-based indices in that order, and take D_min = max(1, max over ranks k of k−j), where k is one-based. At a deadline j there are only D+j available indices for all labels due by j. A sorted rank exceeding that capacity is a certificate, and a sorted assignment within every bound is a witness for availability. For each failed cap retain the smallest overfull deadline j and D+j+1 distinct labels due by that deadline, with a binding occurrence for each label.

At fixed markers, orientation and chart scope, adding the optional omission can only relax deadlines. The all-one case therefore gives the exact smallest seed over the 2^9 bodywise prefix combinations, with the all-zero case as a sensitivity check. This gives 112 marker-and-orientation rows and 448 combinations of row, chart scope and prefix endpoint. Each row has nine local profiles and one pooled profile at each endpoint. Tabulate D_min and pass counts at both D=27 and D=30. For the per-body model the global minimum is the maximum of the nine local minima. Preserve the first violation for each failing local profile and each failing pooled profile at each cap and prefix endpoint.

Before Eye access, compare the ranked test against literal enumeration of injective assignments for all deadline vectors on zero through four labels with deadlines 0 through 3, at D=1 through 4. Use literal greedy LZW round trips with D=2, 27 and 30 as positive controls, including two distinct Clears, next-index, missing first data code and reversed storage. Check a hand-built early-deadline failure and a hand-built cross-body pooling failure. Independently replay the target profiles via cumulative unions of adjusted segment prefixes and check their first-overfull certificates.

Use 199 fresh shuffled packets from W008's body-histogram and no-adjacent-double null, with Python `random.Random(20261203031)`, draws in replicate then natural body order and W008's 1,000 proposals per body cap. Rerun the whole 3,403-pair × two-orientation W008 filter in every null before the D=30 per-body availability screen. Use one menu-wide statistic, the number of unique marker pairs passing in at least one orientation with D≤30 in the most permissive chart and prefix model. Compare its upper tail with ties and the plus-one correction. D=27 and the shared chart are nested restrictions and receive no separate significance tests.

If the most permissive model has no survivor at D≤30, report NOTHING for the tested caps, with exact finite certificates. If there are survivors, report SIGNAL only if the predeclared upper-tail rank is ≤.05, otherwise UNCLEAR. A surviving assignment verifies availability alone. A failed implementation control blocks grading. An incomplete null leaves surviving cases UNCLEAR and does not invalidate an independently replayed deterministic exclusion. There is no plaintext recovery or gate run.

Prior work includes the shared no-internal-marker rule in `dynamic-dictionary-index-capacity`, the interval rule in `lzw-reset-intervals`, the prior one-visible-Clear screen, and I2140-3/W008's repeated-pair screen for two Clears. The frozen-table bound uses a different growth law. The targeted ledger and map search found no completed bound over the W008 survivors. W031 applies the index bound after every visible Clear and allows the more permissive per-body chart. The corpus helper was read for conventions. Its normalization entry point writes outside the work item's allowed paths. [Research map](../../data/research-map.json), [Idea ledger](../IDEAS.md), [I2140-3 check](../check/CHECK_2140.md), [W008](WORK_W008.md)

## What was run

Python 3.9.6, one process at a time. The controls ran at 2026-12-03T09:02:04Z. The Eye and null screen began at 2026-12-03T09:02:08Z, and the independent replay completed at 2026-12-03T09:02:33Z.

| Command | Runtime | Receipt |
| --- | ---: | --- |
| `python3 -B scripts/work/W031/audit_deadlines.py controls` | 0.049 s | [Synthetic controls](../../results/work/W031/controls.json) |
| `python3 -B scripts/work/W031/screen_deadlines.py` | 22.834 s | [Eye and null counts](../../results/work/W031/screen.json), [Eye minima](../../results/work/W031/eye_minima.json) |
| `python3 -B scripts/work/W031/audit_deadlines.py replay` | 1.152 s | [Independent prefix-union replay](../../results/work/W031/replay.json) |

The CSV digest and all 56 survivor identities matched W008. The nine trimmed bodies contained 1,027 data-or-marker cells. The Eye run evaluated 2,240 chart profiles across the 112 pair-and-direction rows and both omission endpoints, for 4,480 cap checks. The null stage accepted 1,791 shuffled bodies from 7,026 proposals and searched the full 6,806 W008 pair-and-direction settings per packet before scoring the survivors.

## Results

Ranges give the minimum and maximum required seed sizes over the 56 pairs. Counts are pairs passing the stated cap out of 56 in each row. The omission column refers to the allowed initial data code in each body.

| Initial omission | Direction | Chart | Required seed range | Pass at D=27 | Pass at D=30 |
| --- | --- | --- | ---: | ---: | ---: |
| Zero | Forward | Per body | 31–49 | 0 | 0 |
| Zero | Reverse | Per body | 32–47 | 0 | 0 |
| Zero | Forward | Shared | 65–72 | 0 | 0 |
| Zero | Reverse | Shared | 67–75 | 0 | 0 |
| One | Forward | Per body | 30–49 | 0 | 1 |
| One | Reverse | Per body | 32–47 | 0 | 0 |
| One | Forward | Shared | 65–72 | 0 | 0 |
| One | Reverse | Shared | 67–75 | 0 | 0 |

For forward (53, 63) the nine one-omission local minima are 20, 1, 17, 16, 30, 6, 26, 24 and 27 in natural order. E3 alone needs the omission at D=30. Without it, E3 first exceeds capacity at j=13 with 44 labels due and only 43 indices available. With it, D=27 still fails in E3 at j=11 with 39 due and 38 available. Sharing the chart at D=30 first fails at j=2 with 33 due and 32 available even with all omissions. The reviewed outputs were chart minima, marker labels, and these first-overfull certificates. Certificate coordinates are zero-based in the trimmed forward bodies, including for reverse tests. [Zero omitted, D=27](../../results/work/W031/overfull_h0_D27.csv), [zero omitted, D=30](../../results/work/W031/overfull_h0_D30.csv), [one omitted, D=27](../../results/work/W031/overfull_h1_D27.csv), [one omitted, D=30](../../results/work/W031/overfull_h1_D30.csv)

The null had a minimum, median and maximum of 0, 0 and 213 qualifying pairs. Of 199 packets, 112 had zero, 14 tied the Eye count of one, and 73 exceeded it. The predeclared upper tail is (14 + 73 + 1)/200 = .440, giving UNCLEAR.

The sorted test agreed with exhaustive charts in all 1,364 tiny comparisons. The D=2, 27 and 30 literal plants passed 320 segment round trips across the orientation and omission variants, including 172 next-index events. The hand-built early failure had four labels due by j=1 at D=2, and the pooling control needed four seeds despite each body needing two. The prefix-union replay checked all 2,240 Eye profiles and verified 2,209 first-overfull certificates covering 84,926 binding occurrences.

## Limits

The exclusions apply to fixed injective data indices, two fixed visible Clear labels as the only internal resets, the stated trim and directions, at most one omitted initial data code per body, and one entry of growth per nonterminal phrase boundary. The 65-entry shared minimum is exact for index availability within that framing. The sole 30-entry survivor still needs a legal sequence of canonical greedy extensions. Code reuse, freeze or eviction, other framing, additional hidden codes or resets, and alternative label mappings remain open. The shuffle comparison preserves lengths, body label counts and absence of adjacent doubles while randomizing the openings and other positional structure.

## Next

Try to derive an unavoidable repeated extension in forward E3 for (53, 63) at D=30, where the initial omission is required. Validate the rule on literal greedy plants before applying it as an exclusion. About 45 minutes.

WORK_SUMMARY id=W031 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=7
