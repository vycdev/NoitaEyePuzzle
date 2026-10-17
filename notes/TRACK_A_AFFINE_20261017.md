# Track A: unknown-deck affine actions

Status: pre-generation protocol, finalized October 17, 2026. No fresh gate or
actual-input run has started at this snapshot. Overall start 2026-10-17 08:53:13 UTC; hard deadline
2026-10-19 08:53:13 UTC (11:53:13 Europe/Bucharest). Final four hours are
reserved for the community draft and closure. Track B waits for Track A.

## Scope and prior work

Use the full physical-deck action from scripts/affine_gak.py, not the cubic
pointer model. For a plaintext class j, the old physical position x moves to
a_j*x+b_j over the prime field. Apply the whole permutation, then emit the
new top at position zero. The common reset is (u,v)=(1,0), with an arbitrary
unknown injective map X from 83 output labels into the field:

    r_j = -b_j/a_j; a_j != 0
    output coordinate = v + u*r_j
    v_next = output coordinate; u_next = u/a_j

Fields: 83 and 101. For 101, the 18 empty slots are the complement of the
83 used coordinates. Every recorded event must emit a used label; there are
no skipped empty emissions or hidden extra actions. State-admissible plaintext
generation is permitted in positive controls and must be disclosed.

Plaintext inventories per run: English ABCDEFGHIJKLMNOPQRSTUVWXYZ plus SPACE
(27), or Finnish ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ plus SPACE (30). Ciphertext-only
recovery initially identifies anonymous action classes, not human letter names.
A readable letter assignment must be verified separately rather than invented.

Initial candidate framing: c0 is external metadata, c1 is the first text/action
event, all 15 header positions are processed, one common unknown deck resets
before each message, forward reading. Other marker/reset/direction framings
must be declared before their own gate/release; no unreported framing changes.

Existing affine controls supply either coordinates and plaintext or a special
translation orbit. They do not pass the requested generic unknown-key gate.
The cubic graph solver's bookkeeping/caps/isolation can be reused; its fixed
83-vertex host, degree bounds, sign gauge and unordered-edge withholding cannot.
The full affine state includes hidden scale u, so an edge between two labels
has no stationary pointer-host meaning.

Prior shared-prefix scope review:
results/affine_shared_prefix_scope_review_v1/SCOPE_REVIEW.md. Its fixed-point
lemma is universal, but the exclusion assumes independently established equal
plaintext actions. Shared ciphertext alone does not supply that assumption.
No conditional old result is promoted into an unconditional exclusion here.

## Exact finite constraint formulation

For a stream let Y_t=X[c_t], D_0=Y_0, and D_t=Y_t-Y_(t-1) for t>=1.
Latent action class P_t is unknown, not a supplied crib. Exact constraints are:

    Y_0 = r[P_0]
    D_1 * a[P_0] = r[P_1]
    D_t * a[P_(t-1)] * r[P_(t-1)] = D_(t-1) * r[P_t], t>=2

All arithmetic is modulo q. X is injective; multipliers are nonzero. These
equations eliminate u without assuming that the previous output determines it.
All accepted keys must pass independent full materialized-deck replay.

The broad encoder family permits zero/colliding selectors and at most K
distinct (a,r) action pairs. The existing one-symbol decoder restricts them
to distinct nonzero r. Report which scope is encoded; a negative for the
restricted decoder is not automatically a negative for every affine encoder.
No zero-selector or duplicate-selector restriction is silently inherited.

Only scaling X and r is automatically a coordinate gauge with physical reset
and read position fixed at zero. Translation is not silently gauged away.
A possible normalization uses the first nonzero observed difference as one;
anonymous action names may use order of first occurrence. Complete key
comparison must apply exactly the same normalization to plants and solutions.
Missing coordinates/actions remain unidentifiable, not filled arbitrarily.

## Capability gate and actual release, still pending

Public development tests use only newly constructed toy/synthetic examples.
They may check the encoding against exhaustive small fields, known-key full
deck replay, collision/zero-selector cases, arithmetic widths, gauges, cap and
underidentifiability handling. They earn no fresh recovery credit.

Before fresh keys: finalize and commit the exact solver, dependency/source
hashes, budgets, packet constructor, split, verdict rules and equivalences.
Generate four fresh unknown keys afterward. The solver receives ciphertext
and declared framing only, with the same kind of information available for
actual recovery. No oracle coordinates, plaintext or privileged full orbit.
Keep answers outside a sparse solver worktree, export only named inputs,
and seal all four first-key outputs before evaluation. At least three of four
must recover the complete planted key under the declared equivalence and pass
withheld-transition predictions. Caps count failures; no post-answer tuning.

Withhold ordered suffixes or complete streams, not unordered label edges.
For unlabelled actual text, a key predicts a set of possible next labels;
membership is distinct from an exact prediction given a known plaintext action.
Report both appropriately. The exact split and budgets below become frozen
when FREEZE.json and its pinned sources are committed. This protocol then
stays unchanged; subsequent outcomes belong in new receipts and the ledger.

Only after PASS: one actual run and matched structure-null runs under the
same solver and caps. A label permutation alone is not a meaningful null for
an arbitrary unknown coordinate map. All nine messages are historically
exposed; this is no fresh ninth-message holdout. A full fit needs immediate
decoding, semantic letter assignment, readable inspection and re-encryption.
No fit is a solution without substantive verified plaintext. UNSAT/exhaustion
must refer to the exact full encoded family; cap is UNKNOWN. No actual packet
is authorized for this preflight before its gate passes.

## Ownership and input allowlist

Root is the sole main-checkout writer: this note, scripts/affine_deck_csp.py,
scripts/affine_deck_public.py, scripts/affine_deck_benchmark.py,
scripts/affine_deck_csp_log.py,
scripts/affine_deck_actual.py, scripts/affine_deck_actual_public.py,
scripts/affine_deck_gate.py, scripts/affine_deck_gate_public.py and
results/affine_track_a_20261017/. Read-only helpers own NONE. Initial inputs:
AGENTS.md, SOLVE_GOAL, IDEAS, research-map; scripts/affine_gak.py and the four
cubic solver/study sources; AFFINE_GAK/AFFINE_COORDINATES/AFFINE_ALGEBRA/
AFFINE_MOD101_STATES/CUBIC_GRAPH_PREDICTION_STUDY notes; the exact shared-prefix
scope review above. Static reading only; do not execute their workflow mains.
The cubic study source supplies public lengths [98,102,117,101,136,123,118,119,113].

No canonical Eye input, raw/source corpus, generated historical output, old
truth or private fixture is released. No broad scratch/results/raw/truth
search, run_all, lore-key menu, Steam login, game execution or external post.
Public solver dependency retrieval is preparation only, pinned by URL/size/
SHA256 in a compact receipt; binaries/packages remain ignored generated bulk.
No fresh synthetic answers are read before all relevant outputs are sealed.
Record the exact sparse-worktree/input export and evaluator paths before use.

## Development record and prospective freeze settings

The initial field-product worker passes 36 public checks, including 32 selected
q3 packets compared with exhaustive coordinate/action-bank enumeration. This
exhausts each selected packet's bank, not all possible packets. Zero/colliding
selectors and a first zero-selector multiplier are checked. A second exact
encoding takes fixed finite-field logs of coordinate differences, using only
addition modulo 82/100. It passes the same 36 checks. Both also pass a positive
83-of-101 nonconsecutive-slot control and a forbidden-empty-output negative.

Both recover the exact public q7/two-action key; their public q11/q17/q83/q101
recovery benchmarks cap at 15 seconds. These are development results with
public keys, no held-transition validation and zero fresh-gate credit. The
first inverse-log-lookup prototype timed out even on a pinned hole control;
that failed source and the original benchmark are retained in Git history
through SOURCE_HISTORY.json. No result or source bytes were silently replaced.
The single model reviewer accepted both exact formulations, with two gaps
(hole coverage and an external wall cap) corrected before fresh freezing.

Prospective fresh gate: H01..H04 are q83/EN27, q83/FI30, q101/EN27, q101/FI30.
Each uses the nine public lengths above, common first2, five15-symbol header
groups, and exactly24/20 shared openings in the two three-message groups.
Uniform independent actions/unknown coordinate maps are generated only after
freeze commit; no privileged translation orbit, supplied map or plaintext.
The worker sees nine prefixes floor(4*length/5); complete ordered suffixes stay
outside its worktree. All four first outputs are sealed before answer grading.
Compare scaling by first observed difference plus training-first-occurrence
action renaming. Unseen parameters/caps/crashes are failures, not resampled.

One selected worker: affine_deck_csp_log.py with its owned base module and
pinned Z3 dependency. Per case: check timeout850000ms, external wall900s,
seed1701. Clamp wall to remaining overall window minus safety overhead; a
deadline cut is UNKNOWN/failure, not an exclusion. The gate demands at least
three exact complete keys, exact anonymous plaintexts and every withheld
transition prediction in those cases. It supplies no arbitrary human A-Z names.

If and only if that gate passes, scripts/affine_deck_actual.py releases one
frozen two-field batch: K=30 broad encoder for q83/q101, each with four matched
nulls, covering at-most30 actions (and hence both allowed alphabet capacities
for UNSAT). Fixed null seeds170830..170833 preserve the nine lengths, common2,
five header groups,24/20 openings and no adjacent repeats. Pure label shuffles
are invariant under unknown X and are not used as nulls. Nulls run first and
the actual corpus last within each field; seal all five before field evaluation
so an actual fit can be decoded/read promptly without waiting for the other
field. No solver/settings changes between the fields or after gate answers.

Only conditional actual source: data/derived/messages.json,834847 bytes,
SHA256 b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
No source text/CSV/crib is released by that check. Actual meanings are unknown;
prediction is membership in the candidate's possible next-label set, with set
sizes reported. For colliding selectors use all possible hidden scale states,
not a falsely unique next letter. Preserve unused/masked parameters. A concrete
full observed encoding may use only active known actions without completing
unused ones; all witness paths require full materialized-deck re-encryption.
Anonymous action streams remain substitution symbols pending a readable,
verified semantic assignment. Neither SAT nor the planted gate is a solution.

Temporary implementation delegation before any fresh fixture exists:
calibration_builder owns only gate_development.py in
C:/Users/Vycto/.codex/worktrees/affine-deck-track-a/NoitaEyePuzzle.
That checkout was reduced to .git and AGENTS.md before delegation. Its exact
read allowlist is the current model note and four owned affine worker/public/
benchmark sources in the main checkout; no generated/data/results/answers.
It must return code without generating a fresh suite or running recovery.
Root integrates/reviews that source into scripts/affine_deck_gate.py, then
removes the temporary development file before exporting only frozen worker
code, pinned dependencies and training packets. No implementation agent remains
active in the worker checkout when fresh keys are generated.

## Frozen execution locations and commands

Sparse solver checkout:
C:/Users/Vycto/.codex/worktrees/affine-deck-track-a/NoitaEyePuzzle.
Private evaluator directory (outside both main and solver checkouts):
C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle-affine-evaluator-20261017.
Only the worker, its base module, pinned dependency files and nine training
prefixes per case enter the solver checkout. The seed and complete plants
stay in the evaluator directory. This is an input-export boundary, not an
operating-system permission sandbox, and is not described as stronger isolation.

From the main checkout, in order:

    python scripts/affine_deck_gate.py prepare
    python scripts/affine_deck_gate.py freeze
    # Commit preparation, freeze, and every pinned source before proceeding.
    python scripts/affine_deck_gate.py generate
    python scripts/affine_deck_gate.py run
    python scripts/affine_deck_gate.py evaluate

Generate and run exactly once. A process handle may be monitored across
continuations; an interrupted attempt is not silently restarted. The controller
seals all four outputs before grading private answers. Public controls do not
count as any of these four recoveries. A failed gate ends this campaign without
Eye input and without an affine-family exclusion. A passing gate only releases
the declared actual/null batch; it does not itself establish plaintext.
