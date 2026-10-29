# Step281 frozen mathematical and computational scope

Start: 2026-10-29T19:54:32Z. Maximum conservative awake charge 10,800 s;
research cutoff 9,600 s, reserving 1,200 s for closeout. Charge max(UTC elapsed,
anchored monotonic elapsed); no power/event-log inspection. Serial worker,
OMP/OPENBLAS/MKL/VECLIB/NUMEXPR thread pools 1. Use explicit venv Python;
`python` is absent from the shell PATH. All generated/cache writes are owned-local.

## Definitions frozen before any target enumeration

Alphabet {0,...,A-1}, A in {2,3}; memory k in {1,...,6}. Both machines start
with an identical arbitrary k-symbol prehistory. At tick t (positions 1..N),
append input a_t, discard the oldest symbol. The UPDATED variant emits the
base-A integer label of the resulting tuple. The OLD variant emits the tuple
before update. Labels are fixed and injective over all A^k tuples. These are
literal k-cell FIFO registers and a tuple-to-label read-only table, not decks.
The output alphabet need not have size83 or satisfy any other Eye property.

Let x_t=1 iff left and right input differ, x_t=0 otherwise; x_t=0 for t<=0.
For UPDATED emission, unequal output at t iff OR(x_max(1,t-k+1)..x_t)=1.
For OLD emission use OR(x_max(1,t-k)..x_(t-1)). Empty OR is0. These are
necessary and sufficient, uniformly over the fixed left string, equal
prehistory, and all legal differing right values. k consecutive agreeing
inputs force equal full registers. A noninjective output can hide unequal
registers, and a general merging machine need not have these window predicates.
No assertion about Eye plaintext equality follows from its output equality.

UPDATED inverse: decode each label to its tuple, take the last coordinate;
check initial/overlap consistency. OLD inverse: input t<N is the last coordinate
of output t+1; input N requires the supplied final tuple, or one extra OLD
emission of that final tuple (a flush tick may append any declared symbol).
All outputs and flush/final state must pass overlap/initial-state checks.
N=0 decodes the empty string; no flush is required. A final state does not
make equal OLD emissions at t describe the input at t.

Illustrative labelled table, A2,k2, initial01, inputs1,0,0:

| tick | before | input | after | OLD label | UPDATED label |
|---|---|---|---|---|---|
|1|01|1|11|1|3|
|2|11|0|10|3|2|
|3|10|0|00|2|0|

Final tuple00 has label0, supplied as OLD flush label to recover input3.

Target: exactly 49 output positions `24=,4!=,4=,4!=,13=`. Fix input
x_1..x_24=0 and equal prehistory. Enumerate every x_25..x_49 in {0,1}^25,
without assumptions on letter values beyond these aligned relations.
The two-four-substitution diagnostic fixes edits25..28,33..36 only; its output
is evaluated, never presumed to match. Positions are one-based throughout.
All12 k/timing cells are required, with no sampled substitute for exact counts.

## Exact engines, certificates and source laws

Engine1: forward automaton nodes (processed t, last-k edit memory m, total
edits e); retain every allowed transition respecting the requested output bit,
and backward-prune to the complete accepting DAG. Integer path polynomials,
forced/optional edits, min/max and extremal witnesses follow from this DAG.
Empty cells retain a complete reachable frontier whose first empty layer is
checked independently. No cap or timeout is an impossibility certificate.

Engine2: independent window constraints. Equality outputs forbid every edit
in their windows; inequalities require at least one edit in their windows.
After eliminating forbidden variables, an empty inequality is a contradiction
certificate. Otherwise recursively branch on remaining clause variables;
unconstrained variables contribute (1+z)^r. This retains exact edit-count
polynomials and edit incidence counts. It does not call Engine1 transitions.
A separate recursive traversal reconstructs all legal transitions and proves
the exported accepting DAG is exactly the live reachable graph, then recounts
paths and per-position edit incidence. Witnesses are physically encoded on
both alphabets and decoded with full per-symbol traces and OLD final/flush.

P(z)=sum_e c_e z^e counts binary edit masks. Conditional on ANY fixed left
string, P(A-1) is the number of legal right strings. Under named iid uniform
right letters after the copied24-prefix, probability is P(A-1)/A^25.
Under uniform binary edit masks it is P(1)/2^25. For Bernoulli(q) independent
edits with uniform alternative letters it is sum c_e q^e(1-q)^(25-e).
These are distinct source laws, not natural-language likelihoods.

## Freeze, controls, pilot and advancement

Freeze SHA256/size of all code, protocol, deterministic seed281000000, compiler
flags and definition constants before pilot. Exact integer comparisons only,
no numerical tolerance. Conservative forecast multiplier20, plus30 seconds;
main requires every control PASS and forecast+1,200s fitting remaining time.

C++ physical oracle: exhaust ALL paired binary strings at N=0..8, k1..6,
both timings, ALL equal binary initial states. Exhaust A3 paired sources at
N=0..4 with ALL equal initial states. Compare every emitted symbol with direct
windows and decode every input. Group every output mask by edit count; divide
by A^(N+k) to compare exact legal-right-string polynomials from both engines.
Python short-mask oracles additionally enumerate all edit masks through N8,
all prefix lengths0..N, all k/timings, and compare full polynomials/incidences.
Include boundary/adjacent/exact healing/clipping/timing shift/no-edit/empty tests.
Plant64 feasible varied targets, with64 independently impossible controls.

49-position rehearsal target masks are generated from prespecified edit sets:
empty, {25}, {25,26,27,28,33,34,35,36}, {25,31,37,43,49}; use the UPDATED
k3 window to define these artificial output masks. Include a prespecified
impossible first-position mismatch with prefix24. Every rehearsal goes through
the actual export, both checkers, tables, summary/report/finalizer and clean
regeneration. Mutate clocks, memory, counts, polynomials, witness, remove and
duplicate cells, and semantically corrupt valid-hash files; all must be rejected.
These are deterministic instrument controls, with no discrimination-power claim.
Main target is never enumerated until the freeze, correctness and forecast pass.

Owned: this directory, notes/FINITE_MEMORY_MASK_ENUMERATION_20261029.md,
notes/pending/step281_IDEAS_ROWS.md only. Read allowlist: AGENTS.md, named213
report/theory/THEORY_CHECKS, relevant lines of IDEAS/research-map, artifact checker,
Git metadata, task-owned files. No Eye arrays, forbidden task outputs, private
fixture, scratch search, language scoring, mechanism sweep, gate credit or bits.
