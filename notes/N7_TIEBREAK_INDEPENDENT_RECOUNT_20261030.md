# Independent N7 tie-break recount — step 549

**All requested step 531 numbers MATCH.** No literal readable text appeared: the inputs are synthetic three-class sequences, and this task did not read, hash or fit the Eye inputs. Start 2026-10-30 06:58:41 UTC; cap 10,800 measured awake seconds. Checkpoints and monotonic timestamps are in the task receipts. One computational worker, one numerical-library thread. No change to the 98%-plus-proven-equivalence recovery gate or recovery-gate credit.

## Independent recount

The saved lane-2 step 531 catalogues, inputs, evaluator answers, and pinned B2 model were available; no generation was needed. Their catalogue and planted-source provenance remains shared with step 531, so this is an independent **analysis**, not an independent experiment or an independent catalogue enumeration. The new scorer enumerates source geometry and naming, performs its own rational A likelihood and Float64 B2 Markov forward sum, and does not import step 531 code. The independent classifier requires the planted class to be in the exact A maximum and a tied alternative to differ by more than 2% under every naming; width includes all maximum classes. B2 wins only when the global B2 class-MAP selection is truth. Margin is truth minus the strongest A-tied rival, even if B2 selects outside the tie. Numerical B2 comparisons allow 1e-9 bits; categorical comparisons are normalized through JSON. Individual records and comparison differences are in `RECORDS.json`; the difference list is empty.

| Step 531 result | Independent result | Status |
|---|---:|---|
| POS material ties / draws | 40/88; 48 untied; no other discard | MATCH |
| POS widths | 36 width 2, 4 width 3 | MATCH |
| POS B2 wins / ties | 26/40 | MATCH |
| POS chance expectation | 58/3 = 19.3333333 | MATCH |
| POS one-sided inclusive exact p | 210627799/8589934592 = 0.0245203030 | MATCH |
| POS strict p < .01 threshold | 28/40 | MATCH |
| POS plug-in alternative power at .65 | 31.4313740% | MATCH |
| POS margin median / mean | +0.730647967 / +0.645841173 bits | MATCH |
| Calibration ties / draws | 15/32 (15 saved tied catalogues regraded) | MATCH |
| Calibration B2 wins / ties | 8/15 | MATCH |
| Calibration chance expectation | 83/12 = 6.91666667 | MATCH |
| Calibration one-sided exact p | 581/1536 = 0.378255208 | MATCH |
| Calibration margin median / mean | +0.245665763 / +0.297362783 bits | MATCH |

The calibration's 32 generated count is imported from the step 531 receipt: only its 15 retained catalogues were copied there, so the other 17 candidates were not independently reclassified. The additional calibration-only strict .01 threshold is 12 wins, with 3.20858% plug-in binomial power at 8/15; these are descriptive, not step 531 gate claims. Full margin quartiles are in `TABLES.json`. POS classifications, widths, distances, retained wins and individual margins all matched the saved step 531 records. No mismatch or harness failure occurred.

## Controls and exact power curve

Expected outcomes were declared before execution. The hand-built material tie selected its known rival, the unique-best catalogue was not material, and exact binomial tails for (n,k) = (5,4), (15,8), (40,28) agreed with SciPy within 1e-14. All five controls **PASS**. The scorer's sums are exhaustive over the saved catalogue and source latent variables; B2 transcendental arithmetic is Float64, not exact real arithmetic.

For each n, the observed 40 POS widths are repeated **in their original order**. Integer Poisson-binomial coefficients and denominators give the exact inclusive null tail and the smallest critical count for strict p < .01; the independent common-probability alternative is binomial. Every n is searched sequentially, so n* is the first n achieving at least 80% power, not a guarantee that every larger n also achieves it. The all-width-2 column changes the null only; the same observed tie-rate conversion is used. The precise answers depend on this specified extrapolated width schedule and fixed true win probability.

| True win rate | n* observed widths | Critical wins | Expected draws | Draws from 95% tie-rate interval | Estimated hours | n* if all widths 2 |
|---:|---:|---:|---:|---:|---:|---:|
| .55 | 561 | 299 | 1,234.2 | 994.3–1,612.1 | 0.190 | 1,007 |
| .60 | 182 | 104 | 400.4 | 322.6–523.0 | 0.062 | 252 |
| .65 | 90 | 55 | 198.0 | 159.5–258.6 | 0.030 | 112 |
| .70 | 52 | 34 | 114.4 | 92.2–149.4 | 0.018 | 64 |
| .75 | 33 | 23 | 72.6 | 58.5–94.8 | 0.011 | 40 |

Conversions use 40/88 = .454545 tie rate, with exact two-sided 95% Clopper–Pearson interval [.347998, .564239]. Dividing n* by the interval endpoints gives the displayed conditional draw range, not a prediction interval for random future draw counts. Hours use 0.553763 awake seconds/draw, measured from step 531's first POS draw through its Stage 1 checkpoint, including collection, sealing, B2 rescoring and grading but excluding fixed startup and calibration. Multiplying the draw range by this rate yields, respectively, .153–.248, .050–.080, .025–.040, .014–.023 and .009–.015 hours. These are throughput extrapolations from one short Mac run, not guaranteed completion times. Width-two sensitivity details and exact critical-tail fractions are in `TABLES.json`.

## Rebuild and preservation

Every numerical table was independently rebuilt from the saved per-draw/per-tie records into a newly empty task-local generated directory; JSON round-trip normalized dumps matched (`REBUILD.json`: PASS). Input catalogues, evaluator answers and the B2 model were read only; no other clone was written. No private fixture, historical Eye answer, game, save, login, external post, installation, settings or other process was touched. No result establishes a cipher signal, promotes a model, or authorizes an Eye run.

NEXT: Test the sensitivity of this N7 power projection to independently generated tie-width schedules and uncertainty in the true B2 win rate, without Eye inputs.
