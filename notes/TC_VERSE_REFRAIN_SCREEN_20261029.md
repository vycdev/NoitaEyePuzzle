# Step 186: fixed verse/refrain on TC-m16-L3 + BE3

**Outcome: pilot TOO WEAK; main NOT_RUN.** In 32 balanced synthetic pairs, neither paired S2 nor E8 sign test met Holm's first .005 threshold, and all six structure counts fell below the required 4/32. The S2 interval did contain 66. No readable Eye text appeared: no Eye input, unknown-key fit, decoder, or recovery-gate run was attempted. This is a finite result for one artificial source schedule, not a source-family exclusion or natural-poetry claim.

## Recipe, preparation, and freeze

For each trial the original step121 TB3 adapter produces its accepted nine-body source plan and unchanged step109 TC-m16-L3 key (m=16, c=.015673386), with original 12% substitutions, motif events and BE3 transcript retained. Baseline and refrain share this exact packet/key. In the refrain arm only, the first 32 little-endian bits of SHA256 of compact JSON `[186000000,"refrain",trial]` seed the existing Mulberry32. One uniform contiguous eight-token fragment from that trial's normalized book is copied into each body at positions 32, 64 and 96 only when the entire block fits. Thus every opening is untouched. No rejection or tuning on scores occurs; alphabet, semantic space, read/update timing and deck are unchanged. All nine public books appear, with 16 English and 16 Finnish trials.

Before the pilot, 16 saved original TB3 packets were authenticated against step121's manifest and replayed exactly through its adapter, with saved score fields checked. A separate scatter decoder and scalar/return recount passed on all 16. A deterministic pair exercised insertion, removal, encoding, decoding and scoring; unchanged key, span contents, opening tree and no doubles were checked. All 57 inherited pins and 44 corresponding local files were verified, **after** the freeze. The fixed pilot and main IDs, source change, two sign tests and rule were sealed before pilot draws. The minimum possible two-sided sign p at n=32 is 4.6566e-10; under independent directional sign probability .9 and no ties, probability of reaching p<=.005 is 0.9883, a conservative capability bound for Holm2.

**Preparation limitation:** the requested complete end-to-end rehearsal of uncertainty, validation and delivery, and transitive pin verification, was not finished before the seal. The bootstrap design and seed were specified before draws but its implementation was written after seeing pilot output. Additionally, the pilot receipt initially failed to serialize a NumPy boolean; it was reconstructed from the already saved, unchanged packets and scores, and the serialization fix is recorded in the controller. Consequently the pilot is useful diagnostic evidence, but the full requested pre-draw preparation standard was not met; do not treat this run as a fully qualified promotion or gate experiment. The binding futility result independently rules out the main run under the stated rule.

## Pilot results

The sign tests use two-sided inclusive exact binomial tails, omit zero differences, and omit missing E8. S2: 17 positive, 9 negative, 6 ties, p=0.16864. E8: 10 positive, 17 negative, 5 ties, p=0.24779; none missing. Neither passes Holm2 at .01. Refrain structure hits in the card order passages, extras, max offsets, closures, noncommuting and triangle agreements were **1, 3, 1, 0, 1, 3** of 32. No guards or doubles occurred. Baseline/refrain corner counts were 21/22, triple 13/16 and onset corner 1/1; these are pilot counts, not a 128-pair candidate.

Inverse empirical central 95% intervals at n=32 use ranks 1 and 32:

| Measure | Baseline | Refrain |
|---|---:|---:|
| flatness | 102.915–706.625 | 101.137–679.147 |
| b | 66.562–508.091 | 74.142–494.637 |
| bc | 71.393–376.060 | 77.350–454.251 |
| T_b | 6551.304–8042.815 | 6645.505–7901.514 |
| T_bc | 6597.666–7659.000 | 6629.943–7885.988 |
| EW_b | -0.1321–0.6743 | -0.1593–0.7015 |
| S2 | 15–75 | 19–79 |
| C6 | -29.078–352.381 | -13.160–338.548 |
| E8 | 0.0769–0.7895 | 0.0952–0.7500 |
| P8 | 0.1053–0.8846 | 0.1250–0.8750 |

The diagnostic 9,999-resample paired bootstrap, stratified by language and implemented after the pilot, gives percentile 95% intervals for the mean refrain-minus-baseline difference of S2 [-0.0625, 2.53125] and E8 [-0.03360, 0.00106]. These intervals are exploratory, not a replacement for the frozen sign tests. The pilot's range and structure misses are futility decisions, not population exclusions. Full card fields and counts are in `PILOT.json`.

## Source and validation accounting

There were 768 complete spans, covering 6,144 body positions; 5,690 characters changed and 454 already equaled the drawn fragment. Across comparable aligned body-pair positions in the inserted blocks, agreement rose from 9,383/22,272 to 22,272/22,272. The audit checks every span and every outside position; 271 spans intersect at least one original motif event and none intersects a BE3 block. Event overlap is provenance, not a claim that every original event survived earlier BE3 edits. Exact openings, round trips, guards and doubles were asserted on all 64 packets by the producer; independent scatter/recount and openings were checked on the first eight pairs. The 57 inherited SHA256/size pins passed and the local corresponding 44 code/data pins matched. A measured seven-second 32-pair generation and roughly 15-second analysis suggest the full study would have fit the three-hour cap, but its frozen prerequisite failed.

Main 128-pair results, four marginal cohort containments, main bootstrap, eight main structure-preserving shuffle controls, four full main seed replays, and main onset sensitivity are **NOT_RUN**, not zero. Main source mass and longest return runs were not measured. Old target exposure and candidate selection limit interpretation. There is no SHAPE LEAD, confirmation, recovery-gate credit, Eye read, or general impossibility conclusion.

## Reproduction and clocks

Start 2026-10-29 16:16:57 UTC, elapsed UTC used as awake time under the owner's Mac premise; freeze 16:18:02 UTC, pilot generation complete 16:18:10, independent audit complete 16:18:47. Single worker/pool settings were requested; the short pin check was inadvertently launched while the pilot scorer was still running, briefly violating the one-process constraint. No other process was touched. Python 3.12.15, Node v24.21.0. Original packets are read-only from lane2; all output is local. The task-local controller and audit record commands and recipe; `GENERATED_MANIFEST.json` inventories ignored bulk. To regenerate the saved pilot packets without overwriting receipts, run `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle node --single-threaded --v8-pool-size=1 results/tc_verse_refrain_screen_20261029/worker.cjs pair results/tc_verse_refrain_screen_20261029/generated/pilot_jobs.json results/tc_verse_refrain_screen_20261029/generated/replay_pilot_new.jsonl` and compare its SHA256 to the manifest's pilot packet entry. Run `audit_pilot.py` using the venv Python for the saved-output audit. The controller is retained as executed with only the post-error serialization fix; it creates files exclusively and is not a safe in-place rerun over existing outputs.

## Continuation: saved-pilot completion

At the owner's direction, the remaining work that does not violate the frozen pilot gate was completed on the same saved outputs. All 64 pilot packets pass separate physical scatter decoding, scalar/return recounts, opening checks and no-double checks. The first eight pairs also pass a separate enumeration of all six structure fields and their hit decisions. Four complete pilot pairs replay exactly, including source, key, framing, edits, detector and scores; independent physical decode of both arms detects insertion and removal on each. These are post-draw checks, and do not make the incomplete pre-seal rehearsal retroactive.

The baseline versus refrain exact binomial 95% intervals for corner rates are 21/32 [0.4681, 0.8143] and 22/32 [0.4999, 0.8388]; for triple rates 13/32 [0.2370, 0.5936] and 16/32 [0.3189, 0.6811]; and for onset corners 1/32 [0.00079, 0.1622] in both arms. Using exact 15/66 instead of .227 also gives 1/32 in both. Five pooled lag rates, baseline versus refrain, are .06207/.06207, .04688/.04688, .03266/.03689, .01671/.01671 and .01313/.01484 for lags 1–4, 5–8, 9–16, 17–32 and 33–64. The longest post-divergence equal-return run in any pilot packet is four in both arms. These are descriptive pilot statistics; detailed rates, denominators, cluster-bootstrap intervals and book counts are in `CONTINUATION.json`. That bootstrap implementation was written after observing the pilot, so remains exploratory.

The overwritten blocks intersected 1,779 positions covered by original motif-event plans, of which 1,631 changed; no positions intersected BE3 transcript blocks. All counts concern the synthetic saved plans, not recovered Eye words. Continuation checkpoints run from 16:21:14 to 16:21:44 UTC, within the original awake cap. The full paired 128-trial study and its main-only controls remain **NOT_RUN** because the already frozen rule explicitly requires a significant pilot change and six structure floors, neither of which was achieved. Generating a replacement pilot or proceeding to the main would violate that same rule. No new cohort was drawn.
