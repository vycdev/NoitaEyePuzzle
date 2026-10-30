# Unplanted natural sharing spectrum — step 558

Frozen before synthetic draws, 2026-10-30 07:04:37 UTC. One worker, UTC elapsed conservatively charged as awake, 2.5-hour cap. The nine pinned books are 1400, 1342, 5186 (English), 11940, 13691, 13920, 36190, 7000, 45046 (Finnish), authenticated against the existing fingerprint catalogue and read from the main checkout. Normalize by stripping Gutenberg wrappers, uppercasing and collapsing non-alphabet runs to spaces, retaining A–Z for English and A–Z/ÄÖÅ for Finnish. Spaces are characters. Lengths are 98/102/117/101/136/123/118/119/113.

U1: nine independently uniformly sampled windows in one book. U2: nine consecutive nonoverlapping chunks from one uniformly sampled start. U3: U1 with only literal shared prefixes copied from donors: all nine share 2; W2/E3/W3/E4/W4/E5 share 5; E3/E4/W4/E5 share 9; E4/W4/E5 share 20; E1/W1/E2 share 24. No splice, substitution or cipher. Source book selection cycles uniformly within each language; pilot and main seeds are distinct. Letter null shuffles characters within each body; word null shuffles non-space runs while retaining the ordered space runs. All positions are in the coverage denominator; cross-body maximal matches may overlap, and each pair of occurrences counts once. Coverage at each threshold is the union of positions covered by maximal matches at least that long. Longest is over all cross-body literal matches, including those shorter than 8. Main reports empirical linear-interpolated percentiles and fraction of packets with nonzero word-null coverage at each length. No Eye ciphertext is read or compared.

Control expectations frozen before execution: three-body ABCDX/ABCDY/ZBCDZ, minimum 3: three matches, coverage 4/4/3; one all-distinct body, minimum 2: zero, coverage 0; identical ABCDEF bodies, minimum 4: one, coverage 6/6; two bodies sharing only ABCDEFGHIJKLMNOPQRST: exactly one 20-character maximal match at thresholds 8 and 16. Canonical comparisons round-trip both operands through JSON and sorted dumps. A failed control may be repaired and rerun once; a second failure stops the task. Pilot uses 32 packets per source and language; U3 must have greater mean 16-coverage than U1 in both languages. Main uses 512 per source and language; 32 main packets are rebuilt from an empty directory and compared canonically.

## Results

**SPECTRUM_MEASURED.** All five finite controls passed on the first run, and 32 diversified main packets rebuilt from an empty directory matched canonically. The original first-32 replay also passed; the diversified replay replaced it to cover all six source/language arms. No readable unknown text was sought or appeared.

Pilot mean 16-coverage: English U1 0.103% versus U3 13.282%; Finnish U1 0.304% versus U3 13.501%. The frozen separation check passed in both languages.

Coverage percentages below are median / 95th / 99th percentile across 512 packets per source and language. Maximum-match counts include occurrence-pair multiplicity, and all positions including openings contribute to coverage.

| Language | Source | ≥8 | ≥16 | ≥32 | Maximal matches median / p95 / p99 | Longest median / p95 / p99 |
|---|---|---|---|---|---|---|
| EN | U1 | 8.57/18.25/23.00 | 0.00/3.12/5.22 | 0.00/0.00/0.00 | 5.00/15.00/22.78 | 11.00/16.00/26.78 |
| EN | U2 | 18.89/39.02/49.88 | 0.00/13.77/26.24 | 0.00/6.90/13.94 | 13.00/33.45/56.56 | 15.00/35.00/50.45 |
| EN | U3 | 20.45/27.60/32.48 | 12.85/14.18/17.12 | 0.00/0.00/0.00 | 14.00/23.00/29.00 | 24.00/25.00/27.00 |
| FI | U1 | 3.85/10.52/14.36 | 0.00/3.12/9.13 | 0.00/0.00/0.00 | 2.00/7.00/9.00 | 9.00/16.00/27.89 |
| FI | U2 | 12.46/28.91/49.27 | 0.00/14.11/33.30 | 0.00/6.43/21.25 | 8.00/21.00/36.89 | 13.00/33.00/57.89 |
| FI | U3 | 17.23/22.30/24.63 | 12.85/16.55/20.70 | 0.00/0.00/0.00 | 11.00/16.00/18.00 | 24.00/25.00/27.00 |

Word-shuffle survival is the percentage of packets with any cross-body coverage at each threshold, not the percentage of original matches preserved. The letter-shuffle survival values are shown alongside it; both nulls are computed separately within each body.

| Language | Source | Word survival ≥8 / ≥16 / ≥32 | Letter survival ≥8 / ≥16 / ≥32 |
|---|---|---|---|
| EN | U1 | 94.92% / 0.98% / 0.00% | 0.00% / 0.00% / 0.00% |
| EN | U2 | 99.80% / 3.32% / 0.00% | 0.20% / 0.00% / 0.00% |
| EN | U3 | 100.00% / 5.27% / 0.00% | 0.00% / 0.00% / 0.00% |
| FI | U1 | 87.11% / 0.20% / 0.00% | 0.00% / 0.00% / 0.00% |
| FI | U2 | 99.22% / 3.52% / 0.00% | 0.00% / 0.00% / 0.00% |
| FI | U3 | 100.00% / 25.39% / 0.00% | 0.00% / 0.00% / 0.00% |

Each language uses its books in cyclic order, giving 170–171 packets per English book and 85–86 per Finnish book in each source arm. [Full per-book and pooled summaries](../results/natural_sharing_spectrum_unplanted_20261030/SUMMARY.json) include median, p95, p99 and nonzero fractions for all three arms and all metrics; the pooled values are packet-weighted. Rare coincidental overlap or repeated passages are part of U1, and U2 can contain natural nearby repetition. The U3 skeleton contributes coverage by construction; no causal claim or Eye comparison follows. The word null preserves word fragments and space runs, but rearranges their positions, so it is a descriptive within-body null.

[Controls](../results/natural_sharing_spectrum_unplanted_20261030/CONTROLS.json), [pilot and power](../results/natural_sharing_spectrum_unplanted_20261030/POWER.json), [book pins](../results/natural_sharing_spectrum_unplanted_20261030/SOURCES.json), [replay](../results/natural_sharing_spectrum_unplanted_20261030/REPLAY.json), [stage times](../results/natural_sharing_spectrum_unplanted_20261030/CHECKPOINTS.jsonl), [code](../results/natural_sharing_spectrum_unplanted_20261030/spectrum.py), and [bulk manifest](../results/natural_sharing_spectrum_unplanted_20261030/GENERATED_MANIFEST.json) provide receipts. Pilot/main/replay seeds, deterministic book order and definitions are in the code. Main records and replay data are ignored local generated artifacts.

Started 07:04:37 UTC; controls passed 07:05:38, pilot finished 07:05:39, main finished 07:06:04; diversified replay and closeout stayed within the 2.5-hour cap. UTC elapsed is conservatively treated as awake. No Eye input, cipher, private fixture, historical answer, game, external post or other process was accessed. No gate credit or family exclusion follows.

NEXT: Independently replicate the natural-sharing spectrum on additional pinned prose books, using the same cross-body occurrence and word-shuffle definitions without Eye fitting.
