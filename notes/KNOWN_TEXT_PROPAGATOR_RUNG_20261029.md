# Known-text deck propagator rung, version 2 — October 29, 2026

**No readable text was recovered. The binding development rung FAILS: 0/4
complete legal training fits at 2,700 seconds each.** All four results are
UNKNOWN, not UNSAT. The fresh rung, held-out scoring, its two nulls and the m16
scaling probe are NOT_RUN under the task's stop-on-failure rule. Supplied
natural-language plaintext is not recovered text. This synthetic-only Tier 1
study earns zero owner recovery-gate credit and provides no cipher SIGNAL.

Start **2026-10-29T16:41:22Z**, hard cap 12,600 seconds including delivery;
the owner-declared never-sleeping Mac charges UTC elapsed. One serial C++ worker,
one thread. macOS rejected `nice -n 10` with `setpriority: Operation not permitted`;
below-normal priority is therefore unconfirmed. No setting change was attempted.

The [design and soundness argument](../results/known_text_propagator_rung_20261029/DESIGN.md)
were written before implementation. The development settings and exact packet
hashes were frozen at **16:50:38.795844Z**, before the batch. The four inputs are
step 123 pilot_0 through pilot_3, with their original complete three bodies,
317 raw known plaintext/ciphertext characters per case. Historical generating
keys and evaluator answers are not opened by this task. The inputs are exposed
development data, not fresh blinded plants.

The solver gauges D0 to identity, retaining unknown readers, S and every action.
It represents S, U and T as partial permutations with U=S composed T, tracks
observed cards through a shared plaintext-prefix trie in both directions, and
enforces partial inverse-deck injection. Exact-m products use minimum
transposition distance at most m with matching parity, permitting repeated
transpositions. Uniform packets also require one N-cycle S and an independent
reader bank. Universal no-double legality is enforced for every letter pair.
DFS selects a smallest-domain key factor, learns infeasible decision conjunctions,
and retains those nogoods through deterministic bounded restarts. No language
score, corpus search, approximate return objective or planted initialization is used.

The earlier generic SMT model, sparse CP-SAT study and single-swap propagators
are acknowledged in the overlap review. This task tests a new task-local
finite-domain implementation at full size, rather than claiming the gauge,
card paths, distance identity or differential law themselves as new findings.
The step 184 census held S/readers and almost all factors fixed; this search
does not receive those components.

The tiny completeness gate **passes 10/10 fixtures**: exact sets of all consistent
gauge tuples match independent complete-key physical enumeration at N5/A2/m1,
N7/A2/m1, N9/A1/m1, plus N5/A2/m0 and m2, each with a corrupted-observation
companion. These compare **40,264,800 legal gauge-key evaluations**, with repeated
priors counted once per fixture; they are not that many distinct full-size keys.
Positive fixture solution counts are **1, 2, 8, 1, 4**; all five corruptions have
zero solutions. Every returned key replays independently. These small alphabets
make exhaustive enumeration affordable and do not establish full-size power.

An additional 16 first-witness controls exercise 21 actual restarts and retained
nogoods, with all SAT/UNSAT outcomes correct and every SAT witness independently
replayed. Another 32 tiny supplied-text fits give 1,152 comparisons of explicit
physical paired decks with the step 104 differential recursion, all exact.
The differential law is a redundant consistency invariant of the partial-deck
model, not an approximate pruning objective. Compact receipts are
[TINY.json](../results/known_text_propagator_rung_20261029/TINY.json) and
[CONTROLS.json](../results/known_text_propagator_rung_20261029/CONTROLS.json).

## Binding full-size development results

The frozen batch uses **2,700 seconds per case**, including construction, with
a 5-second own-child output watchdog. Passing requires at least 3/4 complete
legal exact training fits. Every output was sealed before evaluation; all four
contain zero candidate keys. Search ended **2026-10-29T19:50:38.860856Z**, at
**11,356.861 charged seconds**, leaving 1,243.139 seconds for delivery. All four
complete three-body cases were run once with identical frozen code/settings.

| Case / language | Process seconds | DFS nodes | Failed nodes | Maximum depth | Most visited depth bin | Exact training fits |
|---|---:|---:|---:|---:|---|---:|
| pilot_0 / EN | 2700.005 | 36,531,685 | 31,604,794 | 1,259 | 900–924 | 0 |
| pilot_1 / FI | 2700.005 | 18,669,029 | 17,755,733 | 794 | 700–724 | 0 |
| pilot_2 / EN | 2700.005 | 22,564,408 | 21,246,783 | 1,494 | 825–849 | 0 |
| pilot_3 / FI | 2700.005 | 21,540,154 | 20,383,267 | 1,162 | 925–949 | 0 |

Total: **99,305,276 nodes, 90,990,577 failed nodes, zero complete-key leaves**.
The few milliseconds above the nominal cap are process/output overhead; all
internal solver times reach the frozen 2700-second cap. Depth histograms count
visited nodes, including subsequently pruned nodes, in width25 bins. They sum
exactly to each node count. This is not a matched speedup claim against the
older 1200-second SMT run; solver nodes and SMT conflicts are different units.

## Measured search stall and reason

The search stalls while completing relative letter actions around an unknown
common shuffle. **7,982,245 of 8,314,699 branch decisions (96.00%) select U
images**; reader/S decisions account for the rest, and no T entry is selected
directly. T domains are constrained through S/U composition and distance.
At root only one reader is singleton; no S, U or T image is singleton.
The best branches fix 2504/4592, 1551/5093, 3106/4592 and 2545/5093 key
variables respectively. These are arbitrary branch assignments, not correct-key
coverage or partial recovery accuracy.

| Case | Injection rejects | Element/card-path rejects | Exact-m distance rejects | S-cycle rejects |
|---|---:|---:|---:|---:|
| pilot_0 | 185,626 | 5,967,717 | 25,447,324 | 4,127 |
| pilot_1 | 35,139 | 2,639,188 | 15,079,339 | 2,067 |
| pilot_2 | 6,246 | 15,929,737 | 5,308,143 | 2,657 |
| pilot_3 | 20,634 | 6,060,669 | 14,299,592 | 2,372 |

Thus the exact-m distance class immediately rejects most failed nodes in three
cases; element/card-path consistency dominates the other. In aggregate these
classes reject **60,134,398** and **30,597,311** nodes. Propagation effects flow
between constraints: these are immediate rejection counters, not a causal
ablation identifying S versus readers versus action inference as the sole cause.
Construction has completed and the solver is traversing the partial-permutation
search, rather than spending the cap in encoding.

The four cases retain **2,086 / 2,773 / 2,439 / 2,398** full-prefix nogoods,
using nearly the entire two-million-literal allowance in each case. There are
**zero recorded nogood unit prunes or clause conflicts**, despite 1117/572/691/660
restarts. The long decision-prefix cache supplied no observed pruning benefit
under these settings. This is a concrete limitation of version2's learning and
branching, not evidence that the known-text model has no key. Every case is a
synthetic plant with a generating witness; capped recovery failure remains
UNKNOWN for family exclusion. No code, cap, source or input was retuned mid-batch.

See [DEVELOPMENT.json](../results/known_text_propagator_rung_20261029/DEVELOPMENT.json),
[SEARCH_STALL.json](../results/known_text_propagator_rung_20261029/SEARCH_STALL.json)
and [output seals](../results/known_text_propagator_rung_20261029/OUTPUT_SEALS.jsonl).

## Gated stages and final validation

The development threshold failed. **Fresh rung: 0/4 attempted, zero fresh plants
generated. Held-out accuracy: unmeasured. Fresh nulls: 0/2 attempted, outcomes
unmeasured. m16 development probe: NOT_RUN_STOP_ON_FAILURE.** No fresh protocol
or owner recovery-gate pass is claimed. The 187000000 fresh namespace is unused.
The owner's 98%-plus-proven-equivalence rule remains unchanged. For this
known-plaintext ciphertext-prediction contract, all-word paired-site equivalence
would imply identical predictions; a nonexact prediction cannot earn that
certificate merely by belonging to the training-fit set.

After all four primary outputs were sealed, full-size supplied-key controls
check the implementation's 83-site behavior: **3/3 valid nine-body m8 keys**
pass in **0.02436–0.06010 seconds**, covering **3,081 characters**. Two use the
uniform cycle/independent-bank law at A27/A30; one uses arbitrary-S TC support
at A30. These use new random-token supplied-key fixtures, not the historical
development generating keys or the fresh source cohort. Three last-character
corruptions are rejected by element propagation. Three parity-invalid actions
with their own correctly generated ciphertext are rejected by the exact-m
distance constraint while all components, including S, are fixed. These are
fixed-component contradictions, not universal unknown-key UNSAT claims.
One positive control includes minimum distance6 at declared m8, checking legal
padding by repeated transpositions. Three nonidentity-deck gauge conjugations
pass exact paired-site BFS, each visiting83 synchronized pairs. None is recovery.

An additional **6/6 arbitrary-S tiny all-key comparisons** pass after sealing,
extending validation to the broader TC legal support. Their complete per-fixture
priors are 82,800 (N5/A2), 46,216,800 (N7/A2), and 104,509,440 (N9/A1), each
also checked with its corrupted companion. Positive solution counts are2/3/36;
all corruptions have zero solutions. These are post-seal audits, not the
pre-batch ten-fixture capability gate, and do not regrade the failed rung.

All frozen source pins, the protocol seal, four packet pins, four output seals
and depth histogram sums verify. Final validation checkpoint is
**19:51:59.896714Z**, **11,437.897 charged seconds**. The production source is
unchanged; the separate diagnostic wrapper accepts fully supplied validation
keys and is never used by primary search. [VALIDATION.json](../results/known_text_propagator_rung_20261029/VALIDATION.json)
contains exact controls, times and counts. Validation is independently written
code/physical replay, not a separate human or agent review.

Owned writes are this report, the task's result directory and
notes/pending/step187_IDEAS_ROWS.md. Shared ledgers/maps/rules and every historical
source/receipt remain unchanged. All bulk, temporary and cache paths are under
the task's ignored generated directory. No private fixture, historical answer,
game, save, login, external post/contact, package installation, other-process
intervention, power setting or power/event log is involved.

The task finished its numerical work with no helper left running. Exact UTC
checks/checkpoints are in CLOCK.jsonl and the tool-observed preimplementation
readings in PREIMPLEMENTATION_CLOCKS.json. ENVIRONMENT.json records the compiler,
Python, original repository revision and priority limitation. Ignored bulk is
authenticated in GENERATED_MANIFEST.json; reproduction is in REPRODUCE.md.
Delivery runs the staged artifact-budget and whitespace checks, commits only
owned files, and pushes origin main. No shared research-map build is run.

NEXT: Test the same m8 propagator on the four development packets with S and readers supplied.
