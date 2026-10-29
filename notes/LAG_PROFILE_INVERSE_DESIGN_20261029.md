# Inverse design of the return-lag profile — October 29, 2026

**STOP: the frozen five-parameter moment family has no feasible grid region, and it also fails the mandatory TC+BE(3) control. The method is unreliable for selecting a deck mechanism.** This is not an impossibility result for TC, a cipher-family exclusion or a shape lead. No readable text appeared. The power pilot, 128-packet screen and confirmation were **NOT RUN**; zero fresh packets were generated.

Owner/orchestrator step158, lane1, synthetic Tier1. Start **2026-10-29T15:07:09Z**; hard cap12,600 awake seconds, conservatively charging UTC elapsed on the owner-described non-sleeping Mac. Checks before stages and checkpoints after them are in [CLOCK](../results/lag_profile_inverse_design_20261029/CLOCK.jsonl). One numerical worker/thread was used at a time; no subagents. The requested seed namespace158,000,000 was reserved but no RNG was used.

## Reproduction passed before parameterization

The original step122 `analytic.main()` was rerun unchanged with its output adapter redirected into memory. Its complete `ANALYTIC.json` object matches exactly, including floating-point predictions. That file contains geometry/stationary calculations rather than individual fixed-key cells, so the two requested fixed-key checks use the original `model.curve()` and the corresponding `FORMULA_VALIDATION.json` entries: **uniform-m16-shared and tc-m16-shared both match all five saved predictions exactly**. An independent83-state vector recursion agrees within1e-14. Saved key snapshots authenticate to their historical SHA-256 manifest. Historical outputs were not overwritten. [Receipt](../results/lag_profile_inverse_design_20261029/REPRODUCTION.json).

The first runner invocation stopped on a local adapter type error: an independent curve was a Python list rather than an array. Converting that local list corrected the adapter; no numerical mismatch, replacement key or changed seed occurred.

## Frozen region and five parameters

The [frozen JSON](../results/lag_profile_inverse_design_20261029/FROZEN.json) and its [hash](../results/lag_profile_inverse_design_20261029/FROZEN_PIN.json) were written at15:14:29UTC, before any model point was evaluated. Published counts are4/11/17/34/17 at opportunities144/144/288/576/1,152. All36 pairs have a complete64-lag window; the model uses36 opportunities at each lag. These are published scalars, not a new Eye-data calculation.

| Lag | Target rate | Frozen95% Poisson rate interval |
| --- | ---: | ---: |
| 1–4 | .02777778 | [.00756851,.07112214] |
| 5–8 | .07638889 | [.03813306,.13668082] |
| 9–16 | .05902778 | [.03438586,.09450919] |
| 17–32 | .05902778 | [.04087845,.08248540] |
| 33–64 | .01475694 | [.00859646,.02362730] |

Every bin must lie in its interval and expected **S2 must be in[50,84]**. Endpoints use central Garwood intervals, `chi2(.025,2c)/(2n)` and `chi2(.975,2c+2)/(2n)`. These are the requested geometric tolerances; dependence among real message pairs prevents interpreting their conjunction as a simultaneous95% Eye confidence set.

Let `B=diag(J41,J42)`, where each block averages its class, and let `J=J83` average all83 sites. The frozen first-moment family is

```
z = 1-epsilon
M = alpha I + (z-alpha) B + (1-z) J
f = 1-kF/41
g = 1-(kF+kN)/83
p(t) = g + (f-g) z^(t-1) + (1-r-f) alpha^(t-1).
```

The required parameters are moved support `kF` in F, initial reader-in-support probability `r`, and class-mixing rate `epsilon`. The two additional parameters are **kN**, which fixes the global late floor, and **alpha**, which sets the within-class relaxation time. Reader weights are supported in F; `r` is probability-weighted overlap, not necessarily the fraction of distinct reader addresses. A binary initial fixed-point vector and these weights give the formula exactly. High initial overlap can cause an early deficit while readers relax toward the class mean; this is exponential refractory relaxation, not a four-tick queue or an imposed dead interval.

For0≤alpha≤z≤1, the action is a mixture of identity, class-uniform permutations and globally uniform permutations. It is doubly stochastic and conserves total fixed-point mass. TC class isolation is the idealized z=1 boundary; uniform global mixing is alpha=z=0. Small negative alpha values are admitted only when every matrix entry remains nonnegative. This covers **annealed class/uniform first-moment laws**, not every keyed TC matrix. It does not establish a fixed30-letter action table, the universal no-double rule, passage structure, or a physical encoder under the historical rejected-key prior.

The closed formula follows from the three invariant subspaces: global constants have eigenvalue1, class imbalance has eigenvalue z, and residual within-class variation has eigenvalue alpha. Bin means average powers over each bin; `E[S2]=36 sum(t=1..32) p(t)`.

Grid: kF=0..41, kN=0..42; alpha=0..1 in.005 increments plus−1/40,−1/41,−1/82; z=0..1 in.005 increments plus1−.015673386. Nonnegative-matrix, alpha≤z and even-permutation support-possibility filters apply. **r remains continuous**, with every bin/S2 inequality solved as an affine bound; r=0 when kF=0 and r=1 when kF=41. Thus no r-grid resolution is hidden in the result. There is no claim about fractional ensemble-average supports or intervening alpha/z values.

## Analytic result and the binding trade

The no-draw search examines **37,282,501 support/spectral combinations**. Cumulative survivors after bins1–4,5–8,9–16,17–32,33–64 are **2,544,636;1,771,532;713,431;395,519;0**. The late bin binds before S2 is applied. No feasible r interval remains.

Two complementary diagnostics expose the trade:

- Among points satisfying the first four bins, the smallest possible late rate is **.02620699967**, above the allowed **.02362729758**. The excess is.00257970209, about10.9% of the upper bound.
- Imposing bins5–64 and S2 instead forces the early rate to at least **.08165814531**, above the allowed **.07112214358**. Reducing the late floor requires more initial damage; retaining enough earlier amplitude then requires too much initial reader agreement.

The nearest standardized least-squares diagnostic is kF40,kN42,alpha=z=.96,r=.9263536726. Its rates are **.070048/.061310/.050737/.036070/.021551**, with expected S2 **54.3041**. It fails17–32, whose lower bound is.04087845. It is a diagnostic, not an accepted point or a globally certified optimum over continuous spectral parameters. [Search receipt](../results/lag_profile_inverse_design_20261029/TARGET_SEARCH.json).

The finite-grid emptiness was separately checked with exact rational powers and outward interval arithmetic, retaining continuous r. The verifier checks **37,280,700 legally nonnegative points** and certifies a late lower bound **.0262069996701** after the first four bins. The search's extra1,801 points are one roundoff boundary: literal binary64 alpha=−1/40,z=1 has a tiny negative diagonal, admitted by the initial1e-15 filter and rejected by exact rational verification. Both the larger numerical search and the legal subset are empty; no invalid point supplies positive evidence. This is a certificate for the declared finite grid, not a continuum/family impossibility theorem. [Interval certificate](../results/lag_profile_inverse_design_20261029/INTERVAL_CERTIFICATE.json). Six deterministic83-site matrix cases independently reproduce the spectral formula;144 independent one-variable linear programs check boundary/near-target affine intersections. [Audit](../results/lag_profile_inverse_design_20261029/AUDIT.json).

The first search log retains a NumPy warning from evaluating an unused, masked diagnostic row; the selected trade extrema are finite. That calculation was subsequently restricted to its selected rows, without changing the model, grid or stored results. The interval verifier retains an overflow warning when a positive number is divided by a subnormal outward bound at an exact-zero basis coefficient; outward infinity/maximum-float bounds safely reject that r interval. Neither warning was hidden or repaired by changing a target or sampling again.

## Mandatory control fails; stop

The exact saved synthetic TB3 pooled confirmation counts from step121 are **2,773/1,755/2,620/2,820/4,319** at256 times the per-packet opportunities. Their rates are **.07522244/.04760742/.03553602/.01912435/.01464505**. The same grid/Poisson-envelope procedure, using those pooled counts and opportunities, has **zero feasible intervals**; cumulative survivors disappear at17–32. The replacement S2 band preserves the target's relative50/66..84/66 width around TB3's mean38.9375. This stringent pooled envelope is specified in the freeze, not chosen after failure. [Control receipt](../results/lag_profile_inverse_design_20261029/CONTROL_SEARCH.json).

An empty control region cannot contain121's parameters. More fundamentally, the historical m16,c=.015673386,BE(3) point has later differing letters and repeated use of keyed actions. Those features require the6889-entry H recursion and source-state augmentation derived in122; they cannot be replaced by one conserved support vector with a single fork. The inverse profile alone also cannot identify a unique M,w,v1. These are failures of this reduction and parameterization, not evidence that the actual TC+BE(3) encoder is impossible.

The requested stop is binding. **Power pilot: NOT RUN(0/32 best,0/32 control); screen: NOT RUN(0/128); confirmation: NOT RUN.** F_early/F_late/log-slope/D66/R_early/R_flat, cardv4 JOINT and structure results are unavailable, not zero hits or failed cards. No causal deck encoder was selected, no Q4 quarantine was touched and no step156 output was read. [Stage decision](../results/lag_profile_inverse_design_20261029/STAGE2.json).

## Ledger, scope and delivery

Lane1 initially folded six handoffs(150–155),13 research rows. The publication push was rejected because other lanes advanced main; the required pull/rebase brought five more eligible handoffs(157,159–162),six rows, which were also folded. **Total:11 handoffs,19 research rows**, bringing the step122/158 cumulative total to51 handoffs/130 imported rows. **Step156's newly arrived handoff remains untouched and unread**, because this task explicitly prohibits reading its outputs; this is the sole blocked fold, recorded without inspecting its content. The fold receipt lists each imported original content hash and research-row count. All imported nonheading content and stop conditions are preserved, with only relative links relocated to the ledger. New report links are added to the existing research-map catalogue; no Tier2 node or promotion is created. The README and five-sentence daily summary distinguish this failed control from the earlier conditional leads. [Fold receipt](../results/lag_profile_inverse_design_20261029/LEDGER_FOLD.json).

All writes, temporary storage, caches and bulk remain in this repository. No downloads, installs, Eye arrays/hash/fit, private fixture, historical Eye answer, game/save/login, contact, external research post, unrelated-process intervention, settings, power or event-log access occurred. The owner98%-plus-proven-equivalence recovery gate is unchanged and receives no credit. Compact code, provenance, environment, manifests and regeneration details accompany the results; AGENTS.md has no new section.

Closeout passes the research-map build, **11/11 map tests**, fold content/hash checks, frozen-input pins and the staged artifact-budget check. The initial scientific/checkpoint phase took1,109.2 charged awake seconds; publication and the additional fold remain within the same3.5-hour cap, with their checks recorded in CLOCK. [Checks](../results/lag_profile_inverse_design_20261029/CHECKS.json), [closeout](../results/lag_profile_inverse_design_20261029/CLOSEOUT.json), [reproduction instructions](../results/lag_profile_inverse_design_20261029/REPRODUCE.md).

NEXT: Derive a source-state-augmented first-moment model for the exact TC+BE(3) law and validate its pooled profile analytically before another inverse-design search.
