# Step 113: independent two-class fixed-action audit

**Numerical criteria met; procedural audit INCOMPLETE. No readable Eye plaintext appeared, and no Eye input was read or fitted.** Fresh TC-m16-L3 has 16 corners and 13 triples /256, versus step 109's 15 and 10; card v2 and S2 pass. The pre-pilot replay verified key and ciphertext identity, structure detections, independent b/C6, and mechanics, but the direct comparisons with the saved S2/E8 and structure-score receipts were inadvertently delayed until after confirmation was sealed and aggregated. They subsequently matched, but the requested full replay gate was not completed before fresh confirmation. Therefore the numerical compatibility and corner-lead criteria are met, but this run cannot claim an unqualified protocol-compliant replication. The published E8=.227 lies below the fresh central 95% interval; no full-fingerprint claim follows.

Owner/orchestrator step 113, lane 13, synthetic Tier 1. UTC start 2026-10-29 13:50:45, three-hour awake cap, with UTC elapsed charged conservatively because the owner states the Mac never sleeps. Protocol and code hashes were frozen before fresh draws: [PROTOCOL.json](../results/two_class_redteam_20261029/PROTOCOL.json), [PROTOCOL.sha256](../results/two_class_redteam_20261029/PROTOCOL.sha256). No missing input or pin mismatch. Stage timings and checkpoints: [CLOCK.jsonl](../results/two_class_redteam_20261029/CLOCK.jsonl). Public books and source/fork law were unchanged from step 109; pilot and confirmation trials use namespace 113000000, balanced English/Finnish and paired across TC/control. The exact allowlist and pins are in [ALLOWLIST.json](../results/two_class_redteam_20261029/ALLOWLIST.json).

## Rebuild and saved replay

The independent rewrite constructs the keyed 41/42 site and label partitions, common shuffle, whole-letter rejection and ordered transpositions, then encodes with fixed pull actions. The RNG/source, original reader factory and uniform control, detector and card definitions are shared; the separately written step 109 Python scatter decoder and scalar counters are also reused, not presented as newly independent code. In particular `U[p]=S[T[p]]`; the independently constructed inverse scatters labels to destinations. All readers are in the 41-site region, favourite labels occupy its initial deck, and every accepted action sends the emitted label outside every reader. A guard would raise an error; there is no state-dependent repair.

Sixteen first manifest-ordered saved m16-L3 confirmation packets and eight first saved m16 uniform pilot controls matched regenerated keys, key hashes, ciphertext, source, detector hits and transcript fields exactly. Every packet passed supplied-key decoding, all 36 opening relationships, zero doubles and zero guard firings. Pre-pilot independent b/C6 agreement had maximum error 7.96e-13. The later direct comparison with authenticated saved score receipts agrees on all six scalar scores, b/C6/S2/E8, and all structure scores and closure statuses, maximum error 9.10e-13; no differences. The timing caveat above matters even though this subsequent check found no discrepancy. See [REPLAY.json](../results/two_class_redteam_20261029/REPLAY.json) and [SAVED_SCORE_AUDIT.json](../results/two_class_redteam_20261029/SAVED_SCORE_AUDIT.json).

## Binding pilot

64 TC and 64 paired uniform controls: both one-sided paired sign-permutation tests, 9,999 fixed permutations, yielded **p=0.0001** for b and **p=0.0001** for C6. TC structure hits in passage, extras, offsets, closures, noncommuting, triangle order were **59, 62, 62, 58, 58, 36 /64**, all above 7. All 128 passed mechanical checks. Pilot runtime was 22.59 seconds. [PILOT.json](../results/two_class_redteam_20261029/PILOT.json).

## Fresh confirmation

256 TC and 256 paired controls, 128 TC per language across all nine pinned books. Packets and independently computed scores were hashed before aggregate outcomes were examined ([SEAL.json](../results/two_class_redteam_20261029/SEAL.json)). The actual step 109 frozen rounded thresholds are b≥110.904, S2≤66, with C6≥32.5091324 added for a triple. Corners **16/256** (exact binomial 95% interval 3.61–9.95%); triples **13/256** (2.73–8.53%). Both meet the frozen ≥13 and ≥5 count criteria. The exact published b=110.9041095890411 and C6=32.509132420091 sensitivity gives the same 16 and 13; this is separately labelled, not the primary cutoff.

All six card scalar values fall within the central 95% rank intervals, all six structure counts exceed 26, and S2=66 falls within [53,192]. On the numerical definitions alone, both **COMPATIBILITY REPLICATED** and **CORNER LEAD REPLICATED** criteria are met, subject to the replay-order limitation above.

| Scalar | Central 95% |
|---|---|
| flatness | [130.0701, 822.5180] |
| b | [86.6484, 632.9703] |
| bc | [81.4704, 466.6608] |
| T_b | [6724.0058, 8309.7174] |
| T_bc | [6694.5955, 7930.1867] |
| EW_b | [−0.09563, 0.76501] |

Structure hits are **236, 247, 250, 233, 244, 136 /256** in the same order; UNKNOWN closures remain UNKNOWN and do not count as successes. C6 central 95% is [−7.47489, 476.69178], median 80.6416. E8 median is 0.60599 and central 95% is [0.37234, 0.83529]; **1/256 ≤0.227**. The separate 15/66 sensitivity also has 1/256; it does not replace 0.227. This confirms the early-return limitation relative to the published statistic, not a full fingerprint.

English: 8 corners, 5 triples /128; Finnish: 8 corners, 8 triples /128. Both pass the descriptive card and S2 containment checks. Leave-one-book-out analyses all retain card and S2 containment; corners range 11–16 and triples 10–13. Full six-scalar, structure, S2/C6/E8, language and all nine leave-one-book-out results, including UNKNOWN handling, are in [CONFIRM.json](../results/two_class_redteam_20261029/CONFIRM.json). These strata are descriptive, not separately powered claims.

The key prior is mixed: **132/256** accepted keys have no common-shuffle crossing (95% binomial interval 45.26–57.83%). Accepted letter-transposition crossing fractions have median 0.01667 and central 95% [0.00625, 0.03009]; post-opening favourite-label output fractions have median 0.6142 and central 95% [0.4829, 0.8642]. These are realized, conditioned key/source distributions, not the proposal probability or a typical-key estimate. Broad compatibility intervals can combine materially different key regimes.

## Closeout

All 640 fresh packets passed supplied-key physical decode, 1,027-character framing, universal no-double conditions and 36 opening relations, with zero guard firings/doubles. Thirty-two confirmation TC packets received additional independent scalar rescoring and physical decoding, maximum scalar error 9.67e-13; eight confirmation keys/ciphertexts/sources replay exactly from seed. [VALIDATION.json](../results/two_class_redteam_20261029/VALIDATION.json). The confirmation receipt's first-key crossing-count denominator is 432 for English; Finnish has 480, so the fraction distribution in the supplemental receipt uses each key's own denominator.

One worker at a time; thread pools fixed at one. No Eye input, unknown-key fit, recovery gate, favourite-set estimator, return-window audit, external contact or settings change. Bulk packets and scores are ignored with hashes and sizes in [GENERATED_MANIFEST.json](../results/two_class_redteam_20261029/GENERATED_MANIFEST.json); instructions and code inventory: [REPRODUCE.md](../results/two_class_redteam_20261029/REPRODUCE.md).

NEXT: Repeat the same frozen one-cell audit on a new namespace after completing and recording every saved-score replay check before any fresh draw.

Supplemental S2/E8 counters agree on 32/32 confirmations; book allocation and the post-freeze local dependency hash audit are in [RETURN_VALIDATION.json](../results/two_class_redteam_20261029/RETURN_VALIDATION.json) and [DEPENDENCY_AUDIT.json](../results/two_class_redteam_20261029/DEPENDENCY_AUDIT.json). All 28 checked local dependencies match the step 109 pins.
