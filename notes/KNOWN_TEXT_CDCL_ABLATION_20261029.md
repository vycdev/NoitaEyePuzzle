# Known-text component ablation and CDCL — October 29, 2026

No readable text was recovered. **ACTIONS-HARD** is the component-ablation outcome.
CDCL development returns **0/4** complete legal exact training fits.
The mandatory exact solution-set gate passes **10/10**, including five corrupted
companions; fresh N83/m8 controls pass **12/12**. This synthetic Tier 1 study
provides zero unknown-plaintext recovery-gate credit and no cipher SIGNAL.

## Scope, preservation and clocks

Start **2026-10-29T19:58:31Z**; four-hour charged awake cap, using UTC elapsed on
the owner-declared never-sleeping Mac. CLOCK.jsonl records checks before each
stage/case and checkpoints after them. One serial research worker, one thread,
with an idle parent supervisor. The sandbox rejects own-worker nice +10 with
Operation not permitted, so below-normal priority is unconfirmed. No other process, game, login, private fixture,
Eye input/hash/fit, power setting or event log is accessed. No public sources or
packages needed downloading. Shared ledgers and other task files are untouched.

STAGE0.json authenticates all four exact step123 packets against step187's frozen
hashes and all four source pins. Each packet retains all three bodies and 317
known characters. The exact supplied-component projection and its limited D
coordinate-conversion access are documented in REPRODUCE.md. Historical U,
pairs, regions and heldout answers are not materialized or exposed. The projected
S/readers are used only by the ablation; the binding CDCL batch reads only the
known-text packets. This is development data, not a blinded fresh recovery test.

## Stage 1: unchanged v2 search

ABLATION_PROTOCOL.json freezes the 240-second caps and conditional levels before
component projection. solver_v2.cpp is byte-identical to step187; ablation.cpp
copies its run body with only supplied-domain restriction added after build.

| Level | Legal exact fits / attempted | Budget / condition |
|---|---:|---|
| L2 | 0/4 | 240 s/case |
| L1s | NOT_RUN | L2 prerequisite failed |
| L1r | NOT_RUN | L2 prerequisite failed |

| Level / pilot | Status | Nodes | Maximum depth | Rejects: injection, path, distance, cycle, inequality, nogood | Nogoods / clause prunes |
|---|---|---:|---:|---|---:|
| L2 / 0 | UNKNOWN | 3,471,476 | 1142 | 44001, 614180, 2393878, 0, 0, 0 | 2126 / 1 |
| L2 / 1 | UNKNOWN | 1,776,681 | 667 | 388, 302316, 1395177, 0, 0, 0 | 3036 / 1 |
| L2 / 2 | UNKNOWN | 1,647,935 | 824 | 0, 1540360, 21017, 0, 0, 0 | 2778 / 0 |
| L2 / 3 | UNKNOWN | 1,846,618 | 863 | 505, 183454, 1578114, 0, 0, 0 | 2396 / 7 |

All three supplied-component corruption controls are rejected, including cheap
controls for conditionally skipped levels. Identity S violates the one-N-cycle
law at L2/L1s; duplicate readers violate injection at L1r. They test rejection
of illegal supplied components, not arbitrary wrong-but-legal key components.
Every returned witness would need exact-m legality and independent replay; no
partial state receives fit credit. ACTIONS-HARD means fewer than two L2 fits,
not proof that actions are the only source of computational difficulty.

## Stage 2: CNF soundness and finite gate

DESIGN.md gives both directions of the model correspondence. One-hot card
positions follow the common plaintext-prefix trie from the identity reset deck;
letter actions are permutation matrices, with exact element constraints via
binary shadows. An explicit orbit enforces S as one N-cycle. Bank/no-double
clauses are universal over all sites and letters. The initial action relaxation
moves at most 2m sites. Every SAT witness is checked with d=N-cycles(T), d<=m and
matching parity. A CEGAR clause blocks only the entire illegal T image tuple;
no support-pattern cut risks removing a legal cycle decomposition.

The ten exact projected solution sets match step187's independent physical
oracle, with positive counts 1,2,8,1,4 and zero in each corrupted companion.
Every enumerated witness re-encrypts independently. Three fresh full-size
N83/m8 supplied-key fixtures (seeds 288100000..288100002, 317 characters each)
exercise valid, corrupt-observation, wrong-parity and excess-distance cases.
Distance1 and distance10 actions pass support<=16 but are correctly rejected by
the lazy exact audit. Controls and development have separate keys and no shared
solver state. An initial variable-ID allocation bug was caught at A1, corrected once by
retaining the maximum cardinality-allocator ID, and all ten fixtures plus all
controls were rerun successfully. ENCODING_CORRECTION.json preserves the failure.
A relative-path worker CLI precheck was also repaired before the freeze; it did
not alter the model. ENCODING_GATE.json and WORKER_PRECHECK.json record these.

## Stage 3: frozen binding development batch

CDCL_PROTOCOL.json freezes source hashes, settings, inputs, 1200-second caps
including construction, and success >=3/4 before the batch. Every output is
sealed before any independent evaluation of any of the four candidates.

| Pilot | Status | Process s | Build s | Variables / submitted original clauses | Conflicts | Live learned clauses | CEGAR rounds / action cuts |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | UNKNOWN | 1200.493 | 6.364 | 2,761,228 / 18,421,814 | 11,655,095 | 301,965 | 0 / 0 |
| 1 | UNKNOWN | 1200.744 | 6.089 | 2,886,841 / 18,958,562 | 9,151,067 | 366,000 | 0 / 0 |
| 2 | UNKNOWN | 1200.471 | 6.165 | 2,828,666 / 18,973,290 | 12,281,613 | 260,841 | 0 / 0 |
| 3 | UNKNOWN (snapshot) | 1202.162 | 6.071 | 2,858,303 / 18,721,542 | 10,593,302 | 305,975 | 0 / 0 |

Total process time **4803.869 s** for four 1200-second allocations, including
3.869 seconds of total output/watchdog overhead; construction **24.690 s**.
At least **43,681,077 conflicts** are recorded. The sum of retained
learned/derived-clause snapshots is **1,234,781**. Observed CEGAR counts are
**0 rounds / 0 action cuts**. Pilot3 was killed by the own-worker
1202-second watchdog: its last snapshot is at 1195.221 seconds, so its final
6.941 seconds and final action-cut log are unavailable. These counters are
lower bounds for cumulative conflicts/CEGAR activity, not four complete final
counters. Retained clause counts are snapshots and can fall after deletion. No witness was emitted
by any case. The first three recorded peak resident sizes are 12.22,13.82,13.02 GiB;
pilot3 peak memory is unavailable. The encoding is resource-heavy even though
construction succeeds in 6.07–6.36 seconds; no memory failure was recorded.
Live learned/derived counts come from CaDiCaL195's public redundant() accessor;
they include retained redundant derivations and exclude deleted clauses. The
installed PySAT interface does not expose a cumulative conflict-learned count. The installed statistics() method emits empty text; those files are preserved
and hashed, and counters here come from the public getters. Optional DRAT-derived additions include preprocessing/inprocessing and
must not be equated with conflict-learned counts. No proof of full-size UNSAT
or family exclusion is claimed. UNKNOWN at a cap is a failed development fit.

The v2 L2 ablation and unknown-key CDCL batch use different information and
budgets; their nodes/conflicts are not a matched speed comparison.

Failure localization: **LEARNING / conflicts without an observed complete relaxed witness; final-case counters censored by watchdog**. This is an implementation/budget finding,
not a proof of intrinsic hardness or a cipher-family exclusion. L2 comparison
status is recorded in CDCL_L2_COMPARISON.json under the exact requested condition.
No fresh rung or Eye run starts here. Any future actual-input recovery still
requires the owner's frozen 98% plus proven-equivalence gate and matched nulls.

Compact receipts, source and commands are in this result directory; all bulky
inputs, executable, solver snapshots and outputs are ignored and SHA/size-pinned
in GENERATED_MANIFEST.json. AUDIT.json checks source/packet/output pins and every
returned witness. The staged artifact-budget check and commit/push complete the
closeout; no research-map build or shared-ledger edit is performed by lane 3.

NEXT: Test an exact transposition-factorization CDCL model with S and readers supplied on fresh synthetic known-text controls.
