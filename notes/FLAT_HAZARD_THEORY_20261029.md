# Flat return-rate theory — October 29, 2026

**A single fork can give a flat return rate, with or without two-class actions. Flatness does not force several later differing letters.** Support size, transposition count and edit positions alone do not determine that rate: the readers, letter distribution and action group are also needed. No readable Eye text appeared; no Eye arrays were read, hashed or fitted. This is synthetic Tier 1 theory and conditional comparison, not a cipher identification or recovery gate.

The exact conditional recursions pass finite physical checks, but **the requested universal Monte Carlo acceptance rule fails**: 133/157 cells pass every lag bin within two sample standard errors; 24 cells have 25 failed bins out of 785, maximum |z|=2.87426. Every affected application is labelled **WRONG_BY_REQUIRED_2SE_RULE** in [VALIDATION_REVIEW](../results/flat_hazard_theory_20261029/VALIDATION_REVIEW.json); none was rerun or given replacement seeds. Exact algebra and pathwise witnesses remain separate evidence, not a claim that the all-bin simulation gate passed.

Owner/orchestrator step122, lane1. Conservative UTC start **2026-10-29T14:00:22Z**, deadline **17:00:22Z**, with UTC elapsed charged as awake on the owner-described non-sleeping Mac. Stage checks/checkpoints are in [CLOCK](../results/flat_hazard_theory_20261029/CLOCK.jsonl). The initial ten handoffs and two arrivals were folded and separately committed before theory. Later arrivals were folded during closeout; the fold receipts identify every original handoff hash and row count. AGENTS.md is unchanged.

## What is actually being counted

A return here is equality at a particular aligned post-fork position, including positions after an earlier return. Its probability is an **occupancy rate**, not the survival-analysis hazard of the first return. The published counts are:

| Lag bin | Returns | Opportunities | Rate |
| --- | ---: | ---: | ---: |
| 1–4 | 4 | 144 | .027778 |
| 5–8 | 11 | 144 | .076389 |
| 9–16 | 17 | 288 | .059028 |
| 17–32 | 34 | 576 | .059028 |
| 33–64, supplemental | 17 | 1,152 | .014757 |

The window32 mean is **66/1,152=.05729167 per pair-position**, or **2.0625 returns per lag pooled over 36 pairs**, 4.75521 times 1/83. It is not two returns per individual pair-position. The later half drops towards chance; “flat” refers to window32, not all64 lags. An iid conditional four-bin shape calculation has exact multinomial tail **.38074670**, but independence is not justified for the real related pairs, so this is only an explanatory benchmark.

The published lengths and all36 prefixes give opportunities **576/1,152/2,304** at windows16/32/64, minimum available tail73 and **zero truncated pairs**. The synthetic joint experiment retains this full prefix matrix and the dependencies created by nine bodies and one key. No new Eye statistic was computed. See [ANALYTIC](../results/flat_hazard_theory_20261029/ANALYTIC.json).

## Exact fixed-key law: an 83-state first moment

Use function composition and the historical pull convention: a deck maps sites to labels, emits `D[r(a)]`, and updates `D_next=D∘U_a`, where `U_a=S∘T_a`. For two states define `Delta=D^-1∘D'`. Then

```
Delta_next = U_a^-1 Delta U_b
return     <=> Delta(r(b)) = r(a).
```

An initial shared prefix leaves Delta equal to identity. Immediately after its first differing letters a,b,

```
Delta_1 = T_a^-1 T_b.
```

Thereafter shared letter q conjugates Delta by U_q. Its cycle type and support cardinality k are unchanged. **Conjugation does not progressively destroy fixed points.** It moves their locations relative to the readers.

For a specified fixed key and future iid shared letters with probabilities pi_q, let `v_t(i)=Pr[Delta_t(i)=i]` and define

```
M[i,j] = sum_q pi_q 1{U_q(i)=j}
w[i]   = sum_q pi_q 1{r(q)=i}
v_next = M v
p_t    = w^T M^(t-1) v_1.
```

This is exact, not a mixing approximation. The support-set chain has transitions `K -> U_q^-1(K)`; its cardinality is constant. The count k or the fixed-point count alone is not a sufficient Markov state. An 83-state vector suffices for the expectation of the shared-reader reward, although the full subset chain is much larger. For a deterministic continuation the corresponding permutation matrices replace M; for a source with memory the source state must be included. Applying the iid formula to natural repeated text without that extension would be wrong.

M is doubly stochastic. On each irreducible site orbit C of the used actions, an initially uniform support orientation is stationary. After convergence, or for a Cesaro time average if periodic,

```
p_stationary = sum_C w(C) (1-k_C/|C|).
```

Consequently global mixing with independent iid letter choices gives **1-k/83**, independently of m. A closed TC F-region with41 sites, all readers in F and mixing within F gives **1-k_F/41**. Positive proposal leakage does not prove that an individual fixed key has only one orbit. Whole-action rejection and repeated use of the same keyed letters also matter. For the tested keys the exact M is used, not an assumed leakage rate.

An actual first-return hazard additionally conditions on every preceding non-return. Its unnormalised subset distribution must discard transitions whose current reader is fixed before conjugating. This killed subset chain is not the 83-state unconditional first moment. The constructed flat witnesses below have iid return bits, so their first-return hazards are flat as well.

## Further differing letters: an exact 6,889-entry recursion

Let `H_t(i,j)=Pr[Delta_t(j)=i]`. If the next letter-pair distribution P_t(a,b) is independent of the current random state,

```
p_t = sum_(a,b) P_t(a,b) H_t(r(a),r(b))
H_next(i,j) = sum_(a,b) P_t(a,b) H_t(U_a(i),U_b(j)).
```

This handles j further differences at any specified lags; use the appropriate shared or distinct-letter distribution at each lag. It also gives `E[k_t]=83-trace(H_t)`. It requires more than the trace: differing letters can increase or decrease support, and their identities and order matter.

For the synthetic uniform30-letter source, write G_equal for the mean of `H[U_q,U_q]`. With `M=(1/30)sum P_q`, the distinct-letter transition is exactly

```
G_different = (30 M H M^T - G_equal)/29.
```

The cross-reader reward uses all off-diagonal pairs of the30 readers. This is why substituting “different letters imply chance” is generally incorrect. Direct physical averaging over **870 distinct ordered letter pairs for each of eight keys** independently verifies both this update and its return reward. The shared support-vector recursion also matches H, and exhaustive two-letter paths match physical decks. [Finite audit](../results/flat_hazard_theory_20261029/INDEPENDENT_FINITE_AUDIT.json), [shared oracles](../results/flat_hazard_theory_20261029/EXACT_ORACLES.json).

With one fork, `length_transpositions(Delta) <= 2m`, Delta is even, and **k<=4m**. With J total differing positions the unconditional bound is `k<=min(83,4mJ)`. It is a support upper bound, not an inference from return counts. Exact parity/distance support counting was checked by all5,040 permutations of seven sites and all144 class-preserving permutations of a3/4 split.

## Fresh-action calculations: exact relaxations, not the fixed-key prior

For independent uniform random transpositions, applying one fresh transposition on either side gives

```
E[f_next | f] = 1+(f-1)lambda,  lambda=1-2/82=40/41.
```

A differing position contributes2m such transpositions; a shared action only conjugates. Thus after J total differences starting from identity,

```
E[f_J] = 1+82 lambda^(2mJ).
```

With a fresh independent uniform read site, a shared position returns with `E[f]/83`; a uniformly distinct pair of read sites returns with `(83-E[f])/(83*82)`. Insert these rewards before each update to obtain the entire curve for any declared edit schedule. A closed fresh TC version has `h=41`, `lambda_F=1-(41/83)(2/40)` and `E[f_F,J]=1+40 lambda_F^(2mJ)`. The fresh reader and fresh per-occurrence actions remove fixed-letter reuse and the universal no-double conditioning; these formulas are **not** predictions for the historical conditioned encoder.

The terminal-level-only window32 interval would suggest these J values:

| m | Fresh uniform total differences J | Fresh closed-TC J |
| --- | --- | --- |
| 8 | 7–8 | 8–9 |
| 12 | 5 | 5–6 |
| 16 | 4 | 4 |
| 20 | 3 | 3 |

These are not schedules that automatically match all four bins. Consecutive early differences can lower the level before a long flat shared continuation; spreading differences through the entire window is not required by the equations. Forty-eight declared early-block/spread cells have4,000 physical pairs each; seven applications fail the strict2SE rule and are not accepted as empirically validated. [Fresh-action receipts](../results/flat_hazard_theory_20261029/ANNEALED_VALIDATION.json).

### Exact TC support exchange with leakage

For fresh unconditioned TC actions at step109's L3 `c=.015673386`, support total k is constant during shared continuation. If k_F is its initial F part, define

```
rho_m = (1-(1+41/42)c) (1-(1/41+1/42)c)^m
E[k_F,t] = 41k/83 + (k_F-41k/83) rho_m^(t-1)
p_t = 1-E[k_F,t]/41.
```

Here rho is .96318543/.96027816/.95737966/.95448992 for m8/12/16/20. Flatness can result from balanced support `k_F≈41k/83`, weak exchange, or an already stationary distribution. For example `(k_F,k_N)=(39,39)` produces bin means about **.0494,.0511,.0530,.0557** at m12, close to the window32 level despite one conserved support set. Such k78 cannot originate from one m12 fork because4m=48; it can be a supplied state or follow several earlier differences.

A full exact Markov kernel on k_F is implemented, not only its mean. The common shuffle chooses `R~Binomial(41,c)` disjoint cross pairs; independently `A~Hypergeom(41,k_F,R)` and `B~Hypergeom(42,k_N,R)`, giving `k_F'=k_F-A+B`. One transposition then changes k_F by+1 with `c(41-k_F)k_N/(41*42)`, or-1 with `c k_F(42-k_N)/(41*42)`. Compose m such kernels. Its stationary distribution is `Hypergeom(83,k,41)`; the mean-recursion error is at most **5.69e-14**. Twenty-four physical cells at4,000 pairs each check six supplied support profiles and all four m values; seven cells fail the strict rule. [TC kernel receipts](../results/flat_hazard_theory_20261029/TC_SUPPORT_VALIDATION.json). This fresh-action chain is not substituted for the quenched, rejected fixed-letter TC law.

## Conditional constraint tables and their limits

There is **no source-independent 95% set of (k,m,schedule)** from these aggregate counts. The pair dependencies and unknown reader/source/action law prevent it. Two explicitly conditional tables are useful, provided their assumptions travel with the numbers.

First, under independent Bernoulli returns from a stationary uniform reader, the exact total95% interval is [.04458296,.07231556]. A joint procedure allocating .025 to an exact total interval and .025 to the conditional multinomial shape has at least95% coverage for this iid model. Its total interval is [.04296025,.07455499]; the observed shape passes. The following uses that **joint95% iid proxy**, one initial fork and no further differences:

| m | Global mixing: possible k | Closed TC: possible `(k_F,k_N)` | Support bits, global / closed TC |
| --- | --- | --- | --- |
| 8 | none | none | — / — |
| 12 | none | k_F38: k_N0 or2–10; k_F39: k_N0 or2–8 | — /44.334 |
| 16 | none | k_F38: k_N0 or2–26; k_F39: k_N0 or2–24 | — /55.411 |
| 20 | 77–79 | k_F38: k_N0 or2–42; k_F39: k_N0 or2–40 | 28.605 /55.487 |

The parity/transposition-distance condition is included. These are necessary support possibilities under a stationary-reader model, **not** draws from the original key prior, actual-Eye confidence bounds, or guarantees that every such key passes no-double rejection. With one globally mixing orbit, TC has the same k77–79 requirement; the closed-class column requires an actually closed region. The corresponding target point is k=78.24479 globally, or k_F=38.65104 in the closed class. Using “5x chance” exactly gives five global fixed points, k78.

Second, the actual fixed-action coupled experiment draws uniform30-token shared background and imposes the published prefix tree. At global split positions2,5,9,20,24, an event lasts L ticks. Distinct active prefix groups receive distinct uniform tokens at each event; otherwise every body receives the common token. Every first divergence and all36 complete windows are checked. Events later than a pair's first fork count as additional differing letters for that pair. Thus **L=1 is not a single-fork law for all36 pairs**.

Each cell uses one declared fixed key,4,000 independent nine-body packets,2,000 training and2,000 calibration. An inclusive split-conformal maximum absolute standardized four-bin score gives conditional95% prediction coverage under that exact key/source law, preserving all within-packet dependence. The independent rewrite uses declared fixed read banks and source laws, not byte-identical historical RNG/read priors or natural armA texts. [Full32-cell CSV](../results/flat_hazard_theory_20261029/CONSTRAINT_TABLE.csv), [complete receipts](../results/flat_hazard_theory_20261029/COUPLED_TABLE.json).

| Family / m | Compatible L at window32 | Initial fork k across all870 letter pairs | Conditional predictive p |
| --- | --- | --- | --- |
| Uniform8 | 3,4 | 18–31 | .8101,.1229 |
| Uniform12 | none | 28–44 | — |
| Uniform16 | none | 38–51 | — |
| Uniform20 | 1 | 43–59 | .0920 |
| TC8 L3 | 3,4 | 19–32 | .8026,.2864 |
| TC12 L3 | 3,4 | 30–43 | .2074,.0635 |
| TC16 L3 | none | 37–51 | — |
| TC20 L3 | 1 | 37–60 | .1014 |

All eight compatible cells also pass their all-bin2SE formula comparison. None is an unknown-key recovery or family-level discovery; the32 comparisons use already published targets and no multiplicity-corrected preference is claimed. Four other cells fail the strict formula rule. The supplemental64-bin comparison retains only Uniform8/L4, TC8/L4 and TC12/L3,L4 among these eight. Its change is consistent with the much lower published late-window rate.

## Single-fork verdict and solver bit bounds

Legal witnesses exist for **every m8/12/16/20 in both families**, with **k3 and zero later differences**, an83-cycle common S and independent read bank for uniform, and a class-preserving key for TC. Their two shared-source letter actions commute with Delta; one reader is moved and the other fixed. Giving the fixed-reader letter probability1/16 makes return bits iid Bernoulli(1/16), a flat5.1875-times-chance rate. Every action has exactly m transpositions, with cancelling pairs allowed by the model, and satisfies the universal no-double condition for all30 readers. The TC construction has no crossings; it lies in the ideal positive-c transcript support because zero crossings have positive probability. A separate uniform m20 witness has k78.

The physical equality equals the fixed-reader choice **pathwise at every position** on all36,000 witness pairs. Seven of nine cells also pass the strict mean2SE rule; the other two remain marked wrong under that rule. These are unusual keys and an artificial two-letter source, not natural text or a proposed full Eye encoder. They establish the logical possibility and show why flatness cannot give a universal lower bound on k.

For the differential solver, count **labelled physical support subsets**, not keys or plaintext bits:

| m | Unconditional nonidentity single-fork support bound | Upper bound on support bits |
| --- | --- | ---: |
| 8 | even permutation distance≤16; k≤32 | 77.605 |
| 12 | even distance≤24; k≤48 | 82.908 |
| 16 | even distance≤32; k≤64 | 83.000 to shown precision |
| 20 | even distance≤40; k≤80 | 83.000 to shown precision |

The count is `sum binom(83,k)` over k admitted by an even transposition distance≤2m; k1/2 cannot support a nonidentity even permutation. Under the **additional iid global-stationary inference only**, k77–79 leaves **sum binom(83,k)=28.605 bits** of support choices. If the uniform differential solver already fixes S to a canonical83-cycle and quotients its83 rotations, that becomes **22.230 bits**. Flatness alone does not authorize that reduction. The closed-TC conditional bounds above remain larger because the unobserved42-site region is weakly constrained. None of these counts is action-key entropy, and no actual differential solver domain was pruned.

## Validation, corrections and reproducibility

All157 cells use4,000 independent physical pairs or coupled packets each. Supplied stationary/support controls use a uniform k-cycle on each selected support; some such relative permutations are odd and are not legal one-fork plants. Their shared-return bits depend only on the support and are identical under an even completion on the same support (an odd k-cycle, or two even-length cycles when k is even). They therefore check the moment law without earning any planted-recovery or one-fork-prior credit. Together they cover **5,108,000 physical pair windows**. Sample standard errors use each whole pair, or each whole nine-body packet, as the independent unit, preserving lag and pair dependence. The table records all five predeclared lag bins, including33–64. The requested every-bin2SE rule has no simultaneous multiplicity allowance; its25 misses are disclosed without changing the rule, replacing seeds or claiming universal validation. Exact physical/permutation checks are independent of this empirical acceptance rule.

The first geometry attempt contained35 prefix entries and an incorrect handwritten grouping. Opportunity/prefix assertions stopped both tasks before any table score was released. The corrected implementation derives active classes directly from all36 published prefixes and asserts every first split before generation. Original design and stopped logs are preserved in the [corrected-design receipt](../results/flat_hazard_theory_20261029/DESIGN_CORRECTED.json) and [generated manifest](../results/flat_hazard_theory_20261029/GENERATED_MANIFEST.json). Pair-level earlier formulas did not use that geometry and were not regraded.

One worker, numerical pools1, no helper left running. `nice -n10` was rejected by the sandbox; the short computations still ran with one process and one numerical thread. No setting change, process audit or other-process action was attempted. No downloads, package installs, raw Eye access, private fixture, historical answer, game/saves, login, contact or external research post occurred. All task bulk/temp/cache stays repository-local. Historical sources/receipts and the owner's98% plus certified-equivalence recovery gate are unchanged; no recovery-gate credit, cipher SIGNAL or Tier2 promotion.

[Reproduce](../results/flat_hazard_theory_20261029/REPRODUCE.md), [input/code pins](../results/flat_hazard_theory_20261029/PROVENANCE.json), [complete validation review](../results/flat_hazard_theory_20261029/VALIDATION_REVIEW.json). Ledger handoffs are documentation only; their stops and qualified readings remain intact.

NEXT: Measure action-key identifiability with S and readers supplied on fresh TC+BE(3) differential-return plants against same-source wrong-key and lag-only controls. Requires new direction; not started here.
