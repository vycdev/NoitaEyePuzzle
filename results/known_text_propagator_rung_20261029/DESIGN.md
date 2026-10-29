# Step 187 design, written before implementation

Start: 2026-10-29T16:41:22Z. Hard cap: 12,600 seconds, including delivery.
Charge UTC elapsed on the owner-declared never-sleeping Mac. One worker/thread.
Owned paths: this result directory, notes/KNOWN_TEXT_PROPAGATOR_RUNG_20261029.md,
and notes/pending/step187_IDEAS_ROWS.md. No shared file edits.

## Contract and coordinates

Alphabet, N, m, emit-before-update reader rule, body reset boundaries, complete
named plaintext and complete named ciphertext are supplied. Readers, initial
deck, S and every letter action are unknown. Set D0=id by conjugating all site
maps with the original D0; this is exactly the N! site gauge, not key supply.
Write U_a=S T_a. T_a must have transposition distance d<=m and d=m modulo 2;
repeated transpositions pad a minimum factorization to exactly m (N>=2).
Uniform development packets additionally require a single N-cycle S and
S(R) disjoint R. TC permits arbitrary S: its nonzero crossing probability
does not justify treating regions as hard barriers. In all cases readers
are injective and U_a(r_b)!=r_a for every a,b (universal no-double).

The binding development cohort is exactly step123 pilot_0..pilot_3, m8,
three bodies/317 raw characters. Their generating keys are withheld from
the search interface, although these are exposed historical development data.
Authenticate their exact packet bytes against step123's committed manifest.
Do not search/read historical evaluator answers for the unknown runs.

## Representation and propagation

Each unknown site has a finite bitset domain. S,U_a,T_a are partial bijections.
Use element constraints U_a(x)=S(T_a(x)), with forward/backward domain support.
The plaintext prefix trie shares exact reset histories. q(v,c) denotes the
site of card c after history v. Set q(root,c)=c and enforce
q(parent,c)=U_a(q(child,c)) on an a-edge. At each observation unify
q(v,c)=r_a. At each history all tracked distinct cards have distinct sites:
these are partial inverse decks; unspecified cards are not silently fixed.
Thus observations propagate from both ends of every card path, including all
repeated uses of an action. Untracked suffix paths are immaterial to outputs.

Permutation propagation removes singleton images from other domains and
forces unique supports for full permutations; exact bipartite matching detects
Hall infeasibility. Partial decks use injective matching without forcing every
site to be occupied. Single-cycle S rejects closed proper singleton subcycles.
For T, assigned nonloop edges minus completed nontrivial cycles is a lower
bound on transposition distance. Also d>=ceil(number of forced moved sites/2).
Prune when either bound exceeds m; if 2m sites must move, force all other
diagonal-capable sites fixed. Check exact distance/parity at completion.
No-double and independent-bank constraints use supported indexed inequalities.

DFS branches on a smallest-domain key/action factor (r,S,U,T); prefer T's
diagonal and U(x)=S(x) when allowed, then deterministic seeded ordering.
Track nodes, maximum/depth histogram, branch factor classes, pruning classes,
domain volumes and decisions. Exhausted decision conjunctions are nogoods:
the disjunction of their negated equality literals is learned. Bounded
deterministic restarts retain those clauses; a resource cutoff is UNKNOWN,
never UNSAT. Any returned complete tuple is independently physically replayed.

The step104 differential law is a derived consistency invariant, not an extra
heuristic pruning rule: Delta_next=U_a^-1 Delta U_b, return iff
Delta(r_b)=r_a. Partial decks enforce the same equality through their card
identities. Development/tiny validation will independently compare physical
paired decks and this law; no approximate return score prunes a branch.

## Soundness and completeness argument

Take any legal complete key extending a current branch. Its true S,U,T images,
readers and card positions remain in the initial domains. Element propagation
removes only a value having no support in that constraint; singleton exclusion
and unique-support rules follow from injection/surjection. Hall rejection is
necessary for an injective completion. A closed proper S cycle cannot extend
to a single N-cycle. A singleton partial T consists of disjoint directed paths,
cycles and isolated sites: each nontrivial cycle of length l contributes l-1
to d, each open path of l edges requires at least l. Joining paths cannot lower
that sum. A permutation with distance d moves at most 2d sites. Therefore both
distance bounds, and the saturated support inference, are necessary. Exact
completed cycle distance/parity is equivalent to exact-m product legality.
Indexed inequalities discard only unsupported equalities/indices. Prefix/card
unification expresses identical physical quantities. None removes this key.

Induction over propagations proves a rejected branch has no legal completion.
Each decision partitions the surviving domain; exhaustive DFS therefore visits
every legal complete (r,S,U) gauge tuple. T is uniquely determined by S,U, and
q is determined by a complete key, so no recipe-order duplicate is counted.
Nogoods are learned only from proved-infeasible decision conjunctions and
therefore preserve this induction; restart cutoffs never learn an infeasibility.
Tiny comparisons enumerate all such tuples independently, not only one SAT key.

## Capability ladder and stopping rules

Exhaustively enumerate small uniform models at N=5,7,9. Use N5/A2/m1,
N7/A2/m1, N9/A1/m1, plus zero-swap multiletter/parity controls. These deliberately
small alphabets make complete all-key enumeration possible; they are not
evidence for full-size power. For each fixture compare the exact set of all
consistent gauge tuples from independent brute force and propagator enumeration,
including corrupted observations. Test no false pruning along every brute-force
consistent tuple and exact replay for every solver tuple. Tiny must fully pass.

Then run the four fixed development plants serially, each at most 2700 seconds,
including construction. Pass>=3/4 legal exact complete training fits. Stop on
failure; no fresh rung and no m16 scaling probe after a failed binding stage.
Four full caps cost 10,800 seconds: reserve at least 600 seconds for delivery,
so unknown runs must start by 17:01:22Z to afford every cap within this task.
If necessary use a common shorter cap, declared before the development batch,
and report it as within the requested 45-minute maximum.

Only after a pass: rehearse all analyses, receipt/seal/error branches on exposed
development data, then freeze exact fresh source/code/protocol/caps before
generation. Fresh namespace187000000, step121 source, four nine-body m8 plants,
eight training bodies and ninth held out; two tree/length-preserving shuffled
plaintext nulls. Select outputs and seal them before answer evaluation. No fresh
case may be opened until its complete frozen protocol exists. Paired-site BFS
checks all-word functional equivalence; such equivalence in this deterministic
model implies exact same ciphertext prediction, so an actual prediction mismatch
cannot be certified by calling it merely a training-equivalent key.

This is known-text capability work, never owner unknown-text recovery-gate credit.
No Eye read/hash/fit is authorized by this synthetic-only task, regardless of result.
