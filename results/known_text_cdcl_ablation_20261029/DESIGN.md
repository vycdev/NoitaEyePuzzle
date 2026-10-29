# Step288 model and soundness

This is synthetic known-text feasibility. No language model, corpus scoring,
Eye input, heldout answer or generating action enters either research solver.
The historical m8 law is retained: identity reset deck; unknown injective readers;
unknown S, a single N-cycle for uniform packets; independent bank S(R) disjoint R;
U_a = S composed T_a; and U_a(R) excludes r_a for every letter. T_a is a product
of exactly m arbitrary transpositions, permitting repeated transpositions.

Each R row and each row/column of S, U and T is a permutation/selection matrix.
One-hot position trajectories are built only for cards actually observed, from
the common identity root through the shared plaintext-prefix trie. Observed
positions are merged with the corresponding reader row. Each transition imposes
U_a(new_position)=old_position, matching the gather update D'=D composed U_a.
Exactly-one position rows have binary shadows: each bit selects one side of the
partition of sites by that bit. Conditional equality to the selected matrix-row
shadow implements an exact element constraint with O(N log N) clauses rather
than O(N squared) ternary clauses. This is an encoding change, not a relaxation
of trajectories or permutations. Distinct unobserved cards need no explicit
path: a complete permutation key evolves all cards uniquely.

An N-step S orbit starts at zero, visits each site exactly once, and closes at
zero. This is equivalent to S being one N-cycle. A Boolean bank marks exactly
the sites selected by readers. Implication clauses impose bank independence and
the universal no-double rule on every site, not just observed transitions.

The initial exact-m relaxation constrains at most 2m moved sites in T. Every
product of m transpositions has that property. At each SAT witness an independent
cycle count computes d=N-cycles(T). A permutation is a product of exactly m
nontrivial transpositions iff d<=m and d=m modulo 2 (N>=2); pad a minimum
factorization by repeating a transposition twice. Every violating action adds
the disjunction of the negations of all its selected T images. This forbids only
that exact illegal permutation, irrespective of S, readers or other letters.
It cannot forbid a legal key. No support-pattern cut is used: a support can
admit both legal and illegal cycle decompositions. CEGAR continues until a
complete legal witness, UNSAT, or the common case cap.

Any physical legal key extends to these matrices, orbit and true trajectories,
so satisfies every initial clause and every lazy cut. Conversely, a SAT witness
accepted by the distance/parity audit has all model constraints and exact
observations, hence is a legal training fit. Re-encryption uses a separately
written gather-deck implementation, not trajectory variables. The tiny gate
compares projected complete key sets, blocking key rows rather than auxiliary
assignments, against the frozen independent physical enumeration.

PySAT CaDiCaL195 runs serially in bounded conflict slices. Conflict, decision,
propagation and restart counts come from accum_stats. The optional binary DRAT
stream counts derived clause additions and deletions, including preprocessing
and inprocessing; PySAT does not expose an exact conflict-learned clause count.
Those proof counts must not be mislabeled as only conflict-learned clauses.
Construction and solving share each per-case elapsed cap, with an idle parent
watchdog and repository-local proof/temp files. No extra compute thread is used.
