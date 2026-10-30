# Weighted-index null quotient and finite-horizon bounds — step534

**PROVED for the stated iid surrogates; FINITE_VALIDATED by exact rational census. No readable text appeared or was sought.** Retaining protected images q and the exact index-weight class of the inverse location of every unused image gives a sufficient orbit quotient. It includes unused/unused color exchanges, has constant lift count ∏d_c!, and reduces to the completed506 quotient when the weights are equal. It is not claimed minimal. At N83 with iid floor-converted32-bit words, the pre-fill path/endpoint TV upper bounds against ideal iid indices are **0.000004924663979610 at h2048** and **0.000019698655918440 at h8192**. These are probability-model bounds, not production measurements or literal-tag PRNG certificates.

The final frozen census has **21 cases, 2,508 feasible full P, 229 augmented states, and 85,488 ordered index settings** (counted separately by case). Every lift's transition row agrees exactly. All **84** full/quotient horizon comparisons at h=0,1,2,8 and **168** completed-packet comparisons at C=1,3 agree exactly, with maximum rational discrepancy **0**. All required stages completed.

## Authorization, inputs and timing

Owner/orchestrator Tier1, step534, lane4. Charged start **2026-10-30 06:27:18 UTC**; three-hour deadline09:27:18; delivery reserve1,200 seconds; scientific cutoff09:07:18. UTC elapsed is conservatively charged as awake on the nonsleeping Mac. CLOCK.jsonl records stage boundaries; START_AND_PINS.json records the start and named static dependencies. Computation uses one serial worker, pure Python rational/integer arithmetic, and numerical thread settings1. The venv interpreter is invoked by its absolute path because bare `python` was unavailable. No installation was needed.

The completed506 definitions, source construction and finite implementation are read-only and pinned to commit **6abd22794132cb232e6f81b1778573289b72c121**. The named444 report supplies the completed original-H audit context. The targeted IDEAS/research-map search located506's weighted-index NEXT and no completed augmented result. No step536 artifact, old generated input, sibling output or production packet was consumed.

One setup instruction-discovery command used an overbroad filename-only `find` across the checkout with scratch/generated exclusions; it returned only root AGENTS.md. It opened or hashed no research input or private fixture. This was broader than the exact-path discovery rule; all subsequent research reads used named allowlisted paths. The exception is recorded in ASSUMPTION_REVIEW.json.

## PROVED: exact augmented quotient

The complete [proof](../results/weighted_index_null_quotient_and_bounds_20261030/QUOTIENT_AND_BOUND_PROOF.md) gives assumptions and equations. B is the union of ORIGINAL H half-open windows, U its source labels, and A the labels at protected positions satisfying inclusive t<=OPEN[i]. P[old]=new; P fixes A. Feasibility tests the original per-body histogram inequalities and adjacent known-value exclusions, and does not require a legal completion. Fixed-only positions outside B do not impose extra domain-fixing conditions.

For W uniform on integers0,...,M−1, index i has integer word bin

`[ceil(iM/N), ceil((i+1)M/N))`.

Thus `w_i=[ceil((i+1)M/N)−ceil(iM/N)]/M`. With M=kN+r, r bins have k+1 words and N−r have k. A floor-word law has at most two weight classes; the three-class controls explicitly use a more general rational-atom proposal law.

Partition untracked domains into V_c by their exact weights λ_c, with sizes d_c. The group ∏Sym(V_c), fixing U pointwise, acts by relabeling untracked domains. The pair `(q=P|U, chi(z)=class(w_(P^-1(z))))` for every unused image z identifies exactly its orbits. Injectivity makes the action free, so every orbit has **L=∏d_c!** full lifts. The q-only fiber has d! lifts; its refinement contains d!/L colorings.

The off-diagonal rates are:

* tracked a,b outside A: exchange their images at rate2w_aw_b, if feasible;
* tracked a outside A and unused image z of class c: replace q(a) by z at rate2w_aλ_c; its former image becomes unused of class c;
* two unused images of distinct classes c,d: exchange their colors at rate2λ_cλ_d, while q stays fixed.

Self moves, must-touching proposals, same-class unused swaps, infeasible proposals and zero-rate terms are accounted for on the diagonal. The equations depend only on the augmented state, proving strong lumpability. Omitting the last class-changing transition would be incorrect.

The full iid kernel is symmetric. The quotient's reversible mass is proportional to its actual orbit size; here those sizes are proved constant, so the quotient is also symmetric. Uniform full P within each connected component is stationary. Positive-weight within-class swaps connect each lift fiber; then full/quotient components correspond with size ratio L. With d_0 zero-weight untracked domains, each quotient component instead has d_0! full components above it, each intersecting a fiber in ∏_(λ_c>0)d_c! states. Identity pushes to its exact q and inverse-weight coloring, without assuming initial uniformity within a fiber.

Equal weights recover506; singleton untracked classes can identify the entire full state. In the final suite, reductions range **1–120**, with the ordinary N6 nonuniform examples reducing360 full states to15 or30, and the three-class example to90. The N3 nonuniform examples have no reduction. Hence the augmentation can be useful but is not automatically small. For production's two classes its overhead over q is the binomial number of unused-image colorings; no production U or state space was enumerated.

## PROVED: proposal-only error and its limits

Let δ=TV(one index, ideal uniform). Exact bin arithmetic gives

`δ=r(N−r)/(NM)`.

The exact ordered-pair discrepancy ε sums the absolute deviations of the LL, two mixed, and HH bin products; it satisfies ε≤2δ−δ². Maximal coupling of each iid ordered proposal pair gives

`TV(paths through h) ≤ 1−(1−ε)^h ≤ min(1,hε)`.

Identical proposals produce identical full paths for **every** original-H feasibility predicate, including rejection/self ticks. Taking endpoints cannot increase TV. This argument does not need a quotient or a mixing theorem.

At N83,M=2^32: k=51746593,r=77,

* δ=231/178241142784;
* ε=76394583347313/31769904980946275270656;
* h2048 upper=76394583347313/15512648916477673472≤**0.000004924663979610**;
* h8192 upper=76394583347313/3878162229119418368≤**0.000019698655918440**.

Decimals round upward. The iid floor-conversion bias is therefore tightly bounded for **unconditioned pre-fill** events at these horizons. This says nothing about distance from stationarity or the effect of changing the horizon itself.

For residual sizes m_i, every attempted descending Fisher–Yates uses one call at each bound m_i,...,2. With finite cap C, an all-output bound, including FAIL, is

`B=min(1, hε + C∑_i∑_(n=2..m_i) δ(n,M))`.

The proof couples agreeing histories and pads unvisited potential calls. It accounts for every possible rejected attempt, body stop, cap and adaptively unvisited call. The proposal-only bound is not transferred to actual weighted fills. Exact legal body masses are sums of nonuniform indexed shuffle-path masses; first-success geometric factors are then applied, and full annotations are aggregated into distinct packets.

If the two algorithms have success probabilities p,q>0, conditional TV is at most `min(1,B/max(p,q))`. An explicit lower bound α gives `min(1,B/α)`. The finite receipts supply exact p,q. For production, well-formed original/no-double framing with total length≤1027 gives the symbolic common lower

`α_h=83^(-h) [floor(2^32/1027)/2^32]^1027`.

It follows from all-self proposals and one specified original-order shuffle path on first attempts. It is astronomically small and yields only the vacuous conditional upper1. No informative production successful-packet bound is claimed. A literal fixed PRNG tag supplies a deterministic sequence; none of these iid coupling probabilities or stationary/mixing claims transfers to it.

## FINITE_VALIDATED: instruments, freeze, pilot and census

Before the final pilot, the complete implementation included literal full-P feasibility, direct augmented states, exact word-bin aggregation, full/quotient kernels, rational horizons, weighted fills, certificate consumption, bound checking, numerical reporting and empty reconstruction. model.py never selects a full lift; oracle.py independently enumerates literal permutations, integer word atoms, original-H bases, direct completed words and sequential shuffle/attempt laws. engine.py checks every lift and reconstructs all certificate fields from specifications.

Ten deterministic instruments cover symmetric/equal weights and M divisible by N, unequal two-class and three-class laws, unused-domain color changes, fixed labels, feasibility-disconnected support, zero-weight support, singleton classes, and zero/unequal completion cases. They total **132 full states and66 augmented states**. **114** small N/M bin laws plus production arithmetic are independently checked. These are capability instruments, not random power requirements or independent population samples.

Eight faults pass their rehashed byte-integrity check and fail semantic consumption: weight labels, valid-permutation state membership, lift counts, transition mass, horizon, rational law, report prose and a false TV bound. The deliberately unaugmented q example has U={1}, P=[0,1,2] and P'=[2,1,0], with the same q=[1] but transition probabilities **1/4 versus1/8** to q'=[0] at N3,M4. The deliberately claimed zero TV bound fails against exact h1 TV **7/72**.

Two preparation issues were corrected openly. PREFREEZE_REPAIR.json preserves a fault-wrapper KeyError before any first pilot. A later freshness review found that one preliminary N4 nonuniform case duplicated a rehearsal instrument; FRESHNESS_AMENDMENT.json preserves the entire preliminary run and its original freeze, with no fresh-suite credit. Only the deterministic scientific suite data were changed; mathematical consumers/wrappers stayed byte-identical. The final main moduli are **5N+1 and5N+2**, with equal6N and disconnected5N+1 controls, plus predeclared fixed, zero-completion, three-class, empty-U and zero-support supplements. There was no reduction- or outcome-based carrier selection.

The complete rehearsal and its empty rebuild were rerun, then the final code and suite froze at **06:48:01 UTC**, before final scoring. The same predeclared N4/N6 pilot carriers passed every row, normalization, kernel, horizon and packet check. The doubled census/rebuild plus delivery forecast was **1210.337 seconds**, against **9551.923 seconds** available. The final census took about1.094 seconds; its full empty scientific rebuild about1.089 seconds before control reconstruction. Final totals are **48 full components and28 augmented components**, with exact zero-class accounting.

The [deterministic numerical report](../results/weighted_index_null_quotient_and_bounds_20261030/NUMERICAL_REPORT.md) gives every carrier's state, lift, component and completion-product counts. [CENSUS.json](../results/weighted_index_null_quotient_and_bounds_20261030/CENSUS.json) retains every exact proposal TV/upper, cap success probability, conditional comparison and packet-law hash. Representative h1 comparisons illustrate that the bound is conservative:

| Final carrier | Actual full endpoint TV | Proposal upper | Actual C3 all-output packet TV | All-call upper |
|---|---:|---:|---:|---:|
| N3, M16 | 31/1152 | 31/576 | 224026042267853/5410421842378752 | 247/576 |
| N6, M32 | 83/2304 | 31/576 | 63925004211705497/2770135983297921024 | 139/576 |
| N6, three-class rational atoms | 163/882 | 128/441 | 1803478366027/44263551983616 | 445/882 |
| N4, M1 zero-support control | 3/4 | 15/16 | 110249/110592 | 1 |

The final empty reconstruction starts from frozen specifications and code, reads no saved state/kernel/law as a scientific input, and matches **21/21 certificates**, all controls/fault results, all exact bounds/comparisons and numerical prose. ASSUMPTION_REVIEW.json records a separate code/proof inspection by this executor; it is not an independent human/agent review and does not consume536. REBUILD.json records the complete reconstruction. Bulk certificates, rational laws and preparatory artifacts remain ignored, with sizes/hashes and exact commands in GENERATED_MANIFEST.json and REPRODUCE.md.

## Claim status and preservation

**PROVED:** sufficient weighted orbit quotient, lift counts/transitions, reversibility/component treatment, identity pushforward, iid proposal-path bound, all-indexed-call bound, and conditional inequality under explicit success probabilities/lower bounds.

**FINITE_VALIDATED:** final exhaustive N3–N6 census, all specified rational horizons/caps, deterministic controls, fault sensitivity and empty reconstruction. These checks support the implementation; they do not enumerate N83 or prove a production mixing time.

**COUNTEREXAMPLE:** q alone fails for nonuniform weights; an exact positive finite TV refutes the false zero bound. **INCOMPLETE:** no required task stage; N83 connectivity/mixing, an informative production success-conditioned estimate, uniform distinct-packet laws and literal-tag probability/mixing certificates remain outside the proved scope.

Only this note, notes/pending/step534_IDEAS_ROWS.md and the new task results directory are owned. Shared IDEAS/README/AGENTS/maps and other pending files are untouched. All old506 pins remain unchanged. There was no Eye input read/hash/fit, private fixture or historical-answer content access, production packet, new physical group/horizon test, sibling dependency, game/save/login, network fetch/install, contact/external research post, unrelated-process intervention, system/power setting change or power/event-log access. Task bulk/temp/cache writes are repository-local; no helper remains running. Artifact-budget/whitespace checks and git delivery are recorded separately. The98%-plus-proven-equivalence recovery gate is unchanged; no Eye regrade/p-value, family-weight, recovery credit, SIGNAL or Tier2 promotion follows.

NEXT: Derive a feasibility-aware lower bound on finite-cap completion success, first on fresh synthetic finite carriers, to make the iid successful-packet TV bound informative without changing the sampler.
