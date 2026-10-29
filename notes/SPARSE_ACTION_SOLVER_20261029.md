# Sparse-action known-plaintext solver — October 29, 2026

**No readable text appeared. The sparse-action tiny gate FAILS.** The primary
median paired speedups are **1.574390x at N=11, 1.000000x at N=13 and
1.000000x at N=17**. No cell with baseline <=1/8 reaches sparse >=6/8. The
baseline stops at N=17; N=23 and the 29/41/59/83 scaling ladder are not run.
This closes the tested compact sparse-action CP-SAT approach under its frozen
budget. It does not exclude the cipher family or another algorithm.

This is a synthetic-only, Tier 1 feasibility benchmark. No Eye message or Eye
map is opened, hashed or fitted. No owner recovery-gate credit or Eye run is
claimed. The current encoding does **not** make eye-size m8 known-plaintext
recovery look feasible: its first m=2 size, N=17, returns no key in 32 sparse
calls. Broad family feasibility remains UNKNOWN.

Owner/orchestrator direction, lane 3, step 84. Start **2026-10-29 09:40:38 UTC**;
hard cap **10,800 measured awake seconds including delivery**. The never-sleeping
Mac charges the larger of UTC elapsed and monotonic elapsed plus the initial
charge. Before-stage and per-instance clock checks are in
[CLOCK.jsonl](../results/sparse_action_solver_20261029/CLOCK.jsonl).

The [protocol](../results/sparse_action_solver_20261029/PROTOCOL.json) was frozen
at **09:50:32.970745 UTC**, before any plant or oracle, SHA-256
**`096f9e47f286e245065460426ca270dc20afd2bbeba0b36572d206209125fcc7`**.
It commits solver, verifier and generator code hashes, exact public sources,
seed namespaces, models, gauges, doses, caps, controls and stop rules.

## Difference from earlier solver work

The overlap review reads the relevant entries in notes/IDEAS.md and the three
requested solver reports. This task does not claim that CP-SAT, card tracking,
the position gauge or sparse actions themselves are new.

| Earlier attempt | Its representation / bottleneck | Difference here |
| --- | --- | --- |
| Generic Z3 known-plaintext ladder | Full inverse permutations or symbolic cycle3 actions; 0/2 per family at 83 cards | A paired CP-SAT generic baseline against exact shared-step transposition endpoints at tiny N; no 83-card rerun |
| Cycle3 R0 | Supplied actions/readers; incomplete deck identification at 200 characters | No component supplied; quotient the full initial-deck position gauge and certify all-word equivalence rather than an exact original key |
| Cycle3 chronological / constrained-first R1 | Enumerates a whole 3-cycle at first use; rejects only reachable known prefixes; 0/2 each | Shared defect variables remain live through every repeated unknown action; no whole-action first-use enumeration |
| Marathon 6 S01–S06 | Observed-path quotient, table-based cycle CP-SAT, joins, caches, suffix menus and repeated-letter bombe | Compact sequential transposition constraints relative to a common unknown cycle, plus an explicit paired 100x/runtime gate; the earlier table CP-SAT test is acknowledged |
| Earlier near-class direct/composed/forward solvers | Single-swap action domains, chronological propagation, matching/nogoods and supplied-component rungs | Controlled tiny size ladder, no component supply, exact m-fold products and generic permutation timing controls |
| Progressive/ring coordinate/coverage/assignment solvers | Different ring or reader-attached model, coordinate/language decomposition | No language objective or ring-bank inference; this is the letter-dependent composite-action law |
| Earlier affine and XGAK constraints | Algebraic action restrictions or unrestricted letter permutations | Exact small defect supports relative to one common N-cycle; no affine or full-XGAK claim |

## Model, gauge and certification

Each body resets to the same key. Emit `D[r[a]]` before updating
`D <- D composed with U[a]`, where `U[a]=S composed with T[a]`. The common S is
one N-cycle. The distinct read bank R satisfies `S(R)` disjoint R; each T is
the product of exactly m random transpositions, repeats allowed, redrawn only
until `U[a](R)` excludes `r[a]`. This matches the m8 red-team action convention
and no-double conditioning at a reduced N/A, with a new tiny source law.

The position gauge labels each physical slot by its initial card, fixing
`D0=id`. S remains unknown. This removes the same N! position freedom as fixing
S to a canonical cycle with an unknown initial deck; it supplies no key data.
The baseline omits sparse constraints entirely and treats every U as an
arbitrary permutation. Its solutions still need an independent legal
common-cycle/transposition decomposition certificate to count.

For each card, CP-SAT tracks its inverse-action path from reset through its
last observation. An emitted card's position equals that letter's reader.
The sparse model uses one unknown Hamiltonian-cycle S, two unknown endpoints
per transposition, conditional swapped images, and reified `U[a](i)!=S(i)`
indicators whose sum is at most 2m. Exact endpoint composition enforces both
the transposition count and its parity; a support bound alone would admit
illegal permutations. The same endpoint variables constrain every repeated
occurrence. This makes a compact constraint system preferable to enumerating
all m-fold action tables, which grows rapidly even at tiny N.

Two keys are equivalent exactly when they encrypt every finite plaintext over
the fixed named alphabet identically. Starting from every pair of named
readers, close synchronized site pairs under each paired U. Every reached pair
must carry the same initial card. There are at most N squared pairs. This is
an exact finite certificate: histories act by arbitrary words of U; reversing
the application order still enumerates every word. It covers unreachable
entries correctly and does not require equality of irrelevant decompositions
into S/T. An injective reader bank gives unique plaintext under a fixed cipher
function, so the equivalence class is trivial here and every counted recovery
must decode the held-out body **exactly**, satisfying the owner's proviso.

## Frozen size and source ladder

| N | Letters A | m, round-half-up(8N/83) | Actual 2m/N | Known doses, total characters |
| --- | --- | --- | --- | --- |
| 11 | 5 | 1 | 0.181818 | 220 / 440 |
| 13 | 6 | 1 | 0.153846 | 312 / 624 |
| 17 | 7 | 2 | 0.235294 | 476 / 952 |
| 23 | 8 | 2 | 0.173913 | 736 / 1,472 |

The target ratio is 16/83=0.192771. Each packet supplies two equal-length
known reset bodies. A separate 256-character reset body is withheld completely
from the solver, including its ciphertext. These are new contiguous windows
of the nine pinned public English/Finnish books, normalized and mapped by fixed
character-index modulo A. This deliberately reduces the alphabet; mapped text
is not readable natural English or Finnish. There is no language scorer or
source lookup during solving. The book/offset and seed schedule is fixed,
with four EN/four FI per cohort and no outcome-based replacements.

All nine source hashes match the pinned red-team source manifest. The paired
and fresh schedules jointly use all nine books. Exact paths and normalized
lengths are in [SOURCE_AUDIT](../results/sparse_action_solver_20261029/SOURCE_AUDIT.json).
The manufactured opening/copy law of the full red-team packet is not reproduced;
no structural-fingerprint pass is claimed for this reduced feasibility source.

Each unknown solve has a 30-second cap including model construction, with a
cap+1-second external watchdog. Single-thread CP-SAT seed 840029 is fixed.
Only the first complete witness is selected. All outputs are sealed before
automated answer comparison. Packets and answers occupy sibling directories;
there is no OS-level blinding and no owner recovery-gate credit.

## Oracles and identification

The zero-swap N=5 hand oracle recovers an all-word-equivalent key and all 256
held-out characters. Fixing the supplied key verifies in 0.011678 solver/build
seconds, with zero branches. A pair of legal zero-swap keys agrees on the
one-character known text but differs on held-out data; the verifier rejects
their all-word equivalence and catches the held-out error.

Exhaustive enumeration finds 15,360 legal D0=id N=5/A=2/m=1 tuples. All 16
independent SAT/UNSAT packet comparisons agree with sparse CP-SAT (9 SAT,
7 UNSAT). No supplied-key, tiny oracle or zero-swap control earns main gate
credit. [ORACLES](../results/sparse_action_solver_20261029/ORACLES.json).

For the timed plants, the pre-timing audit checks every letter, observed card
coverage and the card-path entries constrained under the planted coordinates.
It separately asks generic CP-SAT for a key differing on a reader or reachable
action entry. UNSAT certifies identification in the larger generic family;
the frozen five-second cap may leave that question UNKNOWN. Coverage is only
a necessary condition and is never called a global uniqueness proof. Doses
are never increased and cases are never resampled after this audit.

All **48/48** paired packet/dose audits use every named letter, observe every
initial card label, and touch every action entry along the oracle observed-card
paths. Thus none has the explicit unused-letter/unseen-deck freedom that broke
the earlier short-crib checks. Nevertheless **48/48 global alternative-key
checks remain UNKNOWN at five seconds**. Full path coverage is conditional on
the planted coordinates and does not establish global identification. The
requested guarantee that each dose is globally identifying is therefore
**not certified** in this run. This limitation is retained even if a later
recovery passes its exact all-word comparison; no ambiguity or uniqueness
claim is inferred from a timeout.

## Main outcome

The baseline stops at N=17: all eight calls time out at both doses. N=23 is
therefore **NOT_RUN**, not an additional failure cell.

| N | Known characters | Generic successes /8 | Capped median process seconds |
| --- | --- | --- | --- |
| 11 | 220 | 8/8 | 19.519512 |
| 11 | 440, primary | 6/8 | 23.223105 |
| 13 | 312 | 6/8 | 29.060295 |
| 13 | 624, primary | 0/8 | 30.000000 |
| 17 | 476 | 0/8 | 30.000000 |
| 17 | 952, primary | 0/8 | 30.000000 |

All returned baseline witnesses so far satisfy exact known-body replay,
256/256 held-out recovery, all-word equivalence and independent legal
decomposition. Baseline failures return no key. Some generic UNKNOWN responses
report zero search branches after spending the call in model processing; this
points to permutation-element expansion/presolve as a material bottleneck.
Hard-watchdog outputs have no internal branch statistics and are not assigned
zero branches. [BASELINE](../results/sparse_action_solver_20261029/BASELINE.json).

The full paired and fresh comparison is:

| N / known dose | Baseline /8 | Sparse paired /8 | Sparse fresh /8 | Median seconds, baseline / sparse paired / sparse fresh | Median paired speedup |
| --- | --- | --- | --- | --- | --- |
| 11 / 220 | 8 | 8 | 8 | 19.519512 / 10.184320 / 5.823960 | 2.175553x |
| 11 / **440 primary** | 6 | 8 | 8 | 23.223105 / 10.219522 / 13.490582 | **1.574390x** |
| 13 / 312 | 6 | 7 | 6 | 29.060295 / 25.364508 / 27.503191 | 1.118316x |
| 13 / **624 primary** | 0 | 0 | 0 | 30 / 30 / 30 | **1.000000x** |
| 17 / 476 | 0 | 0 | 0 | 30 / 30 / 30 | 1.000000x |
| 17 / **952 primary** | 0 | 0 | 0 | 30 / 30 / 30 | **1.000000x** |

Times are end-to-end child process wall time, including interpreter startup,
imports and model construction; failures are charged exactly 30 seconds for
the comparison. The primary statistic is the median of eight matched time
ratios, not the ratio of the two medians. At N=11/440 the latter is 2.272426x;
substituting it would change the declared statistic. All individual observed
process/build/solver times, including watchdog exits, remain in the receipts.

The 100x arm needs two qualifying baseline sizes at the primary doses and
100x at both, plus the frozen fresh-cohort confirmation. It fails. The
solve-rate arm needs >=6/8 paired and fresh at a cell with baseline <=1/8;
the eligible N=13/624 and N=17 cells all return 0/8. It also fails.
[SUMMARY](../results/sparse_action_solver_20261029/SUMMARY.json),
[SPARSE](../results/sparse_action_solver_20261029/SPARSE.json).

The baseline produces **20/48** successful packet/dose calls. Sparse produces
**23/48 paired +22/48 fresh =45/96** successful calls. Every returned main
witness passes exact known replay, all 256 held-out characters, all-word
equivalence and legal decomposition. There is no wrong-witness accuracy
score hidden among the failures; failures return no complete key.

N=13 at 312 known characters is the largest tested size with >=3/4 equivalent
recovery in both sparse cohorts (7/8 and 6/8). The largest primary-dose pass
by that descriptive rate is N=11 at 440 characters. Neither fact passes the
requested comparative gate. **No scaling plants are generated, no N=83 result
is inferred, and no runtime growth fit is estimable from a scaling ladder.**
[Stage 3 stop](../results/sparse_action_solver_20261029/STAGE3.json).

The bottleneck is the inverse-card path representation with thousands of
variable permutation-element constraints. For example, the N=13/624 sparse
UNKNOWN packets have about 7,800 path variables, 8,400 total variables and
9,300 constraints, yet report zero search branches before the cap. Shared
endpoints reduce action freedom but do not remove the dense path lookups.
Longer known text increases those lookups faster than it helps this encoding.
The N=17 timeout-only results cannot diagnose a unique mathematical cause;
in particular they are not certificates of non-identification or exclusion.

## Controls and independent validation

All **64/64** frozen control calls succeed, eight keys per law/dose/mode:

| N=11 control / known dose | Generic /8 | Sparse /8 | Median seconds, generic / sparse | Median paired speedup |
| --- | --- | --- | --- | --- |
| m=0 / 220 | 8 | 8 | 13.643589 / 2.755487 | 4.980174x |
| m=0 / 440 | 8 | 8 | 26.916124 / 4.465917 | 5.680890x |
| Full mixing / 220 | 8 | 8 | 13.931570 / 13.623425 | 0.999864x |
| Full mixing / 440 | 8 | 8 | 10.840542 / 10.778761 | 1.006470x |

Full mixing means arbitrary per-letter U under this task's emit-before-update,
distinct-reader/no-double rule. It is not the historical update-before-read
full-XGAK law. The sparse mode disables its sparse constraints for the full
law and builds the same generic model; all 16 paired model-size checks match.
This is a bookkeeping/runtime sanity control, rather than independent proof
that any possible sparse solver's gains come from sparsity. The measured full
mixing difference is ordinary timing noise, with no sparse speed advantage.
[Control summary](../results/sparse_action_solver_20261029/CONTROLS_SUMMARY.json).

The explicitly **post-benchmark** supplied-key diagnostic selects the first
paired EN/FI key at each tested N, uses the larger frozen dose, and supplies
r/U/S to the unchanged sparse model under a five-second cap. All six pass:
N=11 takes 0.308738–0.319327 solver/build seconds; N=13 takes
0.534364–0.561628; N=17/m=2 takes 1.427570–1.436449. Thus the scaled m=2
model accepts its complete legal witnesses rapidly when their components are
supplied. These checks were added after the initial freeze, change no solver,
and earn zero recovery/gate credit.
[Fixed diagnostics](../results/sparse_action_solver_20261029/FIXED_DIAGNOSTICS.json).

The frozen first-four-success selection chooses four distinct N=11/220
generic recoveries. **4/4 independent physical-card re-encryptions pass**;
their held-out texts are 256/256 exact and their all-word certificates pass.
There are 65 successful main calls available, counting repeated doses/modes;
the validation selection is not changed to choose later convenient outcomes.
[VALIDATION](../results/sparse_action_solver_20261029/VALIDATION.json).

An independent inverse-card pass verifies **130 generated packets, 65 distinct
key hashes, 59,004 known characters and 33,280 held-out characters counting
dose repeats**. Every planted key is legal; every known packet has no adjacent
equal ciphertext labels. All **280 output seals** verify. The original protocol
and all three frozen implementation hashes remain unchanged.
[AUDIT](../results/sparse_action_solver_20261029/AUDIT.json).

## Checkpoints and disposition

| Checkpoint | UTC on October 29 | Charged awake seconds |
| --- | --- | --- |
| Protocol frozen | 09:50:32.971250 | 594.971 |
| Stage 0 oracles complete | 09:51:10.014405 | 632.014 |
| Baseline complete, stop N=17 | 10:17:17.560700 | 2199.561 |
| Sparse benchmark complete | 10:55:25.713122 | 4487.713 |
| Main gate evaluated FAIL | 10:56:29.686521 | 4551.687 |
| Stage 3 stopped, zero plants | 10:56:29.995311 | 4551.995 |
| Supplied-key diagnostics complete | 11:08:16.988756 | 5258.989 |
| Independent packet audit complete | 11:08:38.624930 | 5280.625 |
| Four-success validation complete | 11:08:52.945166 | 5294.945 |

The main gate was evaluated while its independent controls finished; the
controls are complete before delivery. No post-answer tuning, replacement
plant, easier dose selection or new recovery campaign follows the failure.
This is not a runnable ciphertext-only owner gate and authorizes no Eye run.

## Preservation and delivery

All task writes, temporary storage, caches and bulk arrays stay in this lane's
repository. At most one single-thread solver child runs; the controller waits,
kills only its own timed-out children, and joins every child. No installs,
downloads, network research, external posting, contact, login, game/saves,
unrelated-process intervention, settings changes or power/event-log reads.
The private fixture and historical Eye answers are never accessed.

Only new task-named scripts, this report, compact receipts and
notes/pending/step84_IDEAS_ROWS.md are delivered. Lane 1 owns shared ledgers and
research maps; no research-map build is run here. Reproduction commands are in
[REPRODUCE](../results/sparse_action_solver_20261029/REPRODUCE.md). Bulk arrays
remain ignored and hash-manifested. Shared-step key arrays in compact numerical
receipts are replaced by hashes, with complete original receipts preserved
under ignored generated/receipts; no metric or selection changes.
[Compaction](../results/sparse_action_solver_20261029/COMPACTION.json),
[bulk manifest](../results/sparse_action_solver_20261029/GENERATED_MANIFEST.json).
Historical source/result bytes are preserved. Delivery checks and Git receipts
are recorded alongside the report under the same three-hour cap.

NEXT: Audit full-size m8 identifiability with legal alternative-key witnesses on fresh synthetic known-text packets.
