# Early-return floors and rising hazards in right-action deck ciphers — step 490

**UNPOWERED; no family verdict. No readable unknown plaintext appeared or was sought.** The exact theory shows that a mechanism can suppress early returns while preserving isomorphs. The eight-group natural-duration pilot cannot separate K0 from the published Eye early rate once whole-group uncertainty is retained, and the new corridor candidate does not meet the early-rate/S2 conjunction. No extra groups, seeds, action sets or widths were tried after this stop.

Owner/orchestrator step 490, lane2. UTC start **2026-10-30T04:38:00Z**, three-hour measured-awake cap; the owner-described nonsleeping Mac is conservatively charged every UTC second. Stage 1 checkpoint 04:44:58; exhaustive Stage 2 checkpoint 04:45:10; mixed-duration/censoring supplement 04:51:27; freeze 04:51:55; natural-duration census 04:51:55–04:51:56; pilot 04:52:08–04:52:14. Final delivery remains under the same cap. [CLOCK](../results/rising_hazard_theory_20261030/CLOCK.jsonl) records stage checks. One active numerical worker throughout, numerical pools 1; own-process nice +10 was denied by the sandbox and recorded. No helper remains.

Only the prompt-published Eye occupancy counts **4/144,11/144,17/288,34/576** and secondary first-hazard references **.0286/.0403** were used. The published lengths/prefix geometry enters only as the requested synthetic design. No Eye array, Eye file hash, fitted key, historical answer, private fixture, game/saves/login, download/install, external research post/contact, other-process intervention, setting change or power/event log was accessed. Public book inputs are read-only from the exact pinned main-checkout paths. All writes are in this task’s three owned paths; shared ledgers and other lanes’ running paths are untouched. No recovery gate or Tier2 credit is claimed.

## Quantities and exact laws

Time 0 is the first differing plaintext pair; K counts all consecutive differing pairs including time 0. Lag ell observes plaintext time ell, with emission **before** update. Equal input resumes at time K. A return is literal equality at an aligned position. Occupancy counts every observable return, including those after an earlier return. First-return hazard instead removes a pair from risk after its first return; truncation removes only unavailable positions. Bin rates divide pooled hits/events by pooled opportunities/risk. Zero hazard denominators and ratios stay undefined.

For decks D,E, fixed readers r_a and updates D←D U_a, set Delta=D⁻¹E. Cancellation gives

```text
return ⇔ Delta(r_b)=r_a
Delta_next = U_a⁻¹ Delta U_b
```

These two equations, augmented by source phase, memory and censoring state, give exact occupancy and killed first-return recursions at every lag 1..8. The full formulas, proofs, geometric two-phase recursion, and source assumptions are in the stage 1 frozen [THEORY.md](../results/rising_hazard_theory_20261030/THEORY.md). An N² moment matrix suffices for unconditional occupancy; the first-return law generally needs the killed full relative-permutation state. K’s marginal law alone is insufficient: differing letter identities, common-letter probabilities and source memory also matter. Averaging conditional hazards is incorrect; average first-event and risk masses before dividing.

## Theorem status

**T1 — PROVED, with explicit source assumptions.** For K=1, V=U_a⁻¹U_b, moved-set size s, iid common-letter reader weights w and wmax=max w_i, let M_ij=Σ_c pi_c 1{U_c(i)=j} and v_i=1{V(i)=i}. Then o_ell=wᵀM^(ell−1)v, and

```text
o_[1,4] ≥ (o_1 + 3 max(0,1−s wmax))/4.
```

Proof: common inputs conjugate Delta and preserve exactly s moved sites. Their total reader probability is at most s wmax at every lag. The first-lag read-site fixed points supply o_1 exactly. Uniform distinct A readers give max(0,1−s/A); U_a=S T_a with m transpositions per T gives s≤4m. Support and cycle type do not specify reader alignment, so they do not determine the early curve. The lower bound can be zero; no positive family-wide floor follows from isomorph invariance.

**T2 — PROVED criterion; COUNTEREXAMPLE to universally falling hazard.** If f_E,s_E are early first events/risk and f_L,s_L late events/risk, with positive relevant denominators, H>1 iff f_L s_E>f_E s_L. A fork-conditioned killed chain need not start quasi-stationary even with stationary iid letters. Quasi-stationarity implies constant hazard; a fixed mixture of geometric laws implies falling hazard; stationary input alone implies neither. Isomorph preservation remains exact because E=sigma D implies E U_q=sigma D U_q for every common q.

The smallest rising witness in the declared enumeration is N7, readers [0,2], U0=[1, 2, 3, 4, 5, 6, 0], U1=[1, 2, 5, 6, 3, 4, 0]. Its pooled hazards are **13/32** and **45/92**, hence **H=360/299≈1.204013**. Its occupancies at lags 1..8 are 1/2, 1/2, 1/4, 1/4, 5/8, 3/8, 9/16, 5/16. “Smallest” means N7 before 8/9, support≤4 class beforeTC8, then lexicographic ordered actions; it is not a minimum over all possible machines.

**T3 — COUNTEREXAMPLE to a source-only necessity; OPEN for the universal natural-source/S2 conjunction.** At N83 rotate all 41 even sites and all 42 remaining sites by the letter index a, then apply S(i)=i+1 mod83; read r_a=2a. Different letters give a relative permutation with **zero fixed points**. For K=1 every shared-suffix occupancy is zero, all common words retain one fixed relabelling, the alphabet is injectively readable, and universal no doubles holds. Thus a necessary universal k*>1 for early suppression is false. For geometric K this same construction has o_ell≤q, so some geometric laws also reach the Eye early ceiling without a long divergence. That inequality alone does not settle the measured q≈.925/.927 case.

The new pilot candidate COR38 rotates the first 38 even and 38 odd sites by a and fixes sites 76..82, then applies the same S; readers remain2a. A single differing letter gives support76 and seven fixed sites. Readers and all their one-action images lie outside the fixed corridor, proving **o_1=o_2=0 for an isolated K=1 fork**, for every common word. Later images can enter the corridor. This is a mechanism-derived early floor, independent of a prolonged differing plaintext run. Subsequent global forks in the nine-body design can interrupt this isolated-fork guarantee.

The candidate’s action law and width were fixed before the natural-K census and pilot. Its actions have **0 free secret bits** once A and the public rule are given; arbitrary initial output labels add log2(83!)=413.8993 gauge bits that equality statistics cannot identify. No MECHANISM_CAN set qualifies. **k* is not identified**: there is no universal value from the quoted counts and K alone, and a failed finite candidate cannot prove SOURCE_REQUIRED or IMPOSSIBLE.

## Stage 2: exhaustive independent verification

The C++ oracle stores two physical decks and emits before pulling. The separately written Python verifier propagates inverse relative site permutations and a live mask. It checks every integer occupancy/risk/first-event table entry, all T1 moments and bounds, T2’s exact cross-product criterion, and the derangement/corridor claims at N7–N9 and both N83 alphabets. Mixed-K controls independently compare physical enumeration, full killed-state DP, N² moments, and the geometric 2N² recursion at q=1/2. Censoring fixtures include repeated returns, lag 4/5/8/64 boundaries, absent returns and truncation.

There are two symbols with readers 0,2; U_a=S T_a. T preserves two rails of floor((N−1)/2) sites, fixing remaining sites. The support≤4 class includes **all** such T of support≤4. The TC8 class includes **all** rail permutations of even combined parity: at these sizes their minimal transposition distance is≤6, so exactly 8 within-rail swaps realize them by cancellation padding. This is a complete declared toy class, not all N83 TC8 keys or the leakage-conditioned canonical prior. Ordered sets may overlap between the two classes; the total is class-labelled checks, not deduplicated permutations.

|N|Class|Actions|Ordered action sets|Smallest lag 1–4 occupancy|H>1 sets|Undefined H|
|---:|---|---:|---:|---:|---:|---:|
|7|support4|20|400|1/16|190|167|
|7|TC8|18|324|1/16|180|114|
|8|support4|20|400|1/8|192|170|
|8|TC8|18|324|1/8|168|120|
|9|support4|83|6,889|0|3,210|2,797|
|9|TC8|288|82,944|0|52,992|16,368|

All **91,281 class-labelled action sets**, **23,367,936 common-suffix paths** and **186,943,488 output ticks** agree. No theory repair was needed. Full per-set lag 1..8 tables are ignored bulk, pinned in [EXACT_SUMMARY](../results/rising_hazard_theory_20261030/EXACT_SUMMARY.json) and the generated manifest. Minimal witness: [T2_MINIMAL_WITNESS](../results/rising_hazard_theory_20261030/T2_MINIMAL_WITNESS.json).

## Natural divergence lengths

The complete census finds **5,775,609 unordered eligible fork pairs** in nine pinned public books, comparing only positions within the same book. Two positions qualify when their preceding 10 normalized characters agree and their current characters differ. This represents a fork after every shared phrase of length≥10 once, rather than counting every longer shared prefix as a separate event. Normalization and alphabets match the pinned source convention; spaces are symbols. Overlapping occurrences remain included. Positions must have 128 subsequent characters; K≥128 is right-censored, never falsely counted as a stop. Books and pair counts are not independent replicates.

|Language|Books|Truncated mean K|P(K≤4)|P(K≤8)|Geometric censored MLE q|
|---|---:|---:|---:|---:|---:|
|en|3|13.331317|0.284869|0.474270|0.924993429|
|fi|6|13.768564|0.299390|0.477709|0.927380337|

The duration law used in the pilot is the **empirical** histogram: uniform book within language, then uniform eligible fork pair in that book, independently at each global split. The geometric q is only a descriptive fit; neither geometricity nor natural letter independence is asserted. Only durations transfer from books: equal and unequal letters in the synthetic generator are uniform, independent across ticks, with the exact pair marginal required by the theory. This isolates duration effects and is not a natural-prose model.

An independent Python literal-slice census matches the entire first book and fixed excerpts of all nine books against the C++ base31 census. All original public corpus size/SHA pins pass. Full per-book histograms, overflow counts and pins are in [NATURAL_K](../results/rising_hazard_theory_20261030/NATURAL_K.json); validation is in [FINAL_AUDIT](../results/rising_hazard_theory_20261030/FINAL_AUDIT.json).

## Stage 3: frozen pilot and power stop

Eight independent groups per family/source arm, four EN/four FI, give **48 groups /49,296 supplied plaintext characters**. One fixed key per family/alphabet is shared by all nine bodies and both source laws. K0 uses the canonical core8 factory; WF11 calls the frozen 437 factory read-only; COR38 is the sole new candidate. Namespace490000000+ identifies all draws. The exact nine lengths and all 36 prefix relationships are checked after encoding.

As in step122, global split times2,5,9,20,24 each have a divergent interval of lengthK; intervals are unioned. At active ticks distinct current prefix classes receive distinct letters. Otherwise all bodies receive one common letter. Thus “K=1” below means one differing tick **at each global event**, with possible later differences for a particular pair; it is not the isolated single-fork theorem.

The following predictions average exact letter-law expectations conditional on the eight realized duration plans. They are not unconditional across-key population estimates. Each occupancy denominator is 8×144=1,152 pair-clock opportunities; the Eye comparison is its one published group.

|Source|Family|Predicted lag 1–4|Observed lag 1–4|Predicted lag5–8|Observed lag5–8|S2 median|S2 range|
|---|---|---:|---:|---:|---:|---:|---|
|k1|K0|0.512238|0.572049|0.424355|0.422743|429.5|351–447|
|k1|WF11|0.330412|0.405382|0.278111|0.311632|279.5|154–467|
|k1|COR38|0.013271|0.001736|0.039178|0.015625|30.5|10–57|
|natural|K0|0.086168|0.051215|0.030628|0.022569|38|10–63|
|natural|WF11|0.067324|0.089410|0.034751|0.041667|57.5|21–77|
|natural|COR38|0.023740|0.038194|0.025823|0.026910|28|11–65|
|Published|Eye|—|0.027778 (4/144)|—|0.076389 (11/144)|66 over32 lags|one group|

Every group’s occupancy, first-event and risk arrays through lag 64 exactly match its plaintext/key conditional forecast, sealed before physical generation. Independent inverse-location encoding/decode checks 49,296 characters; fixed label-map covariance passes 150,576 shared-input pair-ticks; all universal no-double conditions and exact synthetic prefixes pass. A separate consumer independently derives forks from the synthetic ciphertext, recounts all 48 groups, decodes all characters, and rebuilds aggregate/bootstrap results into empty output storage.

The probabilistic moment check passes a predeclared familywise99% Hoeffding/union-bound tolerance across 66 cells, treating each whole nine-body group as one independent unit. Its **±0.770064** rate tolerance is deliberately conservative and supplies little precision at n=8; it is not evidence of a close statistical fit. The sharp checks are the exact exhaustive and pathwise conditional identities. No uncorrected all-bin2SE acceptance rule was used.

The **primary K0 natural-duration power gate fails**. Conditional predicted early occupancy=0.086168; the iid proxy Pr[Binomial(144,p)≤4]=0.00433764<.025. However, the 20,000-replicate stratified whole-group **97.5% interval is [0.010417,0.118056]**, containing 4/144=.027778. Both gates were required. The K=1 supplement separates clearly, but cannot substitute for the failed natural-duration primary.

The binomial calculation is exact **for its declared iid Bernoulli proxy**, not for dependent Eye ticks. The bootstrap describes this synthetic fixed-key/source ensemble; one Eye group supplies no group-population bootstrap. No claimed Eye population p-value or corrected first-hazard recount follows.

For completeness, observed natural-duration pooled first hazards are K0 .032407/.024565 (H=.758006), WF11 .066057/.041812 (H=.632967), COR38 .036101/.017690 (H=.490010). These have risk denominators distinct from occupancy. The supplied Eye .0286/.0403 (H≈1.41) remains secondary, not independently recounted here. COR38’s K=1 joint arm has H≈4.5795; that is a different source condition and does not establish the natural-duration target.

Even before the binding power stop, COR38’s observed natural early occupancy .038194 exceeds4/144 and its S2 median 28 lies below 45; only 2/8 S2 values lie in[45,95]. Its expectation .023740/.025823 is below both published ceilings but is insufficient for MECHANISM_CAN. Width, keys and seeds were not retuned. Failure of this candidate cannot establish a universal source requirement or impossibility.

Two delivery corrections preserve all frozen files and scientific outputs: the frozen 437 WF11 factory retains an affine initial label deck although freeze prose called decks identity; explicit inverse relabelling exactly reproduces identity-start outputs on all 16 WF11 groups. Also the original geometric diagnostic counted 128 rather than 127 known trials for censored K≥128; the table above uses the corrected censored MLE, changing q by less than10⁻⁶. The empirical K histogram, all pilot draws and the UNPOWERED verdict are unaffected. Full proofs/checks and original values are in [DIAGNOSTIC_CORRECTIONS](../results/rising_hazard_theory_20261030/DIAGNOSTIC_CORRECTIONS.json).

## Decision and reproducibility

**UNPOWERED takes precedence.** T1 and T2 are proved; T3 has a concrete counterexample to a universal early-return mechanism floor, while the natural-source/S2 universal question is OPEN. No SOURCE_REQUIRED, MECHANISM_CAN or IMPOSSIBLE family verdict is authorized. No k* is identified. The exact result separates mechanism capability from claims that plaintext must stay different: such a necessity cannot be inferred merely from isomorph invariance.

The governing [FREEZE](../results/rising_hazard_theory_20261030/FREEZE.json), [VERDICT](../results/rising_hazard_theory_20261030/VERDICT.json), [POWER](../results/rising_hazard_theory_20261030/POWER.json), [PILOT_TABLE](../results/rising_hazard_theory_20261030/PILOT_TABLE.csv) and [REPRODUCE](../results/rising_hazard_theory_20261030/REPRODUCE.md) contain exact rules, rows and commands. Bulk exhaustive tables, normalized source bytes and synthetic carriers are ignored under generated/, with size/SHA manifest. No shared research-map build was run, per lane 1 ownership; only the step 490 pending handoff is written. Required artifact-budget and Git delivery receipts accompany closeout.

NEXT: Derive a dependence-aware sample-size bound for the frozen duration-only K0 pilot using its eight whole-group rows and exact conditional moments, without new draws or Eye access.
