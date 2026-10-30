# Sparse cycle3 trajectory factorization — step 485

The single proved support-selector encoding preserves the full physical-key
fibre and improves measured total cost on this fresh eight-pair N20 known-text
cohort: **42.440811s versus 79.660048s**, with **27.676885% fewer clauses** and
**6.000340% more variables** in aggregate. Both arms solve all eight cases;
all sixteen complete keys and full auxiliary certificates pass independent
physical replay and empty reconstruction. No unknown readable text appeared.
This is a synthetic representation/runtime result, with no Eye input or fit,
recovery-gate credit, recovered-bit credit or family-exclusion inference.

## One circuit selected by proof

The [pre-packet design](../results/cycle3_sparse_trajectory_factorization_20261030/DESIGN.md)
was written before any task-owned packet. Readers remain r_a=2a; emit D[r_a],
then D_new[p]=D_old[(T_a(p)+1) mod N]. The inverse face transport is
F_a(x)=T_a^-1((x-1) mod N). All bodies reset to one common deck. Each complete
T_a is identity or an oriented three-cycle and obeys the universal inequality
(T_a(r_b)+1) mod N != r_a for every a,b.

The variant retains every baseline 274 exactly-one constraint, including map
rows and all represented trajectory rows, every complete action choice and
action-to-map implication, the complete reset-deck permutation and observation
units. It replaces only N² forward trajectory implications per row. Neither
469's auxiliary deletion nor 452's absent-face symmetry is included. The owned
[baseline copy](../results/cycle3_sparse_trajectory_factorization_20261030/baseline_274.py)
is byte-identical to the completed 469 baseline. Historical 469/452 inputs,
sources and receipts are preserved; no historical answer or generated packet
was used. No ongoing 473/308/476/477–489 product or sibling clone was an input.

Three exactly-one selectors name U,V,W, or all select an inactive sentinel for
identity. For a cycle, u=min(support), v=T(u), w=T(v), giving U→V→W→U. Each
complete action choice forces all three selector values. Complete-action and
selector exclusivity prevents a mixture of supports or orientations, including
on unused actions. For each face row, the default shift applies outside the
support. Three iff hit bits detect whether x−1 equals U,V,W; the exceptions
send the face respectively to W,U,V. This costs **10N+3 clauses and three hit
variables per trajectory row**, plus fixed selector/complete-action links.
At N20 the fanout is 203 clauses instead of 400; fixed costs and retained
baseline maps are included in all formula counts.

Soundness follows by induction from the full reset permutation: the selected
complete action fixes selectors, maps and each physical next position; row
exactly-one and observation units force the supplied emissions. Completeness
holds for every legal physical solution, including nonplanted alternatives:
assign its full deck/actions, one-hot physical map/trajectory rows, canonical
support selectors and physical hit bits, then extend each sequential counter
by its prefix-OR chain. All clauses hold. Unused cards/actions remain complete;
the verifier executes all physical updates, including the update after the
last observation and suffixes beyond any face's represented trajectory. This
is an encoding-size change, with no physical symmetry or entropy reduction.
The full clause-level proof and auxiliary extensions are in DESIGN.md.

## Correctness barrier, preparation and freeze

The independent scatter/gather oracle enumerates **600 legal N4/A2 keys** for
bodies [0,1] and [1,0]. Both encodings have exactly the oracle's full projected
key set on **all 256 four-observation packets**: 108 nonempty fibres, 148 empty.
Each arm enumerates 600 complete projected keys in total. Blocking clauses
block the complete deck/actions, never an auxiliary assignment. All 600 legal
keys per arm also pass supplied-key tests, covering nonplanted alternatives.
[BARRIER.json](../results/cycle3_sparse_trajectory_factorization_20261030/BARRIER.json).

Preparation additionally exhausts **586 local action/site transport and hit-bit
truth-table rows**, N5/N6 noncommuting/noninvolutory cycles, repeated observations,
resets, unused cards/actions, post-observation suffixes, four larger supplied
nonplanted alternative-key controls, and an unused-component fibre of 150 keys.
A deliberately added free auxiliary has two assignments but one complete key.
The actual serialized solve/extract/full-Boolean-audit/comparator/report and
empty reconstruction routes reject malformed actions, wrong orientation,
missing positive/negative clauses, wrong selectors/hits/maps/trajectories,
rehashed invalid outputs/counts/CNFs/prose, missing/duplicate/truncated records
and invalid statuses. Real cap controls return UNKNOWN. The empty-fibre route
is independently certified by exhaustion of all 600 keys; larger UNSAT results
would remain uncertified. Missing negative hit clauses can be redundant under
the retained exactly-one constraints; canonical CNF reconstruction detects
their omission without claiming a new physical-key counterexample.
[PREPARATION.json](../results/cycle3_sparse_trajectory_factorization_20261030/PREPARATION.json).

One preparation fixture initially tried to pin an inverse action that violated
the universal reader bank. Before freeze it was repaired to generate ciphertext
under the wrong orientation and test the original legal key against that
packet. Both arms reject it. The first attempt remains ignored and recorded in
[PREPARATION_DEFECTS.json](../results/cycle3_sparse_trajectory_factorization_20261030/PREPARATION_DEFECTS.json).
No scientific formula was repaired after freeze.

The [protocol](../results/cycle3_sparse_trajectory_factorization_20261030/PROTOCOL.json)
froze at **04:47:45 UTC**, before excluded pilot generation. It pins the source
files and instrumented formula sources, unchanged 274 generator, solver and
settings: N20/A6, bodies 40/48/56, original fixed shared-eight/eight pattern and
uniform suffix law, CaDiCaL195 through PySAT 1.9.dev17, seed 485, first complete
witness, one scientific worker/numerical thread, serial alternating arm order,
and **300s whole-arm caps**. No N20 face-symmetry add-on, menu, portfolio,
heuristic tuning, N11 discovery, N83 expansion or language prior was used.

Whole-arm time includes packet read, build, DIMACS write, solver load/search,
extraction, complete Boolean certificate and physical/semantic auxiliary audit,
CNF hashing and child-return overhead. Output persistence is measured separately.
Free workers read only their packet; planted complete keys live under a separate
evaluator directory. This is dataflow separation, not technical blindness of
the executor, which retains filesystem access. Main keys were opened for
comparison only after all outputs were sealed and independently audited.

## Pilot decision and all eight main pairs

Pilots 485000000–003 are respectively free N8, supplied N20 and two free N20
packets; they are disjoint from preparation and main. All eight pilot witnesses
and certificates pass, and both arms solve both free N20 cases. Changed CNFs
save **26.681221% of summed pilot clauses** (3,522,886→2,582,937); N8 grows as
forecast by the proof. All N20 pairs individually save at least 5% clauses.
Pilot whole totals are **25.051180s baseline / 14.467904s variant**, also passing
the independent ≥10% timing gate. The pre-pilot design and executable gate use
summed four-pair counts plus each N20 pair for size; the protocol's inherited
short description says “per pair” without this qualification. Its pinned source
and DESIGN.md are explicit, and the timing gate passes independently.

The decision is **PASS**, not PILOT_STOP. At decision time 569.494897s had elapsed.
The conservative finish forecast was **6,848.118183s**, including sixteen 300s
caps, twice the full-route forecast,60.273475s reconstruction allowance and
1,200s delivery reserve, below 14,400s. [PILOT.json](../results/cycle3_sparse_trajectory_factorization_20261030/PILOT.json).

All eight fresh packets 485100000–007 were sealed before the first main search.
All sixteen outputs were sealed at **04:51:37 UTC** before answer comparison.
Both arms return eight valid SAT witnesses, zero UNKNOWN/interrupted/uncertified
UNSAT outputs, and eight exact planted-key matches. Matches do not establish
uniqueness. Independent checks cover 2,304 emissions and decoded tokens and 576
universal reader inequalities, with zero residuals. Every formula pair is
active and its serialized CNFs differ. [Input seal](../results/cycle3_sparse_trajectory_factorization_20261030/MAIN_INPUT_SEAL.json),
[output seal](../results/cycle3_sparse_trajectory_factorization_20261030/OUTPUT_SEAL.json),
[physical/certificate audit](../results/cycle3_sparse_trajectory_factorization_20261030/AUDIT.json).

The numerical block below is regenerated exactly from immutable raw receipts.
B/V above 1 favors the variant. Every case enters the primary capped total;
any unsuccessful arm is charged 300s. Solved-pair geometric mean is secondary.

<!-- BEGIN VERIFIED NUMERICAL REPORT -->
| Seed | Baseline status / total s | Variant status / total s | B/V capped | Variables saved | Clauses saved |
| --- | --- | --- | ---: | ---: | ---: |
| 485100000 | SAT / 7.229 | SAT / 8.781 | 0.823248 | -5.963% | 27.316% |
| 485100001 | SAT / 1.783 | SAT / 3.028 | 0.589029 | -6.063% | 28.278% |
| 485100002 | SAT / 12.190 | SAT / 3.405 | 3.580091 | -5.964% | 27.329% |
| 485100003 | SAT / 24.922 | SAT / 10.859 | 2.295084 | -6.079% | 28.433% |
| 485100004 | SAT / 1.383 | SAT / 1.881 | 0.735119 | -5.929% | 26.987% |
| 485100005 | SAT / 10.328 | SAT / 4.992 | 2.068847 | -5.927% | 26.967% |
| 485100006 | SAT / 5.823 | SAT / 5.435 | 1.071360 | -6.052% | 28.173% |
| 485100007 | SAT / 16.001 | SAT / 4.059 | 3.942022 | -6.011% | 27.775% |

Physical solves: baseline 8/8, variant 8/8; both 8/8. Active reduction 8/8. All-case capped B/V 1.876968.
Total measured end-to-end: baseline 79.660048 s; variant 42.440811 s. Solved-pair geometric mean B/V 1.4997280794272898 over 8/8 pairs.
Exact planted keys: baseline 8/8; variant 8/8.

| Seed | Arm | Build s | Write s | Load s | Search s | Audit s | Variables | Clauses | Conflicts | Decisions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 485100000 | baseline | 0.372239 | 0.248436 | 0.150562 | 6.150995 | 0.230629 | 99263 | 1098359 | 58433 | 477156 |
| 485100000 | variant | 0.277756 | 0.180154 | 0.113788 | 7.986940 | 0.179727 | 105182 | 798334 | 107688 | 511023 |
| 485100001 | baseline | 0.342621 | 0.272089 | 0.161492 | 0.666333 | 0.250507 | 105347 | 1169651 | 4367 | 30541 |
| 485100001 | variant | 0.289669 | 0.192832 | 0.118790 | 2.195503 | 0.187959 | 111734 | 838894 | 29744 | 157331 |
| 485100002 | baseline | 0.330944 | 0.251614 | 0.151434 | 11.175040 | 0.228361 | 99341 | 1099273 | 86772 | 642672 |
| 485100002 | variant | 0.294937 | 0.175824 | 0.111452 | 2.605694 | 0.176659 | 105266 | 798854 | 37281 | 227557 |
| 485100003 | baseline | 0.373915 | 0.265639 | 0.162958 | 23.816446 | 0.247701 | 106400 | 1181990 | 224803 | 1694860 |
| 485100003 | variant | 0.284925 | 0.189255 | 0.117916 | 10.037584 | 0.186358 | 112868 | 845914 | 114147 | 881944 |
| 485100004 | baseline | 0.327927 | 0.242772 | 0.147623 | 0.393186 | 0.224818 | 97352 | 1075966 | 5393 | 23754 |
| 485100004 | variant | 0.275234 | 0.173467 | 0.109989 | 1.110396 | 0.173245 | 103124 | 785594 | 14327 | 56891 |
| 485100005 | baseline | 0.326270 | 0.237346 | 0.146101 | 9.340586 | 0.229120 | 97235 | 1074595 | 80544 | 563077 |
| 485100005 | variant | 0.274929 | 0.170269 | 0.109009 | 4.223485 | 0.174246 | 102998 | 784814 | 56182 | 321087 |
| 485100006 | baseline | 0.367602 | 0.256919 | 0.158437 | 4.740305 | 0.247809 | 104645 | 1161425 | 45575 | 321754 |
| 485100006 | variant | 0.280370 | 0.184756 | 0.116886 | 4.625800 | 0.185836 | 110978 | 834214 | 56337 | 340431 |
| 485100007 | baseline | 0.331880 | 0.253164 | 0.155069 | 14.941243 | 0.267115 | 102071 | 1131263 | 112261 | 1070200 |
| 485100007 | variant | 0.280403 | 0.180557 | 0.114349 | 3.261863 | 0.180566 | 108206 | 817054 | 45389 | 267745 |
<!-- END VERIFIED NUMERICAL REPORT -->

Aggregate clauses are **8,992,522→6,503,672**, saving **2,488,850**. Aggregate
variables are **811,654→860,356**, adding **48,702**. The measured whole-time
reduction is 46.7226%; the variant is faster on five pairs and slower on three.
There was no post-result subset choice. Eight planted cases on a shared machine
support this finite comparison, not a population runtime law or a guarantee
that fewer clauses solve faster. Historical 469 timings use other seeds and
bookkeeping and are not a cross-run speed comparator. Full phase times,
extraction, persistence, variables/clauses and all conflicts, decisions,
propagations and restarts are in [ALL_METRICS.md](../results/cycle3_sparse_trajectory_factorization_20261030/ALL_METRICS.md)
and [PAIRED.json](../results/cycle3_sparse_trajectory_factorization_20261030/PAIRED.json).

## Deterministic reconstruction and delivery

The first empty reconstruction regenerated all eight packets and sixteen CNFs,
verified their hashes and every sealed complete-key/full-auxiliary witness,
and reproduced the numerical table and prose without SAT timing reruns.
[REBUILD.json](../results/cycle3_sparse_trajectory_factorization_20261030/REBUILD.json).
The separate delivery verifier independently counts legal actions and derives
closed variable/clause formulas, parses every raw DIMACS literal/line count,
tests full signed assignments against the serialized clauses, and independently
reduces numerical totals/statuses. Its report verifies this note's numerical
block and detects rehashed prose faults.
[COMPLETION_AUDIT.json](../results/cycle3_sparse_trajectory_factorization_20261030/COMPLETION_AUDIT.json)
records the final note check; the separate receipt-based reconstruction is in
[DELIVERY_REBUILD.json](../results/cycle3_sparse_trajectory_factorization_20261030/DELIVERY_REBUILD.json).

Compact immutable [TIMING_RECEIPTS.json](../results/cycle3_sparse_trajectory_factorization_20261030/TIMING_RECEIPTS.json)
retains all timing/counter metadata and complete witness keys. Full auxiliary
tables and Boolean certificates can be regenerated from those keys by physical
extension plus binary closure of the sequential counters. Every regenerated
assignment and complete serialized output matches its original seal exactly.
This lets the committed compact sources reconstruct all ignored scientific
outputs without solving again. [REPRODUCE.md](../results/cycle3_sparse_trajectory_factorization_20261030/REPRODUCE.md)
gives exact commands; [GENERATED_MANIFEST.json](../results/cycle3_sparse_trajectory_factorization_20261030/GENERATED_MANIFEST.json)
records ignored bulk hashes/sizes. Delivery checks and commit/push are separate
receipts; deterministic reconstruction never replaces original timings.

UTC start was **2026-10-30 04:39:39**, with 14,400s measured-awake cap and 1,200s
delivery reserve. The specified Mac never sleeps, so UTC elapsed conservatively
tracks overall awake time and each arm uses monotonic time.
[CLOCK.jsonl](../results/cycle3_sparse_trajectory_factorization_20261030/CLOCK.jsonl)
records checks before stages and checkpoints after them. The sandbox declined
lowering this process's own priority; all scientific work remained serial.
No helpers remain running at delivery. No Eye/raw/private-fixture/historical
answer read/hash/search, game/Steam/login, download/install, contact/external
post, unrelated-process intervention, system/power setting or event-log access
occurred. All writes are owned task outputs and repository-local ignored bulk.
No shared ledger, map, README, AGENTS or shared script was edited. No (Sol)
queue item was started. There is no external blocker or omitted main stage.

NEXT: Independently audit the sparse circuit's complete-key projection proof and sealed N20 certificates.
