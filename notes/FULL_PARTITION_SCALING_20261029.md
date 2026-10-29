# Full-partition information and scaling — step 197

**Full partitions carry substantial information in the reduced source, but the N=11 98% recovery question remains unresolved.** At the original N=11 length 137, certified full-partition information is **46.465–125.693 bits**; the return-mask interval is **0.187–125.693 bits**. These intervals do not prove a positive full-minus-mask gap at that length. The exact short-prefix gap is measured separately below. No readable text appeared: all texts are anonymous synthetic symbols. No Eye ciphertext was read, hashed or fitted.

Owner/orchestrator Tier 1, lane 5, namespace 197000000. Conservative UTC start **2026-10-29T16:43:18Z**, hard cap 12600 monotonic awake seconds, 1200-second delivery reserve, one active worker/thread. Scientific closeout checkpoint **2026-10-29T18:40:03.413135+00:00**, **7005.388 seconds**; documentation/Git delivery remain charged to the same cap. The Mac is owner-described as non-sleeping; no power/event logs were inspected. [Clock](../results/full_partition_scaling_20261029/CLOCK.jsonl), [protocol](../results/full_partition_scaling_20261029/PROTOCOL.json), [initial seal](../results/full_partition_scaling_20261029/FREEZE.json).

## Model and observation contract

The source is the unchanged step 142 generator used by 157: a uniform anonymous base, distinct fork letters, independent 12% post-opening substitutions, four copies of a shared motif, five BE overwrites, and rejection to the specified nine-body opening tree. The **actual nonuniform TC sampler** supplies the key prior, including per-letter no-double rejection. This differs from 157's uniform-over-legal-factorized fitting prior. S/factorization/source multiplicities are summed; physical witnesses are never treated as equally weighted plaintext classes.

N=7,9,11 use `params(N)` unchanged. **Literal N=5 is undefined:** it requests A=3 readers in F of size 2. The frozen scaling extension uses `f=max(a,N//2)`, so N=5 has F size 3/G size 2. Every N=5 TC result is marked*. The historical 181 binary N=5 regression remains its original separate model. This distinction prevents an invented four-N comparison under a nonexistent generator.

At each N, multiply all nine base body lengths by 1,2,4, keeping alphabet, forks, motif lengths/offsets, block length and mechanics fixed. This preserves the complete opening tree; short-prefix pilots are projections of that source, not substitute full generators. All bodies reset to one common deck. Lift an independent uniform reset-label permutation before its coordinate absorption. The 181 sufficiency theorem then gives the same posterior from named ciphertext C and its global equality partition Q. The nonuniform mechanical/source prior does not invalidate that theorem's conditional-uniform-deck premise.

Q includes every within/cross-body and cross-clock equality and inequality in body-major order. M includes public opening metadata and every same-clock return strictly after first mismatch. Pair bits are not independent samples. P is the plaintext class under **one global anonymous letter permutation**. Observed-C equivalent but differently aligned texts remain different distance alternatives: quotienting the whole observed compatibility fiber would make the target observation-dependent and trivialize character recovery. Every candidate's legal key and exact re-encryption supply its observed-C equivalence certificate.

For total length L, the accuracy ball has radius floor(.02L) in globally aligned Hamming distance. We report both its Bayes success and whether its posterior mass can reach .98 for a particular observation. Neither equals the owner's fresh 3/4 recovery gate, which also needs nulls and the frozen actual-input model. This study supplies **no gate credit or actual-input authorization**.

## Regression and exact feasibility pilots

181's `make(5)` and `analyze` reproduce every integer plaintext posterior, observation statistic and information increment. The reproduced extra Q-over-M information is **1.171704409 bits for plaintext** and **0.417216294 bits for actions**. The cyclic coordinate gauge has exactly N! members per orbit; its N=5 aggregate matches all historical posterior numerators. [Regression](../results/full_partition_scaling_20261029/REGRESSION.json).

| N | Model | Characters | I(P;Q) bits | I(P;M) bits | Bayes class success Q | Largest Q posterior |
|---:|---|---:|---:|---:|---:|---:|
| 5 | 181 binary | 8 | 1.272685788 | 0.100981379 | 15.78% | 0.333333333 |
| 5* | TC prefix | 27 | 1.095124709 | 0.165999658 | 4.57% | 0.055319023 |
| 7 | 181 binary | 8 | 0.889378973 | 0.322381965 | 13.90% | 0.560000000 |
| 7 | TC prefix | 27 | 1.034194930 | 0.276120107 | 4.46% | 0.055303084 |

The actual TC N=7 prefix census accounts for **7,225,344 legal S/action tuples × 54 source classes =390,168,576 cases**. Action-word queries and independent explicit-deck updates produce byte-identical integer coefficient files. N=5* similarly checks 304,560 cases. Fraction aggregation retains the exact nonuniform TC S/action weights, with total probability exactly 1. All 60 N=7 full-prefix partitions support all 54 plaintext classes; Bayesian information arises from different weights even with no class eliminated. [N7 exact posterior tables/CI](../results/full_partition_scaling_20261029/TC_PREFIX_N7.json), [N5*](../results/full_partition_scaling_20261029/TC_PREFIX_N5.json).

The bound pilot uses finite-support empirical entropy intervals: entropy's downward bias is at most log2(1+(S−1)/m), and changing one draw changes empirical entropy by at most h2(1/m). McDiarmid supplies concentration. A 2^S union/Hoeffding bound controls joint-law total variation; Bayes decision value is 1-Lipschitz in that distance. The pilots represent 2^28 iid draws by multinomial counts from their exact laws; exact float-probability TV rounding is charged to failure probability. **All eight Q/M pilots pass** endpoint tolerances .05 bit for MI and .005 for Bayes success, including the actual TC N=7 prefix. These are validation draws, not 268 million newly encrypted packets. Exact arithmetic refers to the declared mathematical probabilities C=.015673386 and epsilon=.12; Monte Carlo coverage uses the usual ideal-iid interpretation of seeded draws. No rejection cap was hit. [Method](../results/full_partition_scaling_20261029/confidence.py), [binding decision](../results/full_partition_scaling_20261029/PILOT_DECISION.json).

At the measured N=7 primary rate, even prefix 3 N=9 needs **897,112,538,691,840 cases**, forecasting 23,649 hours. N=11 needs 3,300,511,542,321,892,147,200 cases, forecasting 8.70×10^10 hours. These are forecasts for this exact pipeline, not universal complexity lower bounds. Full-source positive plaintext-class support already exceeds 2^90.93/2^84.59/2^87.76/2^137.42 at N=5*/7/9/11 for one fixed key. Support is not substituted for Shannon entropy. [Forecast](../results/full_partition_scaling_20261029/ENUMERATION_FORECAST.json).

## An exact scalable return-mask marginal

The first return cancels both the common prefix action and common shuffle:

`U_a0(U_b(r_d))=U_a0(U_c(r_e)) iff T_b(r_d)=T_c(r_e)`.

Given q_b=S⁻¹(r_b), q_c=S⁻¹(r_c), the two T actions are independent draws conditioned on q not belonging to T(R). Their one-point marginals suffice. The exact preimage-pair law is determined by K~Binomial(min(f,g),C), the number of S crossing pairs. Reader exchangeability leaves only G_same and G_different, the overlaps for equal/different next source tokens. At prefix 3 the return category identifies which of three distinct right tokens matches the left token, or none. Its likelihood depends only on that source match category.

| N | G_same | G_different | Exact I(P_prefix;M_prefix), bits | Information in one return bit, bits |
|---:|---:|---:|---:|---:|
| 5* | 0.334740665 | 0.084373214 | 0.165999658 | 0.067879381 |
| 7 | 0.337792856 | 0.043339237 | 0.276120107 | 0.108966320 |
| 9 | 0.327007022 | 0.158489400 | 0.059841408 | 0.025897851 |
| 11 | 0.402076683 | 0.107770083 | 0.187897366 | 0.070111495 |

This independently reproduces **all 216 rational joint cells at N=5*/N=7**, rather than only an MI tolerance, then computes N=9/N=11 exactly without a full-key census. These are valid lower bounds for the full-length M information at every scale. [Exact marginal](../results/full_partition_scaling_20261029/MASK_PREFIX_EXACT.json), [code/proof](../results/full_partition_scaling_20261029/mask_exact.py).

A second exact implementation tracks one and two marked reader images under the weighted transposition walk. The identity `P(Td=v,q notin T(R))=P(Td=v)−sum_(e in R) P(Td=v,Te=q)` supplies the conditioned marginals. Class-summed transitions need O(mN²) integer operations; all one-/two-particle masses and marginals normalize exactly. At every small N its whole kernel matches direct factor-word enumeration, and both G values match the first implementation exactly. This is an analytic finite-state calculation, not importance sampling or a fitted key. [Marked-reader method](../results/full_partition_scaling_20261029/walk_marginals.py), [checks](../results/full_partition_scaling_20261029/WALK_MARGINALS.json).

## Certified full-length information bounds

Let T be motif length/placements and the BE child choices surviving tree rejection. For these small-N parameters, the tree is accepted exactly when the first BE selects the left triple, the second either singleton, and the third its singleton; probability 1/6. The other two child choices stay uniform3-way. Motifs start after opening clock 5 and cannot repair a destroyed fork.

Given T, every motif token remains visible in at least three copies and all five BE tokens are visible. Untouched background columns are independent. Therefore H(text|T) is the sum of their exact column entropies plus(E[M]+5)log2(A). Global letter orbits are free (every text uses at least A−1 letters), so subtract log2(A!). This gives **H(P|T) ≤ H(P) ≤ H(P|T)+H(T)**. Composition counts use exact rational masses. Independent enumeration of all column vectors with 80-digit logs matches 20 column cells to **1.42e-14 bits**; all 12 independent explicit motif-geometry averages agree within 1e-8. [Source proof/code](../results/full_partition_scaling_20261029/source_bounds.py), [independent check](../results/full_partition_scaling_20261029/SOURCE_ENTROPY_VALIDATION.json).

For fixed canonical named q, every legal key decodes at most one plaintext class. After sorting readers by a global letter rename, count all legal `(S,U_0,…,U_(A−1))` descriptions. This overcounts physical encoders when S/factors collide, hence remains an upper bound K_N on the plaintext fiber. Thus H(P|Q)≤log2(K_N), I(P;Q)≥H(P)−log2(K_N), and class/accuracy-ball Bayes success is at least1/K_N. The post-pilot no-double support tightening is algebraic; it changes no model, samples or primary receipts.

| N | K_N upper support | log2 K_N | Full-Q Bayes class/ball bound, all three lengths |
|---:|---:|---:|---|
| 5* | 56,400 | 15.783408 | 1/56400 to 1 |
| 7 | 252,887,040 | 27.913918 | 1/252887040 to 1 |
| 9 | 1,395,508,393,520,640 | 50.309712 | 1/1395508393520640 to 1 |
| 11 | 5,672,754,213,365,752,128,000 | 72.264539 | 1/5672754213365752128000 to 1 |

Here the exact no-double tuple count uses D_in and D_out, the numbers of exact-m transposition products moving a read-bank member out or keeping an outside member out. It sums A!(N−A)! binom(A,k)binom(N−A,k)D_in^(A−k)D_out^k overk, then multiplies by binom(N,A). Factorization duplicates are overcounted only for the support bound; posterior masses below sum them exactly.

The deterministic intervals below are outward-rounded. Mask lower bounds use the exact TC prefix MI by data processing at all four N values. These intervals do **not** establish a strict full-minus-mask information gap for the full-length source.

| N | Length scale | Total characters | I(P;Q), bits | I(P;M), bits |
|---:|---:|---:|---:|---:|
| 5* | 1 | 117 | 63.376–87.330 | 0.165–87.330 |
| 5* | 2 | 234 | 159.848–187.977 | 0.165–187.977 |
| 5* | 4 | 468 | 352.936–383.743 | 0.165–383.743 |
| 7 | 1 | 117 | 50.804–86.473 | 0.276–86.473 |
| 7 | 2 | 234 | 147.208–188.200 | 0.276–188.200 |
| 7 | 4 | 468 | 340.294–384.129 | 0.276–384.129 |
| 9 | 1 | 119 | 31.209–86.689 | 0.059–86.689 |
| 9 | 2 | 238 | 130.642–192.837 | 0.059–192.837 |
| 9 | 4 | 476 | 330.067–395.227 | 0.059–395.227 |
| 11 | 1 | 137 | 46.465–125.693 | 0.187–125.693 |
| 11 | 2 | 274 | 179.330–264.928 | 0.187–264.928 |
| 11 | 4 | 548 | 445.486–534.023 | 0.187–534.023 |

The 2048 independent draws per cell re-encrypt **7,024,640 characters** in 24,576 packets; independent backward replay checks 27,440 positions. Every sampled P and Q is unique in every cell. Consequently naive empirical MI is exactly 11 bits and empirical class success1: a sparse-catalogue artifact. The finite-alphabet confidence intervals correctly become uninformative. The displayed deterministic bounds rely on the source/key proof, not that empirical point estimate. [Frozen main](../results/full_partition_scaling_20261029/MAIN.json), [tightened intervals](../results/full_partition_scaling_20261029/SCALING.json).

## Complete full-source N=5*/N=7 posteriors

The remaining-budget extension enumerates every sorted reader set containing first named output0, every S and every legal one-transposition action. The opening filter only discards necessarily zero-likelihood keys. All full physical decodes are grouped by plaintext class and exact TC weight type; a new rational source calculation sums every motif placement and allowed BE choice. Every positive likelihood matches 157's independent vector scorer after its omitted normalizer6; maximum log discrepancy **2.27e-13**. Every coefficient witness re-encrypts, and selected outputs also re-encrypt the original planted named ciphertext after completing its label bijection. This supplies legal residual-equivalence certificates.

The excluded performance pilots froze128 packets per N=5* cell and64 per N=7 cell before fresh generation: **576 complete fresh posteriors**, four pilots excluded. The source-factor signature memoization was added only for performance: column partitions preserve every background/BE marginal; the equality pattern of bodies1/2 tails preserves all motif constraints. Exact Fraction replay over 293 classes in four preserved cases produces identical posteriors. The original source, amendment and seals are preserved; sample counts, tags, selected outputs, prior, scoring and original4800-second extra deadline stay fixed. The extension finishes in **4359.050 charged seconds**, including pause/replay. The global clock is authoritative; a reused case's timing field can describe reload work when its original per-case timing had not reached a checkpoint. Zero-source classes have exhaustive latent-geometry certificates; every positive signature still receives independent vector replay. [Extension protocol](../results/full_partition_scaling_20261029/POSTERIOR_PROTOCOL.json), [memo proof/replay](../results/full_partition_scaling_20261029/MEMO_EQUIVALENCE.json), [amendment](../results/full_partition_scaling_20261029/POSTERIOR_MEMO_AMENDMENT.json).

For each q, maximize posterior mass over legal positive-source centers at radiusr for a lower bound on the optimal98%-accuracy ball. Any radiusr ball containing a supported point lies inside that point's 2r ball, giving an upper bound that also permits zero-prior centers. Every per-q bound is exact rational arithmetic. Frozen Hoeffding/extrema intervals are preserved; an additional, explicitly charged Chernoff tightening uses `P(meanX>=x)<=exp(-m D_Ber(x||mu))` for bounded X, which follows by convex domination of its moment-generating function by a Bernoulli variable. Both methods' tail budgets are charged before taking intersections. The displayed six-cell MI/class/ball intervals have **99.232% simultaneous coverage** under the iid synthetic law. This is a mathematical confidence refinement with no new cases, model, score, output or budget change. Packet-level attainment/nonattainment counts are exact descriptive certificates, not confidence intervals on their population rates. Original outputs are sealed before per-case planted grading, with process/dataflow withholding rather than permission-isolated blindness. [Chernoff proof/code](../results/full_partition_scaling_20261029/chernoff_bounds.py), [intervals and complete error allocation](../results/full_partition_scaling_20261029/POSTERIOR_KL_BOUNDS.json).

| N | Characters | Packets | Mean H(P given Q), bits | I(P;Q) confidence interval | Mean Bayes class [CI] | Bayes 98%-ball interval | q with ball mass≥.98 | q with every ball mass<.98 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5* | 117 | 128 | 1.264409 | 75.331–87.150 | 0.4981 [0.301–0.695] | 0.301–0.695 | 17/128 | 111/128 |
| 5* | 234 | 128 | 1.205973 | 171.890–187.816 | 0.5236 [0.326–0.721] | 0.326–0.721 | 26/128 | 102/128 |
| 5* | 468 | 128 | 1.278004 | 364.872–383.558 | 0.5069 [0.310–0.704] | 0.670–0.963 | 89/128 | 38/128 |
| 7 | 117 | 64 | 0.737169 | 72.089–86.473 | 0.6898 [0.411–0.906] | 0.411–0.906 | 29/64 | 35/64 |
| 7 | 234 | 64 | 0.588547 | 168.814–188.200 | 0.7279 [0.449–0.927] | 0.449–0.927 | 31/64 | 33/64 |
| 7 | 468 | 64 | 0.490510 | 362.735–384.129 | 0.7678 [0.489–0.947] | 0.785–1.000 | 62/64 | 2/64 |

N=9/11 retain the support-only Bayes bounds above; their complete posterior enumeration is beyond the measured hard-cap forecast. For N=5*/N=7, data processing also gives `I(P;M) <= I(P;Q)` and Bayes class success from M at most Bayes class success from Q. Thus M's information upper endpoint can use the displayed Q confidence upper endpoint, and its class-success interval is from 2^−(Llog2(A)−log2(A!)) to the displayed Q class-success upper endpoint. N=9/11's M class-success upper endpoint remains1. The smallest numeric lower endpoint can underflow in JSON, so SCALING also records its log2 value. No full-mask posterior success point estimate is claimed.

The compact concentration witness is tag**197400000**, N=5*, length 117, with one supported class. The compact long ambiguity witness is tag**197420003**, N=5*, length 468: its displayed legal texts differ at **140 positions** after optimal global alignment, yet encrypt to the identical named q. The full posterior, rather than only the pair, certifies its ball upper bound. [Witnesses](../results/full_partition_scaling_20261029/POSTERIOR_WITNESSES.json).

## 98% attainability and length threshold

At prefix length 2 (18 characters), Q and M are constant under universal no-double. The three source classes have masses1/A, 1/A,(A−2)/A, so maximum posterior is 1/3 at N=5*/7/9 and1/2 at N=11. At prefix 3 (27 characters), radius is stillzero: exact N=5*/N=7 maximum posteriors are .055319024/.055303085. **No 98%-mass accuracy ball is attainable in those exact short pilots.** At N=11 prefix 3, uniform192 source classes versus at most60 Q partitions also gives Bayes class success≤60/192=.3125; this prior-average bound alone does not exclude a rare concentrated q.

The smallest tested full lengths with a concentration witness are **N=5*: 117 characters (17/128 concentrated packets); N=7: 117 characters (29/64 concentrated packets)**. The tables also show exact nonconcentration counts at every tested scale. **Length alone does not guarantee concentration.** The global minimum between short projections and full generators has not been located; projecting a longer-source prior is not the same as shortening motif geometry. N=9/11's 98% posterior-ball attainability is **UNKNOWN at all three full lengths**, because certified bounds include both outcomes. Exact minimal-length/global N=11 Bayes results are the unresolved part of the task, limited by the forecast enumerative cost under this run's hard cap, not a claimed information-theoretic impossibility.

## Scaling law and the 1027-character extrapolation

For fixed N and proportional body-length growth, only finitely many motif/BE cells are overwritten; geometry entropy grows O(logL). The independent background column calculation gives

`H(P)=h_N L+O(logL)`, `0≤H(P|Q)≤B_N=log2 K_N`, hence `I(P;Q)/L→h_N`.

The exact fixed-N rates in bits per character are **N=5: 0.825221; N=7: 0.825221; N=9: 0.837990; N=11: 0.971438**. This is a fixed-alphabet/source-prior statement. It does not imply posterior concentration: a constant number of residual bits can select far-apart plaintexts even while the retained information fraction tends to 1.

The clearly heuristic budget model is `I_full≈max(0,H_source(N,L)−κ_N)`, with 0≤κ_N≤B_N and potentially persistentκ_N. Fitting the four support penalties gives **B_N≈2.181326 Nlog2(N)−11.789629**, R²=.99135. This is a fit to support ceilings, not observed MI. A three-length exploratory `H(P|Q)≈c_N+d_N/L` fit to the fresh exact-posterior conditional means gives **N=5: c=1.248786, d=0.135575, R²=0.0001; N=7: c=0.416199, d=37.949950, R²=0.9948**. These three-point residual fits are not identified asymptotes. N=9/11 residual entropies are not estimated, and A/m jump between these N values; neither fit supports an N=83 prediction. [All fit coefficients and residuals](../results/full_partition_scaling_20261029/SCALING.json), [posterior fits](../results/full_partition_scaling_20261029/SUMMARY.json).

The recipe ceiling also gives `B_N <= log2(N!)+log2 binom(N,A)+A*m*log2 binom(N,2)`, so its permitted growth is O(NlogN+AmlogN), up to O(N²logN) when A and m grow proportionally to N. Combined with the fixed-N source-rate law, this supplies a conservative N-and-length information budget, not a necessary recovery-length threshold. Actual conditional entropy can be far below the support ceiling, as the N=5*/N=7 posteriors demonstrate.

Extending the frozen **N=11** anonymous prior to 1027 total characters in proportional reduced-body lengths gives full-partition information **910.929–1001.630 bits**. This is a calculation for a hypothetical extended N=11 source, not the 83-site Eye corpus. N=83 changes alphabet, swap count, block length and fork geometry. The calculation neither measures Eye information nor establishes98% recovery, readability, null cleanliness or a passing owner gate.

An exact support formula independently extends the key ceiling itself: if D_N is the exact-m transposition-product support and D_fixed=D_(N−1), then D_off=(D_N−D_fixed)/(N−1), D_in=(N−A)D_off and D_out=D_N−A D_off. It matches all four explicit small-N counts. At the **synthetic N=83** parameters, the key support ceiling is **4262.001 bits**, while the conditional generator-latent entropy gives source entropy at most **1873.467 bits**. The inherited1027-length synthetic model therefore has only the full-Q interval **0–1873.467 bits** from this argument. The small-N support-penalty fit would predict1142.412 bits, underestimating that ceiling by a factor 3.731. This does not prove a large actual conditional entropy or recovery impossibility; it shows why the tiny-N fit cannot justify an 83-site recovery claim. The latent bound does not subtract27!, since not every supported full text uses all 27 symbols. [Synthetic large-N bounds](../results/full_partition_scaling_20261029/SYNTHETIC_N83_BOUNDS.json), [counting proof](../results/full_partition_scaling_20261029/large_N_bounds.py).

The marked-reader calculation also permits a theoretical **synthetic N=83** local check, without any ciphertext: A=27/F=41/m=16. Its one root-return bit contains **0.058341737 bits** about equality of two independent uniform next tokens. At that size the first three-symbol BE must choose the left root child, because choosing the right would erase the next fork; conditioning leaves these tokens uniform. This is a lower bound for that synthetic source's M information, not full-partition information or an Eye result. A prewritten local heuristic `I_bit≈beta*(G_same−G_different)*log2(A)/A`, fitted only to N=5*/7/9/11, has beta=0.540883, predicts0.042150464 at 83 and errs by-27.75%. It illustrates why a local return-bit scaling law cannot be substituted for the full plaintext information/recovery law. Local-bit information is never multiplied by the number of dependent returns.

## Preservation and delivery

No Eye ciphertext/content, private fixture, historical Eye answer, scratch/raw/truth file, game/save/login, external research source/post/contact, install, other clone, persistent setting, power or event log was accessed. Allowed generator framing constants and the user-provided1027 total are inherited model metadata. No shared README/IDEAS/AGENTS/map or other pending file is edited. Only the own posterior worker was interrupted and resumed; all helpers finish. An attempted own-worker process lookup returned no process list; interruption used its known exec session. Early default Python bytecode paths are disclosed and relocated into ignored task-generated storage; subsequent commands disable bytecode. Original native builds inherited the shell's temporary-directory setting, so transient compiler-intermediate placement was not audited; reproduction now pins TMPDIR under generated. All retained task data and executables are repository-local. [Preservation](../results/full_partition_scaling_20261029/PRESERVATION.json), [cache receipts](../results/full_partition_scaling_20261029/CACHE_HOUSEKEEPING.json), [reproduction](../results/full_partition_scaling_20261029/REPRODUCE.md).

Compact protocols/code/rational summaries/certificates are committed. Bulk exact coefficients, anonymous packet/posterior data and executables remain ignored with size/SHA-256 entries in GENERATED_MANIFEST.json. Exact regeneration commands and the original/adapted cohort rules are in REPRODUCE.md. Staged artifact-budget validation and Git delivery receipts accompany the run. [Lane1 handoff](pending/step197_IDEAS_ROWS.md).

NEXT: Compute the exact N=11 prefix partition channel from joint reader trajectories, validating it against N=7.
