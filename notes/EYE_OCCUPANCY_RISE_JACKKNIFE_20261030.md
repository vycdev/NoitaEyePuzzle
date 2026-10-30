# Eye post-fork occupancy rise jackknife — step 556

**RISE_DIFFUSE for the unmasked set.** Neither any one of 36 pair deletions nor any one of nine body deletions removes the rise; at least five pairs or three bodies are needed. These are descriptions of an exposed dataset, not a cipher result. No readable text appeared or was sought.

Rebuilding from the authenticated 8,165-byte step 487 projection and separately from base-5 digit rows in `data/derived/trigrams.csv` produces identical bodies, divergences, events and 64-lag counts: **4/144, 11/144, 17/288, 34/576, 17/1,152**. Through 32, S2 is 66/1,152 and E8 is 15/66. E1/W1 contributes 18 through lag 32, and 19 through lag 64; its return lags are 4–7, 12–24, 30 and 61. First-event hazards are 4/140 and 5/124. The full occupancy difference is 7/144 = 0.04861, ratio 2.75. The requested two-sided exact conditional binomial split gives p=0.11847, conditional on the total 15 events and equal exposure rates. This is a descriptive reference calculation: repeated positions, shared bodies and data-dependent forks make independent Bernoulli events an unverified assumption; it is not a calibrated significance claim.

The biggest single-pair decreases are tied: remove E1/W1 or E4/E5 and the bins become 3/140 and 8/140, difference 5/140 = 0.03571. Remove W2 for the biggest single-body decrease: 4/112 and 7/112, difference 3/112 = 0.02679. All deletions retain positive differences. The complete per-pair and per-body deletion records include exact event/opportunity and first-event/risk counts, ratios, differences, and conditional split p-values in [COUNTS.json](../results/eye_occupancy_rise_jackknife_20261030/COUNTS.json).

There are ten minimum five-pair sets: every one contains E1/W1 and E4/E5 plus any three of E1/W2, W1/W2, E2/W2, W2/W3, E3/W3. There are eight minimum three-body sets: choose one of E1 or W1, plus W2, plus one of E3, W3, E4 or E5. All smaller subsets were enumerated, and every minimum set is recorded. This is a removal sensitivity, not a claim that the named pairs are independent causes.

Fixed opening masks (b) yield 4/30 → 8/36, and b plus frozen full-set repeat endpoints (bc) yield 3/28 → 5/28. In b, two pairs E1/W1 and E4/E5 suffice; two bodies also suffice. In bc, E4/E5 alone suffices. Masks are fixed on original coordinates; excluded ticks retain their original lag, and first-event risk concerns the first *observed* equality. Deletion does not recompute forks or endpoint masks. Thus the unmasked verdict should not be generalized to these masked variants.

The following table groups each pair by original shared-opening length and side type. Entries are recurrent event counts in bins 1–4 / 5–8 / 9–16 / 17–32 / 33–64; masked denominators vary and are in the receipt, together with all return lags and group totals.

| Opening | Type | Pair | Unmasked | b | bc |
|---:|---|---|---|---|---|
| 2 | E-E | E1-E3 | 0/0/0/0/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 2 | E-E | E1-E4 | 0/0/0/1/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 2 | E-E | E1-E5 | 0/0/0/0/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 2 | E-E | E2-E3 | 0/0/0/0/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 2 | E-E | E2-E4 | 0/0/0/1/1 | 0/0/0/0/1 | 0/0/0/0/0 |
| 2 | E-E | E2-E5 | 0/0/0/0/1 | 0/0/0/0/1 | 0/0/0/0/0 |
| 2 | E-W | E1-W2 | 0/1/0/0/1 | 0/0/0/0/1 | 0/0/0/0/0 |
| 2 | E-W | E1-W3 | 0/0/0/1/0 | 0/0/0/1/0 | 0/0/0/1/0 |
| 2 | E-W | E1-W4 | 0/0/0/2/0 | 0/0/0/1/0 | 0/0/0/1/0 |
| 2 | E-W | E2-W2 | 0/1/0/0/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 2 | E-W | E2-W3 | 0/0/0/0/1 | 0/0/0/0/1 | 0/0/0/0/0 |
| 2 | E-W | E2-W4 | 0/0/0/1/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 2 | E-W | W1-E3 | 0/0/0/0/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 2 | E-W | W1-E4 | 0/0/0/2/1 | 0/0/0/1/1 | 0/0/0/0/0 |
| 2 | E-W | W1-E5 | 0/0/0/1/0 | 0/0/0/1/0 | 0/0/0/0/0 |
| 2 | W-W | W1-W2 | 0/1/0/0/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 2 | W-W | W1-W3 | 0/0/0/1/0 | 0/0/0/1/0 | 0/0/0/0/0 |
| 2 | W-W | W1-W4 | 0/0/0/2/0 | 0/0/0/1/0 | 0/0/0/0/0 |
| 5 | E-W | E3-W3 | 0/1/0/0/1 | 0/1/0/0/1 | 0/1/0/0/0 |
| 5 | E-W | W2-E3 | 0/0/1/0/0 | 0/0/1/0/0 | 0/0/1/0/0 |
| 5 | E-W | W2-E4 | 0/0/1/0/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 5 | E-W | W2-E5 | 0/0/2/0/0 | 0/0/1/0/0 | 0/0/1/0/0 |
| 5 | E-W | W3-E4 | 0/0/0/1/0 | 0/0/0/1/0 | 0/0/0/1/0 |
| 5 | E-W | W3-E5 | 0/0/0/1/0 | 0/0/0/1/0 | 0/0/0/1/0 |
| 5 | W-W | W2-W3 | 0/1/0/1/1 | 0/1/0/1/1 | 0/1/0/1/1 |
| 5 | W-W | W2-W4 | 0/0/2/0/0 | 0/0/1/0/0 | 0/0/1/0/0 |
| 5 | W-W | W3-W4 | 0/0/0/0/0 | 0/0/0/0/0 | 0/0/0/0/0 |
| 9 | E-E | E3-E4 | 0/0/1/1/1 | 0/0/0/1/1 | 0/0/0/1/1 |
| 9 | E-E | E3-E5 | 0/0/1/1/0 | 0/0/0/1/0 | 0/0/0/0/0 |
| 9 | E-W | E3-W4 | 0/0/1/0/1 | 0/0/0/0/1 | 0/0/0/0/0 |
| 20 | E-E | E4-E5 | 1/3/3/4/0 | 1/3/3/4/0 | 1/3/2/0/0 |
| 20 | E-W | E4-W4 | 1/0/0/0/1 | 1/0/0/0/1 | 1/0/0/0/0 |
| 20 | E-W | W4-E5 | 1/0/0/0/4 | 1/0/0/0/4 | 1/0/0/0/0 |
| 24 | E-E | E1-E2 | 0/0/0/2/1 | 0/0/0/2/1 | 0/0/0/0/0 |
| 24 | E-W | E1-W1 | 1/3/5/9/1 | 1/3/5/9/1 | 0/0/0/0/0 |
| 24 | E-W | W1-E2 | 0/0/0/2/1 | 0/0/0/2/1 | 0/0/0/0/0 |

Controls were declared in the script: the hand-placed toy return lags are AB 1,3,5; AC 2,3,5; BC 3,4,5; the duplicated-body forced-fork control has returns at every opportunity; the all-distinct forced-fork control has zero; dropping E1/W1 gives 3/140, 8/140, 12/280, 25/560, 16/1,120. A wholly duplicated body has no natural fork and is ineligible under the target rule, so that control explicitly supplies a reference fork. All pass. The initial assertion incorrectly interpreted the requested E1/W1 18 as through 64; the bin census itself matched. It was corrected once to through 32, consistent with the published 66 versus 48, and rerun successfully. Before completion the exact search was interrupted twice to replace unnecessary statistical calculations inside enumeration with integer comparisons and then to restart the empty rebuild; these were efficiency/interruption changes, not failed controls or changes to the outcome. The only later source edit corrected an inaccurate toy comment to match the predeclared asserted toy lags.

The projection SHA-256 is `f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d`. Base-5 digits are converted independently from the CSV and checked against its value column; both sources derive from the same historical transcription, so their agreement is not independent game provenance. The b cuts are 24/24/24/5/9/5/20/20/20; bc uses the frozen full-set `original_endpoint_mask` from `results/eye_leave_one_message_out_20261029/MASKS.json`. All 36 pairs are eligible. Exact search compares pooled rational rates by integer cross-products. Empty-directory rerun reproduced all results by JSON round-trip and sorted canonical dumps ([rebuild](../results/eye_occupancy_rise_jackknife_20261030/REBUILD.json)); [script](../results/eye_occupancy_rise_jackknife_20261030/jackknife556.py), [clock](../results/eye_occupancy_rise_jackknife_20261030/CLOCK.jsonl), and full receipt provide reproducibility. Start 07:05:42 UTC, completed rebuild 07:08:14 UTC on 2026-10-30; one worker at a time. No key fit, plaintext search or recovery-gate credit.
