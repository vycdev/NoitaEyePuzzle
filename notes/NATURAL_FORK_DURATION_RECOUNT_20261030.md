# Independent natural fork-duration recount — step 562

**NATURAL_K_AGREES.** An independently written literal-context counter reproduces all nine step 490 histograms, fork counts, context counts, and overlap counts exactly. The pooled count is **5,775,609**; both equal-book language-mixture histograms match canonically, including every probability. No discrepancy affects step 490's conclusions. This verifies the natural duration census, not the pilot's cipher simulations or its inference about any ciphertext. No readable unknown text appeared.

Started 2026-10-30 07:11:49 UTC; the nonsleeping Mac's UTC elapsed time is conservatively charged as awake, under the three-hour cap. One active worker, no external input or Eye data. [Stage clocks](../results/natural_fork_duration_recount_20261030/CLOCK.jsonl) include book checkpoints and the rebuild. All text sources are public pinned books, and all source bytes pass the catalogue size and SHA-256 checks.

## Exact definition

The [490 note](RISING_HAZARD_THEORY_20261030.md#L61) defines a fork as two within-book positions with the same immediately preceding ten normalized characters but different current characters; pairs are unordered, positions may overlap, and no cross-book pairs occur. The [original counter](../../NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030/natural490.cpp#L14) lines 14–24 makes this precise: position `p` must satisfy `p >= 10` and `p + 128 < length`. For each pair, K begins at the unequal current symbols, K=1 if the next aligned symbols agree, and is the number of consecutive unequal aligned symbols before the first equality. The loop stops at 128; K≥128 is recorded in bin 128 as right-censored. Even if equality happens exactly at offset 128, the recorded value is 128 and treated as censored. Pairs too close to the end are excluded entirely, rather than included as short censored observations. The note's phrase “128 subsequent characters” is consistent with the strict code condition; the code settles the boundary. Its assertion about a phrase of at least ten means a fork is counted once for the immediately preceding ten, regardless of how much longer the common prefix is.

[Original normalization](../../NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030/natural490.py#L7) lines 7–21 strips Gutenberg START/END wrappers if present, uppercases, replaces each run outside A–Z (English) or A–Z/ÄÖÅ (Finnish) with one space, and strips edge spaces. Space is a symbol, yielding alphabets of 27 and 30. Independent string keys here replace the original base-31 encoding. Source sampling for the reported 490 language law is uniform over books, then uniform over eligible pairs within each book ([490 Python](../../NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030/natural490.py#L27), lines 27–34), not pooled-pair weighting.

## Controls and census

All controls passed after one permitted fixture repair. Expected values were fixed before running: two constructed forks at K=3 and K=7, no fork for unique contexts, and zero eligible pairs for a fork too close to the book end. The first fixture's constant padding inadvertently created 1,082 additional forks; the [first receipt](../results/natural_fork_duration_recount_20261030/CONTROLS_FIRST.json) preserves the failure. The sole repair replaced that padding with deterministic pseudorandom bytes; all expectations remained unchanged. The 2,000-character first-book control compares every count and all bins against an independently implemented quadratic literal-pair enumeration: 1,233 forks, full canonical match. [Final controls](../results/natural_fork_duration_recount_20261030/CONTROLS.json).

Mean uses bin 128 as truncated exposure, not an estimate of the unobserved tail; median is the lower empirical median. The per-book histogram 1–63 and 64+ and the complete 1–128 original-compatible histogram are in [CENSUS.json](../results/natural_fork_duration_recount_20261030/CENSUS.json), with language-level pair-weighted histograms. The 64+ bin includes censored 128.

| Book | Language | Forks | Mean K | Median | P(K≤4) | P(5≤K≤8) |
|---|---|---:|---:|---:|---:|---:|
| 1400 | EN | 1,199,351 | 12.977 | 9 | .2901 | .1886 |
| 1342 | EN | 1,027,532 | 13.511 | 9 | .2835 | .1811 |
| 5186 | EN | 1,699,486 | 13.506 | 9 | .2810 | .1985 |
| 11940 | FI | 253,948 | 13.984 | 9 | .2988 | .1774 |
| 13691 | FI | 307,886 | 13.913 | 9 | .2930 | .1770 |
| 13920 | FI | 541,969 | 13.810 | 9 | .2830 | .1842 |
| 36190 | FI | 222,059 | 14.209 | 10 | .2823 | .1780 |
| 7000 | FI | 288,739 | 12.629 | 7 | .3625 | .1681 |
| 45046 | FI | 234,639 | 14.067 | 10 | .2768 | .1853 |

Equal-book EN mean 13.3313, P(K≤4) .28487, P(5–8) .18940; FI mean 13.7686, P(K≤4) .29939, P(5–8) .17832. For comparison, pair-weighted EN mean 13.3457, P(K≤4) .28444; FI mean 13.7471, P(K≤4) .29837. Both pooled-pair medians are 9. Every per-book count and histogram equals 490; equal-book probability arrays also compare exactly after JSON round-trip and sorted serialization.

## Natural cross-body prefixes

The extension reconstructs 558's U1 independent book windows and U2 consecutive chunks using its main seed 558100000, trial-specific RNG formula, cyclic equal-book selection, and 512 packets per language and source ([558 code](../results/natural_sharing_spectrum_unplanted_20261030/spectrum.py#L62), lines 62–71 and 104–111). Body lengths are 98/102/117/101/136/123/118/119/113. For each of the 36 unordered body pairs, start at the aligned body beginnings; require a nonempty literal shared prefix followed by unequal symbols before either body ends. K counts the consecutive unequal symbols after that fork until first aligned equality; if a body ends first, its observed unequal run is right-censored and recorded separately. Pairs with no shared prefix, or with no fork before a body ends, are excluded. Unlike the whole-book law, no ten-character minimum prefix is imposed: this is a body-prefix selection, not a replication of the original sampling scheme. [FRAMED.json](../results/natural_fork_duration_recount_20261030/FRAMED.json) contains per-pair counts, prefix lengths, observed duration histograms, censored bounds, and early/late masses. Indices 1–9 follow the stated length order. Each fraction below divides observed stops in the band by all eligible forks, including censored ones; thus it is a lower bound when censoring could occur in that band.

| Language/source | Forks | Observed K 1–4 / forks | Observed K 5–8 / forks | End-censored |
|---|---:|---:|---:|---:|
| EN U1 | 1,492 | .2795 | .1957 | 1 |
| EN U2 | 1,496 | .2774 | .1811 | 1 |
| FI U1 | 1,330 | .2579 | .1684 | 0 |
| FI U2 | 1,376 | .2594 | .1802 | 1 |

All four have more short than late observed durations, as does the whole-book mixture. English masses are close to the whole-book values; Finnish short masses are about four percentage points lower, while late masses differ by about one point or less. These are descriptive differences from different prefix and weighting rules, with correlated packet pairs, no uncertainty test and no Eye ciphertext comparison.

## Rebuild

A fresh empty generated output directory was populated only with the two task source files, then the full controls, nine-book census and framed extension were rerun. JSON round-trip/sorted canonical comparisons match for controls, book checkpoints, census and all 36-pair framed outputs ([rebuild receipt](../results/natural_fork_duration_recount_20261030/REBUILD.json)). No original 490 code was imported or executed; the counter and brute-force verifier are [counter.cpp](../results/natural_fork_duration_recount_20261030/counter.cpp) and [recount.py](../results/natural_fork_duration_recount_20261030/recount.py). No fitted recovery, gate credit, Eye input or family exclusion follows.
