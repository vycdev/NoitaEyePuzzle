# Full ciphertext equality versus return masks — step 181

**Exact finite positive result:** in the frozen N=5 model, complete ciphertext equality contains **1.171704409 additional bits about global plaintext classes** and **0.417216294 additional bits about effective action pairs**, compared with same-clock return masks. These are mutual-information differences under an explicitly enumerated prior. They are not recovered-key bits, an 83-site estimate, or a recovery result. No readable text appeared; every source is an anonymous binary synthetic string. No Eye input was read, hashed or fitted.

Owner/orchestrator Tier 1, lane 5. UTC start **2026-10-29T16:02:33Z**; cap **12,600 measured awake seconds**, including delivery, with **1,200 seconds reserved**. One worker, no pools, subagents, numerical libraries, downloads or package installations. The Mac never sleeps according to the owner; monotonic time is charged, without power/event-log inspection. [Clock](../results/full_partition_information_bound_20261029/CLOCK.jsonl), [protocol](../results/full_partition_information_bound_20261029/PROTOCOL.json), [freeze](../results/full_partition_information_bound_20261029/FREEZE.json).

## Observation contract and sufficiency theorem

Let there be N physical sites and N distinct ciphertext labels. Let Z contain all unknown mechanical parameters and all source strings, with any joint prior. The encoder must determine, independently of initial label names, a reset-relative site path

`X(Z) = (x_1, ..., x_L)`.

Both bodies reset to the **same** deck D0. More generally, the theorem permits any number of bodies sharing that reset. Assume that, conditional on every supported Z, D0 is uniform over all N! bijections from sites to ciphertext labels. In particular, an independent uniform D0 satisfies this assumption. There is no observation noise and no label-dependent feedback into X. The observed named ciphertext is `C_i=D0(x_i)`.

Write Q(v) for the equality partition of all indexed positions of v, canonically encoded by first occurrence in a fixed body-major order. If X visits r distinct sites, then for **every fixed site path x and every named ciphertext c**,

`P(C=c | X=x) = 1{Q(c)=Q(x)} (N-r)!/N! = 1{Q(c)=Q(x)}/(N)_r`.

Proof: equal sites must have equal labels, and distinct sites must have distinct labels. An incompatible partition therefore has zero likelihood. For a compatible c, assigning its r labels to the r visited sites fixes exactly r entries of D0; the remaining entries have (N-r)! completions. There are (N)_r named ciphertexts in the global-label orbit of that partition. Their probabilities sum to one.

Consequently the channel from Z to C factors as `Z -> Q -> C`: conditional on Q, assign its blocks a uniformly random injective list of ciphertext labels. For any prior on Z obeying the stated conditional-uniform-deck assumption,

`P(Z | C=c) = P(Z | Q=Q(c))`, and `I(Z;C)=I(Z;Q)`.

This also holds for any function or marginal of Z, including effective actions, readers, jointly unknown texts, or named plaintext. It holds conditional on fixed/public framing and on metadata that is a function of Q. It **does not** make Q sufficient for D0 itself, for a parameter correlated with D0 outside Z's conditional-uniform contract, or for an original generating recipe containing D0. Integrating a nuisance permutation is not a claim that an actual key loses log2(N!) independently recoverable bits.

A nonuniform or parameter-dependent D0 prior can assign unequal probabilities to compatible ciphertexts within one label orbit. Then Q need not be sufficient. The exact necessary property for this likelihood reduction is the stated conditional uniformity on the visited assignments; independence and uniformity on all N! decks are convenient stronger assumptions. Some special nonuniform priors may still preserve sufficiency for selected targets, but none is assumed here. A supplementary **legal N=4** counterexample uses two coordinate-conjugate legal keys with equal prior and D0 fixed to identity independently of the key: the named output identifies the key hypothesis (1 bit), while their common Q identifies neither (0 bits). All 24 D0 weights, including zeros, are explicitly summed. [NONUNIFORM_LEGAL.json](../results/full_partition_information_bound_20261029/NONUNIFORM_LEGAL.json). This strengthens the arbitrary-site-path nonuniform fixture already frozen in the pilot; it changes no main count.

Four distinctions matter:

| Operation or equivalence | What changes | What remains identical |
|---|---|---|
| Global ciphertext-label permutation pi | D0 becomes pi composed with D0; C becomes pi(C) | Q; the likelihood under independent uniform D0. Named C generally changes. |
| One global plaintext-letter relabeling sigma | Text letters and their reader/action names are permuted together | The named ciphertext. It is a prior symmetry only when the source/mechanical prior also respects it. |
| Physical coordinate gauge g | `r'=g r`, `U'=g U g^-1`, `D0'=D0 g^-1` | Every named output for the same text. This does not change plaintext letters. |
| Observed-ciphertext equivalence | Different legal texts/keys may be used | This particular full named C, certified by exact re-encryption. This need not be a gauge or all-word functional equivalence. |

There is also a separate factorization redundancy: different `(S,T0,T1)` descriptions can give identical final `(U0,U1)`. Their **prior masses must be added**.

Q includes all within-body, cross-body and cross-clock equalities **and inequalities**. It can be represented by a consistent partition, rather than treating pair comparisons as independent bits. A same-clock return mask discards cross-clock relations and is generally a strict coarsening. The legal witnesses below and the capability fixture demonstrate strictness without any Eye input.

## Valid information upper bounds

For L positions, the unconstrained number of equality partitions realizable with N labels is

`B_{L,<=N} = sum_{r=1}^{min(L,N)} {L brace r}`.

Thus `I(Z;C)=I(Z;Q) <= H(Q) <= log2 B_{L,<=N}` under the theorem's assumptions. This is an **upper** bound, not a lower bound on key information or an impossibility theorem for a model with a smaller effective target.

Known equalities may first collapse positions into vertices. Put an edge between any two resulting vertices that are required to differ. Let `S_G(k,r)` count partitions of these k vertices into r nonempty independent sets. Then the restricted capacity is at most `log2 sum_{r<=N} S_G(k,r)`. Additional mechanical/source restrictions can reduce it. At one clock, k_t bodies admit at most `sum_{r<=N}{k_t brace r}` same-clock partitions; multiplying these counts over clocks gives an upper support count even when clocks are dependent. Neither the raw pair relations nor their marginal entropies can be added as independent evidence.

For any nested mask M=f(Q),

`I(Z;Q)-I(Z;M) = I(Z;Q | M) <= H(Q | M)`

`<= sum_m P(m) log2 |{q in support(Q): f(q)=m}| <= log2(maximum fiber size)`.

The exact N=5 restricted count, imposing only `Q0=Q4`, `Q1!=Q5`, within-body adjacent inequalities and at most five blocks, is **136**. Every one occurs in the legal model. Therefore the support upper bound is **log2(136)=7.087462841 bits**; actual H(Q) is lower. The four M fibers have **89,21,19,7** full partitions, for masks 00,01,10,11. The exact average loss ceiling H(Q|M) is **5.224023526 bits**, below the maximum-fiber bound log2(89)=6.475733431. Actual target information lost is much smaller, as measured below. These are finite-domain capacities, not numerical extrapolations to N=83. [Bounds and collisions](../results/full_partition_information_bound_20261029/BOUNDS_AND_COLLISIONS.json).

## Frozen finite prior, observations and capability

The protocol and both enumeration implementations were hashed at **16:07:13.023 UTC**, before the pilot and main. No frozen file subsequently changed. The model is N=5, A=2, two ordered reset bodies of length four. Uniform source tuples satisfy `x0=y0` and `x1!=y1`; the other four symbols are independent uniform bits. This gives **64 distinct source tuples**, each mass 1/64, and **32 global plaintext classes**, each containing two tuples and having mass 1/32. One global relabeling acts on the concatenation of both bodies. There is no natural language, motif, BE(3), or TC prior.

A factorized key is `(S,(r0,r1),T0,T1)`. S ranges over all 5-cycles; the reader pair is ordered and injective; each T is exactly one transposition; `U_a=S composed with T_a`. Retain only keys satisfying `U_a(r_b)!=r_a` for all a,b. Every **distinct legal factorized tuple** receives equal prior. Emit `D(r_a)` and then set `D <- D composed with U_a`. Integrate one independent uniform D0 analytically.

Targets are **F=(U0,U1)**, the effective action pair with readers marginalized; **E=(r0,r1,U0,U1)**, the effective encoder; and **P**, the globally canonical plaintext class. E is reported separately so action information is not silently credited with reader information. Coordinate names are retained in these finite variables. Coordinate-conjugate descriptions have identical observation laws under this symmetric prior; their labels are not recovered coordinates or original-key identities.

Observations are nested `Q -> M -> R -> Z`. Q is the complete eight-position equality partition. M includes the ciphertext opening length and **all clocks strictly after its first mismatch through overlap**. Here injective readers and the source force opening length one, the first mismatch at zero-based clock 1, and retained return indicators at clocks **2,3**. R retains the same opening metadata and only the number of those returns. Z is constant. This clock convention is fixed before enumeration.

The binding N=4 auxiliary fixture passed before main:

| Exact check | Result |
|---|---:|
| Legal factorized keys / sources / effective encoders | 768 / 64 / 408 |
| Integrated equally weighted key-source cases | 49,152 |
| Explicit key-source-D0 cases, all 24 decks | 1,179,648 |
| Distinct site paths checked against every D0 | 1,944 |
| Global-label invariance checks | 1,119,744 |
| Independently constructed keys, sources, joint and named-output frequency tables | Exact agreement |

One enumerator constructs cycles from rooted cyclic orders and swaps from endpoint pairs. The other filters all permutations for cycle/transposition types, constructs sources by filtering all ordered body pairs, and uses explicit deck arrays. The pilot checks every conditional likelihood, its entire compatible label orbit, its zero mass outside that orbit, aggregate normalization, source masses, and global-label invariance. An all-equal output and a first-output mismatch both have zero prior mass. [Auxiliary](../results/full_partition_information_bound_20261029/AUXILIARY.json).

The capability domain has two equally probable paths, written as bodies: **0101 / 0232** and **0121 / 0232**, with uniform D0 on four sites. Both have opening one and return mask 00. Their full partitions differ: the first body's clock 2 equals its clock 0 only in the first path. Their named-ciphertext orbits are disjoint. The implementation reports exactly **I(full;hypothesis)=1 bit**, **I(mask;hypothesis)=0**, and optimal success **1 versus 1/2**. A separately exported legal N=4 pair also has the same mask and different full partitions. Deliberately retaining only same-clock equality loses this relation.

Timing the first **128 lexicographic legal N=5 tuples × all 64 sources** takes 0.155 seconds in the first implementation and 0.087 seconds in the second. Scaling both rates to the **48,000 unconditioned tuple upper bound**, multiplying by ten and adding 120 seconds for setup yields **1,028.843 seconds**, below **11,109.549 research seconds** remaining after the delivery reserve. The pilot therefore authorized the frozen census. No random scale-up or recovery stage followed. [Capability](../results/full_partition_information_bound_20261029/CAPABILITY.json).

## Complete exact census and induced prior

There are **21,120 legal factorized keys**, **1,370 effective action pairs**, and **12,000 effective encoders**. The **1,351,680** key-source cases are equally weighted, mass **1/1,351,680** each; D0 is integrated, not sampled. Every aggregate below has integer numerators over that denominator. The complete joint table has **732,000 nonzero (E,P,Q) cells**.

| Number of factorized descriptions of E | Number of E values |
|---:|---:|
| 1 | 4,080 |
| 2 | 7,560 |
| 4 | 120 |
| 6 | 240 |

Their weighted total is 21,120. For F with readers marginalized, multiplicities are **7:240, 10:240, 14:120, 16:270, 18:240, 20:120, 24:120, 72:20**, written `factorized mass numerator:number of F values`. Thus neither E nor F is accidentally treated as uniform. H(F)=**10.254512205**, H(E)=**13.428711135**, H(P)=**5** bits. A plaintext-class mass sums all its source members and physical witnesses; it never takes the best physical key.

| Observation | Support | H(observation), bits | I(F;observation) | I(E;observation) | I(P;observation) |
|---|---:|---:|---:|---:|---:|
| Full Q | 136 | 6.900072403 | 0.469504871 | 1.805688543 | 1.272685788 |
| Return mask M | 4 | 1.676048877 | 0.052288576 | 0.147666440 | 0.100981379 |
| Return count R | 3 | 1.303233304 | 0.047764679 | 0.106089377 | 0.066795158 |
| Constant Z | 1 | 0 | 0 | 0 | 0 |

| Observation | H(F given observation) | H(E given observation) | H(P given observation) |
|---|---:|---:|---:|
| Q | 9.785007334 | 11.623022591 | 3.727314212 |
| M | 10.202223628 | 13.281044694 | 4.899018621 |
| R | 10.206747526 | 13.322621757 | 4.933204842 |
| Z | 10.254512205 | 13.428711135 | 5 |

| Refinement | Extra observation entropy | Extra F information | Extra E information | Extra P information |
|---|---:|---:|---:|---:|
| M to Q | 5.224023526 | 0.417216294 | 1.658022103 | 1.171704409 |
| R to M | 0.372815573 | 0.004523898 | 0.041577063 | 0.034186221 |

All data-processing inequalities hold. Observation entropy is **not** substituted for action information. In particular every M observation supports **all 1,370 F values**, yet M has **0.052288576 bits** about F because their likelihoods differ. An existential feasible-set count with no eliminations does not establish zero Bayesian information. This explains why this census answers a different question from steps 104/118's U count.

The entropy values are base-two logarithmic expressions evaluated numerically from exact rational tables; the probabilities themselves are exact. [SUMMARY.json](../results/full_partition_information_bound_20261029/SUMMARY.json) contains every Q/M/R/Z mass and plaintext posterior numerator, induced prior multiplicities, exact support-mass distributions, collision probabilities and decision fractions. The ignored model/joint tables and their hashes are in the bulk manifest.

## Rational posterior and collision results

All masks have opening one. Their exact masses and best plaintext-class posterior probabilities are:

| Return mask | Mass numerator / 1,351,680 | Reduced observation probability | Best class posterior | Number of full-Q refinements |
|---|---:|---:|---:|---:|
| 00 | 736,320 | 767/1408 | 5/118 | 89 |
| 01 | 239,040 | 249/1408 | 17/332 | 21 |
| 10 | 265,920 | 277/1408 | 55/1108 | 19 |
| 11 | 110,400 | 115/1408 | 13/230 | 7 |

R=0,1,2 has masses **736,320;504,960;110,400**, or **767/1408;263/704;115/1408**. Its best class posteriors are **5/118;12/263;13/230**. Q uses 3,4,5 labels with aggregate mass numerators **79,680;673,440;598,560** respectively. For an individual named C in a Q orbit with r labels, its marginal probability is its Q numerator divided by **1,351,680 × (5)_r**; the same factor cancels in every target posterior.

Posterior support is the number of positive-mass target values, rather than the number of key recipes:

| Observation | F support min–max; weighted mean | E support min–max; weighted mean | P support min–max; weighted mean |
|---|---|---|---|
| Q | 240–1370; 1720465/1408 | 240–6120; 1412595/352 | 4–30; 2077/128 |
| M | 1370–1370; 1370 | 8160–12000; 991005/88 | 32–32; 32 |
| R | 1370–1370; 1370 | 8160–12000; 128550/11 | 32–32; 32 |
| Z | 1370–1370; 1370 | 12000–12000; 12000 | 32–32; 32 |

All **136 Q collision classes** contain multiple plaintext classes; none uniquely identifies P. Their exact histogram, written `P support:number of Q observations`, is **4:1, 6:6, 7:2, 8:6, 9:4, 10:13, 11:8, 12:10, 13:14, 14:8, 15:16, 16:12, 17:6, 18:4, 19:8, 20:5, 21:4, 22:1, 23:2, 24:4, 28:1, 30:1**. Each M and R observation supports all 32 P classes. Complete per-target weighted support histograms and every posterior cell are retained. The probability that two independent draws have the same observation is **147439/15859712** for Q, **185061/495616** for M, **439095/991232** for R, and **1** for Z. These collision probabilities are descriptive prior quantities, not false-positive rates.

The exact optimal decision success is `sum_o max_p count(p,o) / 1,351,680`:

| Observation | Best P-class success | Best 98%-character ball success after global letter alignment |
|---|---:|---:|
| Q | 889/5632 = 15.784801% | 889/5632 |
| M | 131/2816 = 4.651989% | 131/2816 |
| R | 63/1408 = 4.474432% | 63/1408 |
| Z | 1/32 = 3.125% | 1/32 |

The full-Q advantage over M is exactly **57/512**, or **11.1328125 percentage points**. At eight characters, even one error gives only 7/8=87.5% accuracy. Requiring at least 98% therefore gives Hamming radius **floor(.02×8)=0**, after one global letter alignment: its optimal ball is exactly one canonical plaintext class. These are prior-averaged Bayes limits in this eight-character domain, not a test of the owner's full-size recovery gate.

## Explicit witnesses and independent verification

A full-partition improvement witness has the same opening one and return mask 00 but two different Q values:

| Full Q, written as bodies | Prior numerator | Positive P classes | Best P posterior |
|---|---:|---:|---:|
| 0101 / 0210 | 4,320 | 9 | 5/18 |
| 0101 / 0212 | 4,320 | 8 | 2/9 |

The posteriors differ (their best classes are also different), proving additional target information rather than only a larger observation alphabet. In the first output, body 2 clock 3 equals body 1 clock 0; in the second it does not. A feature deliberately dropping cross-clock equalities merges this pair. Each has an exported legal key, deck and source representative, re-encrypted independently.

A different witness demonstrates residual full-ciphertext ambiguity. Both members use readers **(0,1)** and the same initial deck **[0,3,1,2,4]**. Permutation lists below map input sites to output sites:

| Member | Source bodies | S | T0 | T1 |
|---|---|---|---|---|
| A | 0000 / 0100 | [1,3,0,4,2] | swap(0,4) | swap(0,4) |
| B | 0000 / 0101 | [2,3,1,4,0] | swap(2,4) | swap(3,4) |

Both encrypt **exactly** to the one common named ciphertext **0101 / 0201**. Their source classes differ in one of eight positions even after optimal global relabeling. Every S is a 5-cycle; every T is a transposition; the ordered readers and all universal no-double inequalities are checked. Both source tuples have positive frozen prior. This is an observed-C equivalence certificate, with no claim of all-word equivalence or a complete count of alternatives. [WITNESSES.json](../results/full_partition_information_bound_20261029/WITNESSES.json).

The second main implementation reverses the loop order (sources outermost, distinct factorized keys inside), independently constructs keys/sources, and advances explicit physical deck arrays. It additionally checks physical outputs against backward action-word site evaluation. It reproduces **all 732,000 (E,P,Q) integer cells**, **1,351,680/1,351,680 total mass**, every induced multiplicity, every observation/plaintext posterior cell and the selected exported posterior receipts. The identical E cube also establishes exact action marginals. Independently serialized full joint files have the same SHA-256:

`70f444c9704477640eaf9f46dc8abfd53872f35edc34ede5f53883c4b418b44b`.

All four exported main witness representatives are independently physically re-encrypted; the two residual-collision sources use the identical named ciphertext. The all-equal/invalid-opening control has zero mass. The constant feature has exactly the full mass and zero mutual information. These are **deterministic negative controls**, not matched nulls, readable-text tests, or a null false-positive study. A post-census descriptive supplement also recomputes plaintext conditional entropy through `H(P,O)-H(O)`, independently of the primary per-posterior entropy sum; agreement is within 1e-12. It does not change the frozen model, observations or decision rule. [Validation](../results/full_partition_information_bound_20261029/VALIDATION.json), [freeze recheck](../results/full_partition_information_bound_20261029/FREEZE_RECHECK.json).

## Overlap and transport limits

The read-only IDEAS/map check found step 142's Bell-capacity caveat and steps 104/118's restricted return observations. This task supplies the missing integrated full-partition likelihood and a separately frozen Bayesian census. It does not repeat their stopped searches, step 174's full-size reader reachability, or step 179's known-text future behavior; no 173–177 or 179 result artifact was read. The local copies of allowed 104/118 notes/fixtures were available, so no other clone was needed.

| Destination | Assumptions needed to transfer the sufficiency theorem | What would still need new work; what does not transfer |
|---|---|---|
| Step 157 reduced N=11 source | One common reset, noiseless label-independent site paths, a lifted independent-uniform D0 prior (or proof of uniform visited assignments) for the chosen latent variables. A fixed D0=id gauge must be accompanied by its correctly transformed mechanical prior. | A=4, two-transposition actions, nine bodies/137 characters, substitutions, motif, BE and tree conditioning differ. Recompute induced factorization/source masses and Q fibers. None of the N=5 bits, success rates or collision counts transfer. |
| TC-m16-L3 at N=83 | Verify D0's conditional law jointly with readers, action/shuffle parameters and any favorite-label/region variables. Support equivalence and coordinate gauge alone do not prove that law. | TC is a nonuniform generator; favorite labels, regions and rejection may introduce dependencies. Marginalize their actual joint weights. Exact-m transposition support counts are upper support counts, not recipe entropy or independent information. No tiny-to-83 numerical extrapolation. |
| Natural books | D0 must remain uniform conditionally on source and mechanics. The theorem then can concern named text as well as anonymous classes. | Natural named-letter probabilities and long dependencies replace the uniform binary source. Global letter relabeling need not be a source-prior symmetry; a canonical class is a different decision target from readable named text. No books were read or drawn here. |
| Nine-body opening tree | All bodies must use the same reset labeling; retain every indexed output and correctly specified framing. Contract known must-links and retain required inequalities before counting partitions. | Shared histories and tree edges are dependent. Independent decks per body require a different likelihood; cross-clock relations cannot be replaced by independent pair bits. Source conditioning and exact joint weights must be recomputed. |

Step 123's gauge/support qualifications remain essential: raw ordered swap recipes can collide, and support ceilings are not lower bounds on identifiable behavior. Nothing here supplies a full-size impossibility theorem or an actual-key entropy reduction.

Step 170 remains **TOO WEAK under its frozen calibration rule**, with **no recovery or null cases run**. Its **20 finite competitors all favored truth**; the two immobile starts supplied no discrimination comparison. Walk length is not plaintext Hamming distance, and gap medians used unequal competitor sets. This census does not establish that 170's score is weak, restart its recovery, or amend the standing **98% plus proven-equivalence** owner gate.

## Clocks, preservation and reproduction

| Stage | UTC checkpoint | Measured awake seconds since start |
|---|---|---:|
| Input review | 16:03:57.063 | 84.063 |
| Frozen capability/timing pilot | 16:07:23.454 | 290.453 |
| Full census | 16:08:05.176 | 332.175 |
| Independent full census | 16:09:26.746 | 413.745 |
| Descriptive capacity/entropy supplement | 16:11:02.247 | 509.245 |
| Scientific closeout / delivery begins | 16:18:14.585 | 941.581 |

The main census consumed **38.459 seconds**; the independent full enumeration/validation consumed **56.784 seconds**. Subsequent legal nonuniform control, documentation, checks and Git delivery remain charged in CLOCK.jsonl under the same cap. All helpers finish; no persistent process is launched. The 20-minute delivery reserve was preserved.

Owned writes are this note, the task result directory, and [step181 pending rows](pending/step181_IDEAS_ROWS.md). Shared ledgers, maps, README and AGENTS remain untouched. Initial filename-only discovery over results was broader than the exact-path rule; the step170 common.py path/clock utility and protocol were also read while locating the allowed model. No private/raw/truth content, historical generated key/answer, Eye array/pair cache, book, running-step artifact or scratch content was opened or hashed. These input-review deviations are disclosed in [PROVENANCE.json](../results/full_partition_information_bound_20261029/PROVENANCE.json). No game/save/login, external posting/contact, other-process intervention, system/power setting or event log was used.

The four ignored bulk outputs total **46,634,959 bytes**, with exact size/SHA-256 entries in [GENERATED_MANIFEST.json](../results/full_partition_information_bound_20261029/GENERATED_MANIFEST.json). Compact code, exact probabilities, freeze, checks and witnesses are committed. [REPRODUCE.md](../results/full_partition_information_bound_20261029/REPRODUCE.md) gives isolated regeneration commands and dependencies; no historical campaign is run. Staged artifact-budget and delivery receipts are included alongside the results.

NEXT: Derive certified full-partition versus return-mask capacity bounds for step 157's reduced N=11 nine-body opening tree, retaining its source/legality assumptions and exact factorized-prior qualifications; no recovery search.
