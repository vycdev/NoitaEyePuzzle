# Step344 compact exact action models (pre-solve design)

Synthetic known-text feasibility only. Retain step288's identity reset deck,
injective readers, U_a = S composed T_a, single-cycle S and independent bank in
uniform cells, and U_a(r_b) != r_a for every a,b. Exact-m means d(T)<=m and
(m-d(T)) even, permitting repeated nontrivial transpositions. A mere bound d<=m
would change the historical model; both encodings preserve its parity.

F1 has m ordered slots (a_j,b_j,active_j), binary endpoints, a_j<b_j for active
slots, strictly increasing b_j, active slots first, and canonical identity
slots (0,0,false) last. Active-count parity equals m mod 2. Compose swaps in
slot order on the right; evaluation of an argument applies slots in reverse.
These constraints keep exactly one factorization of every admitted permutation.
Proof: eliminate the largest b from a permutation by swapping its preimage a
with b, fixing b. Descend through b. The inverse construction inserts each b
into a cycle of smaller sites (or leaves it fixed), so each active swap reduces
the number of cycles by exactly one. Thus the active count is d(T), and the
elimination is unique. Any exact-m legal T has this unique factorization with
at most m slots; identity padding and parity extend it to a model. Every model
has distance equal to active count <=m and matching parity, hence can be padded
with repeated transpositions to exactly m. N>=2, as in every tested cell.

F2 has K=min(2m,N) sorted moved-site slots, with sentinel N padding. Each active
site has a binary rank selecting its image among these K slots. Ranks are a
permutation, inactive ranks are identity, active ranks are nonidentity, and
image-site bits equal the selected site. Therefore each model is exactly a
permutation fixing the complement of a support of size <=2m. Conversely every
such permutation has one sorted-site/rank model. At complete witnesses, count
cycles; reject d>m or wrong parity with a clause blocking precisely that action's
complete site/rank tuple. These canonical tuples identify T alone, so cuts
remove no legal key. This is a finite exact CEGAR procedure, not a heuristic
support cut. Accepted models and legal keys correspond in both directions.

Both models use Tseitin bit equality, comparison, conditional equality and
lookup constraints; no action is an N-by-N matrix. Every compact action is
functional on every site. The same common plaintext-prefix trie and observed
card paths as step288 impose U_a(new_position)=old_position. Observation/reader
and identity-root positions are merged before allocating trajectory bits.
Unobserved cards follow the complete permutations and need no explicit paths.
Universal no-double is imposed on all readers for every action, exactly covering
the bank. The unknown-S tiny gate uses binary permutation images and an exact
N-step distinct orbit. A supplied single-cycle S is conjugated to cyclic
coordinates: S(x)=x+1 modulo N. Root card positions and readers are conjugated
too, and returned keys are converted back. This is an exact coordinate change,
not a supplied action. Then trajectory constraints use a small binary modular
predecessor circuit. Supplied noncycle S uses an exact finite lookup.

A fully supplied action is canonically substituted. If its unique F1 minimum
factorization exceeds m, constant folding emits an empty clause; this is sound
fixed-input preprocessing, not a search solve. F1 parity remains a CNF constraint.
F2's supplied support/image tuple is still checked by the exact CEGAR audit.
All returned keys must pass an independently written card-position scatter
decoder and exact physical gather re-encryption. Tiny enumeration blocks full
projected key tuples (canonical factors/sites, S and readers), excluding all
auxiliary assignments of the same key. Finite set equality, not just counts,
is checked against the historical ten-fixture physical oracle.

Construction sizes are measured and sealed in ENCODING_SIZES.json before any
solve. Single worker/thread, CaDiCaL195 seed344000000, 500-conflict slices, 8GiB
own-process memory watchdog, construction included in every case's time cap.
No approximate fit, language score, planted hint or Eye input is used.
