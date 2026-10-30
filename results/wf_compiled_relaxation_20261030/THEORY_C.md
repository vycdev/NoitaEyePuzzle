# Exact compiled deck-free relaxation (step 742)

The unchanged THEORY_B.md and model736.py are pinned in PINS.json. All modelling
choices here follow inspection of 736 and are post hoc to that failed pilot.
This is a necessary-condition status test, with no deck entries, key recovery,
letter names, scorer or decoding.

## Prefix permutation compilation is exactly equivalent

Let an opening-tree edge n have plaintext index a_n and global selector b[a_n].
Let its public action be U_n = S o T[a_n,b[a_n]]. With root P = identity,
introduce the auxiliary public permutation P_n[x] = P_parent[U_n[x]] for every
site x. Define z_n = P_parent[2 a_n], the site emitted before this action.
The auxiliaries are uniquely determined by the letter and selector variables.
For each body pair (i,j) with 1 <= j-i <= L, impose z_i=z_j iff the observed
labels agree, and z_i!=z_j otherwise. Impose distinct a on sibling edges.
Every repeated ciphertext prefix is the same tree edge, including shared
openings across all nine bodies. There is exactly one selector per index,
shared at every occurrence; anchors 0,1,2 have selector zero.

For a fixed assignment, induction on tree depth gives
P_n = U_a0 o ... o U_an. Cancelling the bijection P_before_i proves
z_i=z_j iff 2a_i = U_ai o ... o U_a(j-1)(2a_j), exactly THEORY_B.
The same cancellation proves the unequal constraint. Conversely every
satisfying assignment of 736's exact local relaxation has this unique
auxiliary extension and satisfies all compiled comparisons. No distant or
cross-body site comparison is added: computing a public permutation does
not compare any labels. Thus the projection onto letters/selectors is
identical, although the auxiliary factorization is different. This compiles
all short-gap equations together without enumerating window token tuples.

CP-SAT uses bounded integer permutation entries, table-defined action groups,
reified integer equalities for the wiring, and element lookup at 2a. Distinct
actions are deduplicated by exact byte equality. For each x the table partitions
action groups by the destination y=U[x]; exactly one membership predicate is
true, imposing P_n[x]=P_parent[y]. Membership is defined both ways by its table.

The separately written CNF builder constructs its own tree and pair catalogue.
It uses one-hot letters/groups and one global selector Boolean per index.
Letter plus selector implies its unique group; exactly-one groups forbid any
other choice. Each destination membership is an OR equivalence of its groups.
Conditional bitwise equalities implement the same wiring. Seven bits suffice
at N83. Root bits encode 0..82; induction makes every state entry a legal site,
so no extra bit-range constraints are needed. The emission multiplexer is
conditioned on exactly one letter. Equal pairs equate all bits; unequal pairs
require an OR of equivalently defined XOR bits. Sequential at-most-one clauses
plus an at-least-one clause implement each one-hot. Hence both encodings are
finite exact extensions of the same relaxation; SAT assignments stay internal.

## Sound reducer

Both implementations reuse the byte-pinned 736 reducer, not an independent
second reducer. It first rejects adjacent equal labels and applies the gap-3
index-zero theorem. Equal-chain forward/backward reachable sets forget global
selector sharing and repeated-node sharing, so they are supersets of all real
paths. A token without chain support cannot occur in any exact assignment.
Sibling singleton exclusion removes only an index already forced at another
sibling. Iterated deletions preserve every satisfying assignment. Domain-empty
or repeated forced siblings is therefore UNSAT. Each encoder feeds an empty
native constraint/clause to its solver on such a contradiction; these are two
native confirmations of one shared reducer proof, not independent reducer
proofs. No inequality or crossing is dropped. Full public wiring includes
82->0 exactly; no unconditional parity reducer is used.

## Alphabet and scope

All actions preserve the two parity rails under T and fix 82. U toggles parity
except 82->0. Thus an odd-gap equality needs an odd number of exceptional
crossings. At gap 3 its earlier reader is 0. The pinned rail property check
covers every action. A42 is illegal because anchor 0 sends reader82 to reader0;
A>42 exceeds the bank. The actions/readers at index a are independent of A.
Any legal A<41 assignment extends to A41 with arbitrary unused selectors, so
UNSAT at A41 covers all smaller legal alphabets. The wider WF grid has 123
cells legal only up to A3; those require A3 rather than A41.

A legal arbitrary initial deck D0 is a bijection, making labels equal exactly
when initial sites agree. Every legal key therefore satisfies this relaxation.
UNSAT excludes only its geometry, common resets, and the sole admitted reading,
for every legal alphabet and every initial deck (83!, about 2^413.899).
SAT is only local feasibility; it neither supplies a deck nor supports a cell.
No result is transferred to secret token-action tables or a different reading.
Every verdict has weight zero; no Eye key bits are claimed removed.
