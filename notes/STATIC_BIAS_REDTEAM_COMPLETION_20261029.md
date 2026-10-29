# Static biased-deck fresh replication — October 29, 2026

**CORE REPLICATED. No readable text appeared.** The study used synthetic planted inputs only; no Eye data were read or fitted and it gives no recovery-gate credit or new Eye application. The fixed full-card criterion fails because every structure item fails.

Start 2026-10-29 13:58:39 UTC; frozen protocol 1c7e065b8201a1fc71f93453b3cc683987830003cd7b73f0df337a01ec22a404 at 14:03:38 UTC, before fresh plants. The user-authorized hard cap was 3 hours measured awake, with 20 minutes reserved for delivery and a 120-minute implementation/replay ceiling. The Mac is specified never to sleep; UTC elapsed time is used as a conservative awake bound. CLOCK.jsonl gives stage checkpoints. One worker, numerical/runtime pools set to one; no helpers retained.

## Replay, provenance and validation

The step110 allowlist authenticated 23/23 entries. The unchanged step105 source/key factory and RNG primitives, including the historical 105000000 transition hash domain, and the fixed detector/card scorer are shared components; SHARED_COMPONENTS.json lists 27 transitive code dependencies and all 27 matched historical pins. The original arm-A fork source, nine pinned public books, key actions, accepted transposition transcripts and keyed favourite sets were used; no historical transition or decoder was imported. Step119 independently extended step110’s causal physical transition and direct b/C6/S2 counts, and added a scatter-state decoder and separate fresh rescorer.

The regenerated source, book and complete legal key/transcript/favourites matched all 24 selected step110 packets. Their ciphertext and pull roundtrip matched 24/24; b and S2 were exact, maximum C6 error 3.411e-13; 24/24 mask/opportunity rows matched. The independently built scatter decoder recovered all 24 historical plaintexts. The unchanged detector reproduced 16/16 authenticated m8 hit lists and their published six structure scores. No scientific mismatch was observed. Local pre-freeze corrections added an import guard and fixed a syntax error; neither changed the model or decisions. Historical receipts remain untouched.

The 512 confirmation packets were hashed before comparisons. The first 32 by frozen trial and weight order passed scatter decode and independent rescoring 32/32; maximum absolute score difference 4.26e-14. Each fresh packet passed full roundtrip, all 36 opening relations and zero doubles. All 288 zero-strength packets reproduced the unwrapped original deck byte for byte, with no guard activations. Source and key draws were never replaced.

## Binding pilot

Thirty-two paired trials (16 English, 16 Finnish), 64 packets, completed in 75.17 seconds. The 9,999 fixed one-sided paired sign permutations with plus-one correction gave **p=0.0001 for b** (mean increase 36.6678) and **p=0.0001 for C6** (mean increase 32.2620), so the binding pilot passed. The frozen forecast based on 1.5 times the slowest pilot packet plus validation and delivery allowance was 4,210 seconds versus 10,409 seconds remaining, allowing confirmation.

## Confirmation

The disjoint 256 paired trials cover 128 English and 128 Finnish draws across all nine pinned books; 512 packets completed in 605.70 seconds. Corner is b≥110.904 and S2≤66; triple additionally requires C6≥32.5091324. Intervals for proportions are two-sided exact Clopper–Pearson 95%.

| Outcome | Fresh count | 95% interval | Step105 historical count |
| --- | ---: | ---: | ---: |
| Corner | 175/256 | 0.6228–0.7401 | 174/256 |
| Triple | 143/256 | 0.4954–0.6204 | 144/256 |

Both exceed the separately frozen ≥96 and ≥64 thresholds. S2 central 95% ranks 7/250 are [15, 72], containing 66; C6 ranks 7/250 are [2.3790, 73.4406]. The six fixed scalar intervals all contain their card values:

| Scalar | Rank 7 | Rank 250 | Reference |
| --- | ---: | ---: | ---: |
| flatness | 115.3612 | 227.6981 | 155.4469 |
| b | 82.2900 | 164.5320 | 110.9041 |
| bc | 82.2900 | 164.5320 | 92.2690 |
| T_b | 6661.2053 | 7179.3091 | 7116.5087 |
| T_bc | 6661.2053 | 7179.3091 | 6863.0931 |
| EW_b | -0.0565 | 0.4237 | 0.0878 |

Each of passages, extras, max offsets, closures, noncommuting and triangle agreements had **0/256** hits against the required ≥26/256; no closure uncertainty occurred. All six scalar containments and S2 containment are separate from the core reading and do not constitute a full-card fit. The biased packet guard fired at 13.04% of character emissions, and 78.10% of transposition partners changed from the legal base transcript. The biased update is a causal intervention, not an exact Gibbs sampler.

| Language | Corner | Triple | S2 interval |
| --- | ---: | ---: | ---: |
| EN | 97/128 | 79/128 | [15, 70] |
| FI | 78/128 | 64/128 | [15, 74] |

All six scalar intervals and S2 contain their fixed reference values in each language; all structure counts are zero in both. Descriptive leave-one-book-out corner rates range 66.4%–69.8% and triple rates 53.7%–57.9%; all six scalar intervals and S2 still contain their references in each omission, while all six structure items still fail. Full per-book and language receipts, count intervals and card items are in CONFIRM.json. These results are conditional on the pinned books and specified source/key prior; they do not show that this mechanism generated the Eye messages.

Receipts and reproduction commands: [results/static_bias_redteam_completion_20261029](../results/static_bias_redteam_completion_20261029/). Bulk outputs remain ignored and are recorded in GENERATED_MANIFEST.json. No new cipher SIGNAL or family exclusion is claimed.
