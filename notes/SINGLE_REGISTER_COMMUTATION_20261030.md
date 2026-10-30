# Single-register commutation — step496, October30,2026

**THEOREM_FALSE; stop after Stage2. No readable text appeared or was sought.**
The qualified abelian obstruction holds, and a prime-sized observable register
has a cyclic guaranteed-map group under the stated coverage/universal-survival
conditions. But my Stage1 inference that reversibility rules out every
synchronising escape was too strong: different plaintext letters can emit
different outputs and choose the same successor. The independent checker
certifies a smallest faithful global-group counterexample with **six states,
five outputs, three inputs, S3, and exactly six initial-state keys
(log2(6)=2.584962500721156 bits)**. Every state is reachable from one reset;
every output is used from every state. Its fork immediately rejoins a literal
future. This is a theorem/inference correction, not a cipher candidate.

## Scope, clock and sources

Owner/orchestrator step496, lane3, Tier1. Start **2026-10-30T04:45:57Z**;
cap14,400 seconds. UTC elapsed is charged as awake on the owner-described
never-sleeping Mac. Primary exhaustive checks finish04:58:03UTC; the decisive
fork counterexample finishes**05:09:45UTC,1428.459 charged seconds**. Closeout
remains inside the same cap. [START](../results/single_register_commutation_20261030/START.json)
and [CLOCK](../results/single_register_commutation_20261030/CLOCK.jsonl) record
before/checkpoint times for every reached stage. One serial computational
worker; no subagents, detached helpers or numerical pools. The sandbox denied
own-process nice+10; no other process or system setting was changed.

The requested `grep -l` note discovery located the exact context sources:

- [Step198: isomorph preservation](ISOMORPH_PRESERVATION_THEORY_20261029.md):
  greatest output-compatible paired relation, stronger than a finite word's
  equality kernel; a global group action is sufficient but not necessary.
- [Step283: sparse-chart operator products](SPARSE_DELAY_CHART_20261029.md):
  ordered killed operators depend on the actual key, starting histories and
  source, and do not supply a universal hazard or a six-floor frequency.
- [Step380: triangle floor](LF_READER_TRIANGLE_FLOOR_20261030.md): exact closing
  passage maps compose on labels actually seen in the common timed overlap.
- [Step362: isomorph bit budget](ISOMORPH_BIT_BUDGET_20261030.md): the observed
  isomorph predicate adds zero key bits after the ciphertext is conditioned on;
  its THEORY_MISMATCH and gauge correction remain preserved.
- [Step475: game-programmer ciphers](MARATHON28_GAME_DEV_CIPHERS_20261030.md):
  SUM83's guaranteed maps are translations, while detected accidental windows
  can still contribute noncommutations. The task used its published distinction,
  not its historical packets or any Eye input.

The later independent triangle/key-fibre notes were consulted as qualifications,
not substituted for the original380/362 sources. No raw Eye file, array, hash,
private fixture or historical Eye answer was accessed. No source corpus is
needed. Only task-specific new files are written; shared ledgers/maps,
README/AGENTS/shared scripts and other pending files are unchanged.

## T1, T2 and the exact T3 boundary

The preserved [Stage1 theory](../results/single_register_commutation_20261030/THEORY.md)
defines finite deterministic output/transition rules, complete effective state,
injective banks and universal no doubles. It distinguishes a fixed full
relabelling for **every continuation** from a word-specific partial isomorph.
Future coverage and minimization prevent unused-label symmetries and redundant
hidden aliases from being mistaken for observable structure.

**T1: proved with the necessary action hypothesis.** If the surviving maps
are the image of an abelian register action under a homomorphism into output
permutations, they commute. This includes translations, XOR and differences
between affine charts with one fixed linear part. Varying the linear part is
generally nonabelian. Integer storage alone proves nothing. An abelian
subgroup also does not exclude other guaranteed maps unless exhaustiveness
is established. Noncommuting detected windows lie outside the abelian
guarantee; no probability or blanket claim of chance follows without the
source/state conditions.

**T2: the plaintext/output distinction is proved; literal same-output-argument
commutation is refuted minimally.** A complete last-w-plaintext state merges
after w aligned letters. In fact this pure complete-state class cannot satisfy
universal no doubles on constant plaintext; a previous-face guard adds state.
A literal last-w-output window instead obeys coordinatewise relabelling and
the shift identity `shift(sigma h,sigma y)=sigma shift(h,y)`. This is
equivariance. It is not commutation with delta at a fixed y. The minimal
counterexample has two states/outputs: emit1-s and store the emitted output.
Its two alternating paths remain related by(01), while the same-y commutation
equation fails in all four state/output cases. Arbitrary quotients of windows
need an additional well-defined-lift condition.

**T3: the same-input theorem is true; the inferred prohibition on plaintext
fork resynchronisation is false.** A sigma-related pair that merges under a
common suffix forces sigma to fix the merged state's entire future-label
set. Full coverage makes sigma identity. If every pair has a fixed universal
map, the minimized state transitions are permutations: relative tree maps
obey `P_(T_x s)=P_s Q_x`. This proves no same-input merge of distinct states.
It says nothing about `T_a(s)=T_b(s)` for a!=b. That missing quantifier caused
the Stage1 stop-inference error. The original theory/seal and initial
agreement status are preserved alongside the [correction](../results/single_register_commutation_20261030/CORRECTION.md).

For a complete state equal to the last output, future coverage plus all-pair
universal maps makes the machine strongly connected, with regular map group
of order|Y|. At prime83 the group is cyclic. At six observable labels a right
regular S3 register is already a counterexample to any size-free claim that
one observable register must be abelian. A globally covariant S3 machine can
also store the last two distinct outputs on three labels: six states, one
additional bit given the latest label. The analytic D83 scaling has166 states
and one orientation bit with public mechanics; **no N83 performance is measured**.

## The decisive minimum escape

Let S3 act on labels0,1,2 naturally and on3,4 by its sign. Set
`h=(0 2)(3 4)`, `k=(0 2 1)`, readers `[0,3,1]`, and updates `[h,h,k]`.
For state g emit `g(reader[x])`, then use `g*h_x`. The right updates generate
all six states; left S3 multiplication gives every fixed surviving output map.
The next banks omit the respective current reader, proving no adjacent doubles
for every plaintext word. Inputs0/1 emit different labels yet both select gh;
all following common plaintext has identical outputs and states.

Example output paths, with only the first input changed and a nine-letter
common suffix:

```text
0 1 0 3 2 1 3 0 2 3
3 1 0 3 2 1 3 0 2 3
```

A faithful global symmetry fixing a state fixes all its future outputs;
coverage therefore makes the state action free. The smallest nonabelian group
is S3, order6, so six states is a sharp lower bound in this formulation.
Three readers with two distinct fork outputs sharing a successor require
at least five output labels; the construction attains that bound too.
Its six public-rule initial states are distinguishable, giving exactly2.585
bits. No lookup/action/seed freedom is included and no key bits were inferred.

The generated-map question has a smaller, different answer. A four-state,
four-output, two-input machine with banks `[01],[23],[10],[23]` and transitions
swapping0/1 and2/3 has six realized maps generating D4(order8). It has8
noncommuting realized-map pairs; the closure has12. With three readers/six
outputs,288 exhaustively checked coset constructions use four states and
generate S3 itself. These examples have two disconnected recurrent components;
the full nonabelian group does not act globally on their state domain and
cannot all be sampled from one reset. Their initial-state support is four
keys, exactly2 bits. They are not substituted for the six-state global bound.

## Independent exhaustive checks

No checker imports Stage1 code. The C++ engine enumerates all injective output
banks and all no-double-compatible transition tables in its declared cells;
the Python engine uses separate stack-based paired-tree propagation and direct
word traces. The all-continuation decision is a finite product-graph test,
not an assumption that ten letters prove a theorem.

|Domain/check|Coverage|Result|
|---|---:|---|
|Unrestricted tiny transducers|38 cells;61,525,672 labelled tables|6,530 minimized all-pair guarantees;4,032 nonabelian;0 same-input merges|
|Observable-register permutation subclass|5 cells;21,859 table visits|1,539 all-pair guarantees;360 nonabelian, all at six states|
|Separate Python/C++ cross-census|18 cells;3,524 tables|Every count agrees|
|Explicit finite-word kernel census|7 cells;133,136,880 ordered pair/word opportunities, lengths0..10|82,157,424 survive; includes literal/alias and accidental cases|
|Z2..Z12; S3,D4,Q8,A4|All ordered generating step tuples in each stated two-generator regular class|Abelian maps commute; nonabelian maps do not;0 same-input merges|
|Representative full-word checks|2,131,015 ordered pair/words through length10|0 equation failures|
|Four-state S3 coset domain|288 complete cases;1,417,168 representative pair/words|S3 generated;only2 group maps lift globally|
|Decisive reachable S3 fork|3,188,628 pair/words;531,438 fork/suffix checks;108 global covariance checks|Every fixed-map and rejoin check passes;9 noncommuting full-map pairs|

The unrestricted cells are N1..4/Y2..5/A1..2, N1..4/Y4/A3, and N5..6/Y3/A2.
The observable subclass exhausts derangement transition tuples for
N2/A1 and N3..6/A2, with pairwise distinct outputs per bank. It overlaps the
unrestricted domain; the two table totals are **not disjoint discoveries**.
The finite-word census uses N1..4/Y3/A2 and N1..3/Y4/A2 and allows one map
per actual word. It is distinct from demanding one common map over the
entire continuation tree. Zero-opportunity cells are retained.

[CENSUS](../results/single_register_commutation_20261030/CENSUS.json),
[finite words](../results/single_register_commutation_20261030/FINITE_WINDOWS.json),
[group fixtures](../results/single_register_commutation_20261030/FIXTURES.json),
[supplement](../results/single_register_commutation_20261030/SUPPLEMENT.json) and
[fork witness](../results/single_register_commutation_20261030/CROSS_INPUT_FORK.json)
contain compact counts, complete minimal keys and exact bounds. The exhaustive
table census was recompiled and replayed with every scientific field matching.
Unused-label S3 and merging behavioral aliases are explicitly demonstrated
and excluded from meaningful global-action minimality.

## Mandatory stop, limits and delivery

The task says **“Any disagreement means THEOREM_FALSE: report it and stop
after Stage2.”** The cross-input fork refutes the Stage1 no-eligible-escape
inference, so this rule blocks Stage3 and Stage4. This is not an external-data,
implementation or time-limit failure. The496000000+ source namespace is unused;
no A+BE3/TB3 source, canonical172 production detector or461 block null was run.
The six targets18/13/4/69/119/25, S2, E8(target.227), Lmax,13-run rate and
null separation are **not measured**. No PILOT_STOP, CANDIDATE or NONE rate
verdict is manufactured. The toy's immediate forgetting is not evidence for
the desired delayed returns. A future pilot must distinguish update collisions
from contraction after an already distinct-state fork.

No unknown-key recovery, Eye fit, new cipher SIGNAL, Tier2 promotion or gate
credit is claimed. The98%-plus-proven-equivalence owner gate is unchanged.
No network fetch/install, game/save/login, external contact/research post,
other-process intervention, power/event-log access or setting change occurred.
Task temp/cache/executables/logs are ignored under this clone's generated area;
compact receipts and [reproduction](../results/single_register_commutation_20261030/REPRODUCE.md)
are committed. [Pending step496](pending/step496_IDEAS_ROWS.md) is the lane1
handoff; the research-map build is deliberately not run.

NEXT: Freeze a reachable N83 dihedral encoder with explicit update-collision forks, then pilot guaranteed versus accidental noncommutations before any main run.
