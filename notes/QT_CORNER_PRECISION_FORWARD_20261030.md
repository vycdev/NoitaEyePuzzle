# QT corner precision forward comparison — 2026-10-30

**ADVANTAGE_UNRESOLVED.** The sole prespecified one-sided exact McNemar test gives p = 0.425277; it does not establish QT corner advantage. This is a synthetic report-only comparison and does not establish equality or exclude either family.

In 256 matched blocks, K0 had 14 corners and QT_TC6_3 had 16: neither 227, K0-only 13, QT-only 15, both 1. The paired QT − K0 difference is +0.0078125 (0.78 percentage points), with descriptive fixed-book stratified paired bootstrap 95% interval [−0.03125, 0.046875]. J fell from 116/256 to 55/256, a paired difference of −0.23828125 (bootstrap interval [−0.3046875, −0.171875]); this is the joint-floor price. A corner advantage would not itself mean the floors are preserved.

## Frozen population and rule

Sixteen excluded pilot pairs begin at 629000000 and 256 fresh main pairs at 629100000; fixed residue-based selection yields 128 English and 128 Finnish, without outcome replacement. English book counts are 1400:43, 1342:43, 5186:42; Finnish 11940:22, 13691:22, 13920:21, 36190:21, 7000:21, 45046:21. The authenticated 582 source/key/public-book closure (65/65 files match, manifest SHA-256 95dc795c561728a0da5c7b6b43f55b8b3d484e1710c9699aec1db4cca0edf133) and 597 shared factory/discovery were used. Paired cells share source, deck, read bank, shuffle and nested tape; QT has three queued letters, moving reader, TC6, per-body blank reset, transient guard and emit-before-update. K0 uses its original current-symbol action.

J requires passages ≥18, extras ≥13, closures ≥69 (UNKNOWN fails), noncommutation ≥119, triangle ≥25 and zero conflicts. C additionally requires recurrent S2 in [45,95], occupancy 1–4 ≤6/144, occupancy 5–8 ≥8/144, defined actual opportunities and zero adjacent doubles. Rates use integer cross-products. Offset and E8 are descriptive. The only success criterion is one-sided exact McNemar p ≤0.05 for QT-only versus K0-only; no interval or minimum observed count is an additional condition.

## Main results by language

| Cell | Language | Passages | Extras | Closures | Noncommuting | Triangle/conflict | J | C | Doubles blocks |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| K0 | EN | 122 | 125 | 120 | 123 | 61 | 57 | 9 | 0 |
| K0 | FI | 115 | 123 | 111 | 121 | 63 | 59 | 5 | 0 |
| QT_TC6_3 | EN | 101 | 109 | 101 | 100 | 32 | 29 | 9 | 0 |
| QT_TC6_3 | FI | 101 | 109 | 100 | 105 | 30 | 26 | 7 | 0 |

Each row has 128 blocks. The triangle column includes the zero-conflict requirement. S2, E8 and offsets below are minimum / first quartile / median / third quartile / maximum. Occupancy entries are pooled hits/opportunities; all five denominators are actual measured opportunities.

- **K0_en:** S2 [35, 59, 74.5, 94.5, 189]; E8 [0.1605, 0.326, 0.4096, 0.5, 0.675], undefined 0; max offsets [0, 4, 4, 4, 4]. Occupancy lags 1–4, 5–8, 9–16, 17–32, 33–64: 2063/18432 (0.11192), 2153/18432 (0.11681), 3197/36864 (0.08672), 2916/73728 (0.03955), 2632/147456 (0.01785). C proportion exact interval: [0.0327, 0.1293].
- **K0_fi:** S2 [29, 59, 75, 93.25, 155]; E8 [0.1604, 0.3393, 0.4378, 0.5349, 0.7534], undefined 0; max offsets [1, 4, 4, 4, 4]. Occupancy lags 1–4, 5–8, 9–16, 17–32, 33–64: 2197/18432 (0.11919), 2112/18432 (0.11458), 3017/36864 (0.08184), 2661/73728 (0.03609), 2715/147456 (0.01841). C proportion exact interval: [0.0128, 0.0888].
- **QT_TC6_3_en:** S2 [21, 42.75, 58, 82, 125]; E8 [0.04286, 0.1527, 0.2064, 0.3209, 0.6486], undefined 0; max offsets [0, 4, 4, 4, 4]. Occupancy lags 1–4, 5–8, 9–16, 17–32, 33–64: 738/18432 (0.04004), 1144/18432 (0.06207), 3122/36864 (0.08469), 2980/73728 (0.04042), 2979/147456 (0.02020). C proportion exact interval: [0.0327, 0.1293].
- **QT_TC6_3_fi:** S2 [27, 49, 61, 76.25, 144]; E8 [0.03448, 0.1442, 0.2162, 0.2762, 0.6875], undefined 0; max offsets [0, 4, 4, 4, 4]. Occupancy lags 1–4, 5–8, 9–16, 17–32, 33–64: 705/18432 (0.03825), 1171/18432 (0.06353), 3387/36864 (0.09188), 2915/73728 (0.03954), 2987/147456 (0.02026). C proportion exact interval: [0.0223, 0.1094].

The exact group intervals are binomial intervals only under an iid, common-probability interpretation, which the fixed book quotas do not establish. The paired bootstrap resamples complete blocks within language/book; it is descriptive conditional uncertainty, not the primary test. The exact McNemar interpretation relies on paired exchangeability. Repeated source books and fixed quotas do not constitute independent sampled books.

## Paired discordance IDs

- C K0_only (13): 629100003, 629100011, 629100026, 629100051, 629100053, 629100065, 629100091, 629100167, 629100253, 629100261, 629100262, 629100369, 629100370
- C QT_only (15): 629100048, 629100063, 629100068, 629100105, 629100118, 629100135, 629100137, 629100141, 629100147, 629100161, 629100168, 629100207, 629100234, 629100236, 629100315
- J K0_only (77): 629100003, 629100006, 629100008, 629100011, 629100012, 629100013, 629100023, 629100024, 629100025, 629100026, 629100029, 629100032, 629100033, 629100037, 629100043, 629100049, 629100051, 629100053, 629100064, 629100065, 629100067, 629100075, 629100078, 629100079, 629100080, 629100089, 629100090, 629100091, 629100092, 629100095, 629100115, 629100116, 629100121, 629100122, 629100123, 629100125, 629100129, 629100136, 629100139, 629100148, 629100149, 629100151, 629100152, 629100153, 629100155, 629100156, 629100158, 629100164, 629100166, 629100167, 629100171, 629100172, 629100175, 629100179, 629100180, 629100184, 629100190, 629100191, 629100192, 629100198, 629100209, 629100235, 629100253, 629100261, 629100270, 629100271, 629100288, 629100307, 629100333, 629100335, 629100342, 629100351, 629100360, 629100361, 629100362, 629100369, 629100379
- J QT_only (16): 629100009, 629100015, 629100021, 629100059, 629100066, 629100085, 629100118, 629100124, 629100146, 629100147, 629100154, 629100168, 629100188, 629100207, 629100218, 629100227

## Controls and verification

The exact unconditional power for discordance probabilities (QT-only 5/64, K0-only 1/64) at n=256 is 0.951223. The real JSON/Markdown decision consumer returned success in 9533/10,000 serialized multinomial cohorts. At symmetric discordance 3/64 each, analytic size is 0.033506; simulation gave 334/10,000, exact 95% interval [0.02996, 0.03711]. All paired outcomes, no discordances, significant and unresolved cases, empty and missing inputs, and an injected FAILED_CONTROL reached the decision consumer.

The excluded pilot passed physical replay, 32 independent slow recounts and byte-identical rebuilding. The conservative pre-main forecast was 1955.5 seconds including a 1,200-second delivery reserve; pilot corner prevalence was not used in the gate. All 512 main packets (525,824 characters) were independently decoded and re-encrypted. Eight balanced blocks were regenerated in empty storage: all 16 canonical packets and rows matched and independent slow graph/lag recounts agreed. Full JSON, Markdown and primary decision rebuilt byte-for-byte from serialized raw rows.

Controls compare every tick in 6,132 N7–N9 words against archived fixtures and replay 32 archived full packets (32,864 characters), plus lag boundaries, censoring, recurrent versus first return, thresholds, UNKNOWN and conflict cases. An independently recounted nine-body, 1,027-character packet plant had early lag hits 8 versus 0, passed canonical discovery through the C predicate and writer, and had zero adjacent doubles; it was not required to satisfy J. Faulty persistent guard, first-return reducer and off-by-one lag reducer were detected.

**Control-order deviation:** after the main run, review found that the pre-pilot “queue not shifted” injection had instead shifted while inserting a wrong symbol. The corrected unshifted-queue encoder was subsequently detected in 5,940 small-machine cases and the full controls were rerun. The normal machine branch and data are unchanged, but this specific required fault was not actually tested before pilot, so the strict pre-pilot-control ordering was not fully met. The earlier control receipt is retained in generated storage. A separate book-stratification reporting bug was fixed once and both reports and validation rerun; the primary test never used the bootstrap. The first repetitive packet-control fixture was interrupted when graph enumeration became excessive, replaced once, and rerun before pilot.

## Scope and reproducibility

These source families, books and mechanics were exposed in historical work; this is a fresh draw conditional on those definitions, not independent discovery of a cipher. Canonical span discovery and source/key generation are shared dependencies; the physical machine, inverse-location replay and two counting implementations are separate. No Eye input was read or fitted; no readable Eye text appeared, no family weights or removed bits were assigned, and there is no unknown-key recovery or gate credit. Exact commands, code, compact receipts and size/SHA-256 manifest are under results/qt_corner_precision_forward_20261030/.
