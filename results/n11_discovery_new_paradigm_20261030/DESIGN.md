# Step555 design, written before new-paradigm timing

Synthetic discovery only. The catalogue is the set of globally first-appearance
canonical plaintexts having a legal effective key and positive frozen source
probability. It is not a posterior or an enumeration of individual keys. Keep
step517's exact source, action recipes, no-double condition and nine reset bodies.
Independent physical replay and the unchanged Fraction source function admit
classes; final exhaustion is required to call a catalogue complete.

## P1: enumerate effective action classes

Let D be every distinct composition of exactly m transpositions. Distinguish
the action emitted at the first reset read, call it 0, and enumerate its complete
permutation U0. For every T0,Tj in D precompute V=T0^-1 Tj, retaining the set
of T0 indices that support V. Then Uj=U0 V. Intersect these compatibility sets
while branching on distinct effective Uj, rather than enumerating S and every
ordered recipe. A nonempty final intersection constructs S=U0 T0^-1 and legal
recipes for every action. Enumerate R0=ciphertext[0][0], with the remaining
reader sites sorted: this removes the remaining alphabet permutation gauge.
Canonicalize the resulting plaintext independently of that internal ordering.
Identity reset decks fix the card/site coordinate gauge; observed card labels
are never silently conflated with interchangeable hidden sites.

For a blocked action j at deck d, the next observed card c forces
Uj[R[k]]=d^-1[c] for some next letter k. At paired blocked states with the same
next source letter, both inverse images must be equal. Equivalently the fixed
output relabelling e d^-1 maps one next card to the other (step198). Group these
forced partial entries before branching on a complete effective action. Reject
only an empty candidate union; do not infer equal words from an observed
isomorph alone. The frozen prefix relations identify guaranteed paired reads.
Also prefilter possible source-motif starts by equality kernels of the four
observed passages, with the exact column6 edit exemption; an isomorph is only a
necessary filter. Source support and all ciphertext are checked at leaves.

Soundness: every emitted entry has a common S factorization, distinct readers,
all-reader no-double legality, exact physical replay, and positive source mass.
Completeness: any legal key can rename its first emitted letter 0, order the
other readers, and has one enumerated U0 and relative Vj with its own T0 in
every compatibility intersection. Its forced-entry tests cannot fail because
they are physical next-read equations. Every observed-isomorph filter is
conditional on genuinely shared source letters. No prior weight is truncated.
Exhaustion after canonical-class duplicate blocks therefore proves no remaining
class. Its final INFEASIBLE is an exhaustive-search conclusion, not a SAT proof
certificate. Unused actions are explicitly legally completed.

## P2: symmetry-broken incremental SAT

Compile the finite-domain step517 inverse-card model to one-hot Boolean CNF:
exactly-one domains, pairwise permutation clauses, guarded element equalities,
allowed-table selectors, and exact finite linear/max relations. Add reader0
equal to the first observed card, canonical first-appearance plaintext constraints,
and increasing reader order for the unused alphabet suffix. Normalize the
external card alphabet by first appearance, extending with the remaining labels;
conjugate S/T/U and readers back when replaying the physical witness. This is a
bijection of packets and legal keys, not an extra assumption on the input.

Use one persistent Glucose solver per packet. Initially enforce the first min(2N+1, body length)
columns. A development-only control000 probe compared the original seven-read
relaxation with this stronger, dimension-based rule before the pilot freeze. Add the earliest failed read in each body after a replay,
translate only newly appended variables/constraints, and retain the same SAT
instance and learned clauses. Block only complete canonical plaintext classes.
Bounded conflict batches let the one worker check the monotonic deadline without
a timer thread. No restart reconstructs the SAT solver.

Soundness: one-hot CNF is an exact expansion of each finite constraint; guards
are implications, element selectors enforce equality, and tables include a
supporting row. Every accepted class additionally passes both physical encoders,
decode, legality and exact source support. Completeness: all refinements are
necessary physical read equations. Alphabet first-appearance and unused-reader
ordering choose representatives without removing a class. Card normalization is
invertible. A full legal witness satisfies every relaxation and every refinement;
blocking a returned canonical text removes exactly that catalogue class. UNSAT
after those blocks proves completion, subject to the solver's correctness; no
independent machine-checked UNSAT certificate is claimed.

## Timing and binding decisions

Stage0 <=1800s; design/implementation stage1 <=2700s; stage2 <=2700s; total
<=14400s from conservative 07:00:00 UTC. Reserve the final1800s for closeout.
No new solver is timed before this document is written. Test both on all12 tiny
controls, including the15-class fixture463000006 and empty463000008/009. Canonical
JSON comparison round-trips both class lists and compares sorted dumps (runtime,
arbitrary witness choice and ordering are not catalogue identity).

Fresh N9 tags555000000/001, scale4. Run baseline517 and P1/P2 on both, with a
300s whole-pipeline cap per invocation, including construction and replay. A
paradigm proceeds only with all12 exact tiny completions, both new N9 catalogues complete, equality wherever517 also completes, and
>=5 speedup of median wall times. A capped baseline provides a lower bound on
its completion time; it can establish a >=5 lower-bound speedup only when both
new catalogues complete. Capped new outputs cannot establish a speedup. No retuning after
fresh timing. Tiny caps110s baseline and120s new paradigms; control-stage total
is still binding. Abort the pilot stage on its2700s cap.

If neither passes: NO_PARADIGM_GAIN, no N11 solver runs or fresh N11 generation,
and rest this solver-discovery line through at least step565 inclusive. Otherwise
run passing paradigms on historical425200002/006 and fresh555000002/003 N11,
2400s each but subject to the total cap and closeout reserve. Record all omitted
packets precisely; never count NOT RUN as an empty catalogue. For one paradigm,
>=3/4 complete with plant included is DISCOVERY_PASS_N11;1-2/4 is PARTIAL;
0/4 is NO_DISCOVERY_GAIN. Two paradigms receive the same per-packet cap but
cannot consume the same remaining time twice. No scoreboard or recovery-gate
weight changes, and no language-prior or Eye input work is authorized here.

Stage2 reuses the12 measured stage0 baseline invocations; it does not rerun an
identical baseline merely to charge it to a second stage. Per-packet whole caps
include a fresh interpreter. The controller grants native workers two seconds
less than the outer cap and terminates only its own process group on timeout.
