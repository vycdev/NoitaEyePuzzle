# Reference stream sharing spectrum — step 567

**REFERENCE_PASSAGE_REUSE:** K0 and both matched LF4-TC5/TC6 source arms are BEYOND the specified U2 threshold after masking. All 464 arm records exceed their language's U2 95th percentile for ≥16 coverage. No unknown readable text was sought or appeared. This is synthetic source analysis, not an Eye fit, cipher signal, family exclusion, or recovery-gate credit.

The independent counter enumerates cross-body exact maximal occurrence pairs and unions covered positions in each body; spaces count. At each threshold, coverage divides by all 1,027 positions, including openings. For masked coverage, each pair is compared only after removing the planned shared opening from **both** bodies; a match crossing the boundary is clipped there and assessed at its remaining length. Different pairs have different cutoffs. The outside-opening longest run uses the same pair-specific restriction. This masking is stricter than simply discarding matches wholly contained in the opening; shifted matches with either occurrence inside the pair's opening are also excluded. The requested BEYOND rule compares masked ≥16 coverage to the **unmasked** step 558 U2 p95: EN 13.77%, FI 14.11%. This is a conservative cross-definition threshold, not a new masked U2 distribution.

All triples below are empirical linearly interpolated 2.5th / median / 97.5th percentiles, in percent except longest. TC5 and TC6 share exactly the same source in each of 40 matched groups (20 EN, 20 FI), including 8 pilot and 32 main groups; their rows are therefore identical and are not independent samples.

| Source/language (n) | Full ≥8 | Full ≥16 | Full ≥32 | Masked ≥8 | Masked ≥16 | Masked ≥32 | Masked longest | Class |
|---|---|---|---|---|---|---|---|---|
| K0/en (192) | 60.65/70.11/78.60 | 33.67/45.37/58.62 | 0.00/0.00/12.86 | 51.80/62.51/71.73 | 21.74/33.30/48.41 | 0.00/0.00/12.86 | 25.00/31.00/41.00 | BEYOND |
| K0/fi (192) | 63.27/70.30/78.80 | 35.97/46.54/57.16 | 0.00/0.00/17.18 | 54.95/62.46/71.11 | 23.12/34.27/47.73 | 0.00/0.00/17.18 | 25.00/31.00/42.00 | BEYOND |
| LF4-TC5/en (20) | 65.01/69.81/74.89 | 39.62/46.06/52.14 | 0.00/3.12/19.13 | 55.71/63.73/67.45 | 26.76/33.89/39.61 | 0.00/3.12/19.13 | 25.95/31.50/44.15 | BEYOND |
| LF4-TC5/fi (20) | 65.14/70.89/78.17 | 34.64/47.86/55.73 | 0.00/3.12/12.57 | 55.74/63.39/69.95 | 22.39/35.44/46.89 | 0.00/3.12/12.57 | 26.48/31.50/35.57 | BEYOND |
| LF4-TC6/en (20) | 65.01/69.81/74.89 | 39.62/46.06/52.14 | 0.00/3.12/19.13 | 55.71/63.73/67.45 | 26.76/33.89/39.61 | 0.00/3.12/19.13 | 25.95/31.50/44.15 | BEYOND |
| LF4-TC6/fi (20) | 65.14/70.89/78.17 | 34.64/47.86/55.73 | 0.00/3.12/12.57 | 55.74/63.39/69.95 | 22.39/35.44/46.89 | 0.00/3.12/12.57 | 26.48/31.50/35.57 | BEYOND |

For context, step 558 used 512 packets per arm and reports median / p95 / p99, not the central percentile convention above; these are the original **unmasked** bands:

| Language/source | ≥8 | ≥16 | ≥32 |
|---|---|---|---|
| en/U1 | 8.57/18.25/23.00 | 0.00/3.12/5.22 | 0.00/0.00/0.00 |
| en/U2 | 18.89/39.02/49.88 | 0.00/13.77/26.24 | 0.00/6.90/13.94 |
| en/U3 | 20.45/27.60/32.48 | 12.85/14.18/17.12 | 0.00/0.00/0.00 |
| fi/U1 | 3.85/10.52/14.36 | 0.00/3.12/9.13 | 0.00/0.00/0.00 |
| fi/U2 | 12.46/28.91/49.27 | 0.00/14.11/33.30 | 0.00/6.43/21.25 |
| fi/U3 | 17.23/22.30/24.63 | 12.85/16.55/20.70 | 0.00/0.00/0.00 |

The K0 masked ≥16 Spearman correlations across 384 groups are S2 **+0.0710** (p=.1651), E8 **−0.0637** (p=.2128), and Lmax **+0.0305** (p=.5507). These weak associations give no evidence that variation in this sharing measure explains their group-to-group variation; they do not establish absence of an effect or exclude other source mechanisms. These exploratory p-values are unadjusted, groups reuse books, and ties are handled by average ranks. S2/E8 are joined by unique trial to step 515 saved scores. Step 557's ignored per-group run output was unavailable in the inspected clone; Lmax was independently recomputed from step 515's saved ciphertext using step 557's exact post-first-mismatch 64-position definition. Its EN and FI central nearest-rank values 2/3/7 and 2/3/8 and 0/192 and 1/192 ≥13 reproduce the published step 557 aggregate. No Eye projection was accessed.

## Controls and provenance

Controls expected 100% at all thresholds for nine identical 40-character bodies; for two bodies with one shared 20-character fragment among nine shuffled disjoint-symbol 40-character bodies, exactly 40/360 at ≥8 and ≥16 and 0 at ≥32; shuffled bodies 0 at ≥16; and a 24-character common opening masked from a two-body toy, 0 at all thresholds. All passed. The 64-packet rebuild of each 558 U1/U3 arm used its exact main seeds, book cycling and pinned normalization: median ≥8/16/32 was EN U1 9.01/0/0, U3 20.06/12.85/0; FI U1 3.31/0/0, U3 17.43/12.85/0 percent. Each falls inside the recorded 558 p95 range with a 10% lower sanity bound for U3 ≥8/16; these descriptive bounds are not confidence intervals. The first harness mistakenly used ordered distinct backgrounds for the 20-character fixture, although its expected coverage passed; the fixture was corrected to shuffle the backgrounds and the entire gated sequence rerun once. No analysis parameters changed. Both runs and checkpoints are retained in CLOCK; the final controls and outcomes are in CONTROLS.

Pilot records the first 32 source trial IDs, book and start, all nine body positions, source hashes, 36 planned and observed pairwise opening lengths and coverage. All 36 observed lengths equal the planned lengths in every K0 and LF4 group. Each serialized plaintext hashes to its saved source hash; K0's whole saved stream matches the published SHA-256 and all TC5/TC6 paired source hashes match. Opening lengths are 24 for E1/W1/E2 pairs; 20 for E4/W4/E5 pairs; 9 for other pairs within E3/E4/W4/E5; 5 for other pairs within W2/E3/W3/E4/W4/E5; 2 across those top branches. The 32 evenly spaced K0 rows reconstructed in a fresh empty owned directory match canonical JSON. The output retains mappings and numeric coverage without copying plaintexts into tracked files.

Started 2026-10-30 07:13:44 UTC, charged conservatively as awake; the final main checkpoint was 07:16:33 UTC. One worker, no Eye input or private fixture, no external contact, and no recovery-gate run. Source books and streams were read from the specified local clones; source reuse and designed forks limit generalization to other natural text. Full per-group rows are ignored generated output; [code](../results/reference_stream_sharing_spectrum_20261030/sharing567.py), [counts](../results/reference_stream_sharing_spectrum_20261030/COUNTS.json), [pilot mapping](../results/reference_stream_sharing_spectrum_20261030/PILOT.json), [controls](../results/reference_stream_sharing_spectrum_20261030/CONTROLS.json), [rebuild](../results/reference_stream_sharing_spectrum_20261030/REBUILD.json), and [clock](../results/reference_stream_sharing_spectrum_20261030/CLOCK.jsonl) are the compact receipts.

NEXT: Repeat the K0 family comparison on fresh sources that preserve the opening tree while matching the U1–U3 masked sharing spectrum, with matched keys and synthetic-only evaluation.
