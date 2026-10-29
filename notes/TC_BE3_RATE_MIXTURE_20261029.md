# TC BE3 post-fork substitution-rate mixture — step 146

**PILOT STOP / TOO WEAK.** In the frozen 32-pair synthetic pilot, MIX minus BASE D66 averaged −6.5784, but the one-sided paired sign-permutation p was 0.0920 (9,999 fixed permutations plus the observed assignment), exceeding the binding p < .01 rule. All six MIX structure items passed their 4/32 floors. The main screen was not run, and its candidate, containment and validation outcomes are unavailable. No readable Eye plaintext appeared; no Eye input was read or fitted.

Start 2026-10-29 14:52:14 UTC; original runtime and protocol frozen 14:53:52 UTC. The 3-hour awake cap reserved the final 20 minutes for delivery. The Mac is specified as never sleeping; elapsed UTC is the awake-time basis. The pilot took about 10 seconds to generate and score 64 packets, so the proposed 256-packet main plus validation would have fit comfortably by simple extrapolation, but the binding stop takes precedence. Checkpoints and stage times are in `CLOCK.jsonl`.

## Frozen comparison and controls

BASE uses historical 12% `substitutionSource`, then inserts the exact events from unchanged `totalEye(trial,.6)`; .6 controls motif membership, not substitution. MIX draws one uniform rate from 0%, 3%, and 30% for the entire packet, using namespace 146000000, and inserts those same trial-specific motifs. Means are 11% and 12%, so this is **not** an isolated test of variance. Historical conditional RNG consumption is retained: changing the threshold changes whether a letter draw is consumed, and can shift later draws. Both arms then apply fixed fork+1, length-3 BE edits in increasing fork order, without motif reinsertion, with shared per-trial proposal stream and opening-tree rejection; proposal cap 100,000. TC m16 level 3, c=.015673386, historical key salt, framing and read law are unchanged. Keys and books are paired. A three-position edit does not establish equality elsewhere.

The original commitment pins the copied code, shape/onset/decoder and historical dependencies; two additional historical runtime reads were authenticated against step 121's observed-read provenance and separately committed before any fresh plants. The supplemental main/audit bytes were also committed before the pilot. Eight saved 121 TB3 packets reproduced completely, including edits, key, plaintext token arrays, ciphertext and recorded detector fields; their scalar/structure/onset fields and saved 140 D66 agreed within 1e-9, with independent scatter decoding and integer-lag recount. Sixteen fixed trials matched 12% background and full motif insertion; percentage threshold examples covered 0/3/12/30 and preserved the opening tree; fixed fork+1/length3 was checked for all saved edits. The unchanged 140 fixture and independent D66 formula agreed. PRECHECK_PASS 14:54:01 UTC; supplemental provenance authentication completed before fresh plants at 14:54:34 UTC. The baseline reconstruction was never modified after discrepancies or based on outcomes.

## Sealed pilot

Thirty-two paired trials, balanced 16 English / 16 Finnish and covering all nine books, were scored and sealed at 14:54:50 UTC before aggregation. There were no undefined E8 values, guards or adjacent doubles. The primary score has a 1,000,000 zero-return sentinel. Values are descriptive pilot results, not a fingerprint match or confirmation.

| Metric | BASE | MIX |
| --- | ---: | ---: |
| Median D66 | 40.5583 | 31.0500 |
| Median OLS slope, lag 5–32 | −0.0007830 | −0.0008856 |
| b/S2 corner | 24/32 | 19/32 |
| plus C6 | 21/32 | 16/32 |
| plus E8 ≤ .227 | 2/32 | 1/32 |
| onset plus D66 region | 0/32 | 0/32 |
| exact 15/66 onset sensitivity | 2/32 | 1/32 |
| structure hits: passages, extras, offsets, closures, noncommuting, triangles | 29, 31, 30, 28, 29, 17 | 31, 31, 30, 30, 31, 26 |
| five return-bin counts, lags 1–4/5–8/9–16/17–32/33–64 | 301, 159, 327, 324, 501 | 344, 233, 419, 490, 733 |

Opportunities per arm are 4,608 / 4,608 / 9,216 / 18,432 / 36,864. The slope is secondary, not another gate. The main's 4/125 central ranks, ≥13/128 structure rule, ≥3/128 onset-plus-shape rule, JOINT and E8 containment were never evaluated. No 256-case confirmation or SHAPE LEAD was authorized.

## Conditioning and audit

MIX rates were 0% in 15, 3% in 6, and 30% in 11 packets. Measured background differences from the corresponding 0%-rate source were respectively 0/13,005, 156/5,202 and 2,895/9,537 eligible positions; BASE was 3,310/27,744. These comparisons are not direct counts of accepted substitution events: conditional RNG consumption affects later choices. Motifs were inserted before editing, and in each arm 5 of 7,719 motif positions were touched by accepted BE blocks and 7,714 remained equal to their original motif tokens. Each arm had 64 proposals for 32 accepted plans. All 32 paired keys matched; accepted plans had the same child/fragment/timing/token fields in every pair. Four edit records differed in their source-dependent `changed` counters; counting those as different plans would be incorrect. The audit counts touched positions rather than assuming all overwritten positions necessarily change.

Sixteen fixed pilot packets (eight per arm) passed independent physical scatter decode, scalar, integer-lag, D66 and slope checks; eight complete packets replayed exactly from seeds. Rate and conditioning summaries are descriptive and not conditioned on S2, corner or other outcome. `VALIDATION.json` retains the per-packet audit. The prewritten, unexecuted main controller compares whole edit records when labeling changed plans, so that field would need correction before any independently authorized future reuse; it was not used to produce a main result here.

The stopped pilot is evidence only about this frozen synthetic source and encoder under these books and priors. It is not a family exclusion, cipher signal, weight update, recovery result, gate credit or license for an Eye run. No new external sources, installs, shared-ledger edits or other process interventions occurred. See `results/tc_be3_rate_mixture_20261029/` for the protocol, commitments, clocks, seals, reproducible scripts and bulk SHA-256 manifest.
