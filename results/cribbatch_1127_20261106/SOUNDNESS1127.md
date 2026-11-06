# SOUNDNESS1127 — written before controls

This is an independent finite puzzle-key enumerator, specified from the literal
KTIER1110 action definition and SOUNDNESS1122, without copying cs1122/ks1119
search source. The deck emits its read-bank card before applying the selected
literal permutation. One reset naming and one letter-to-action map are shared
by every body. A ciphertext-prefix trie shares only identical reset histories.

The circuit contains origin-set variables, emitted-letter and action variables,
shared letter-map variables and bijective naming variables. An observation
retains exactly source letters whose referenced origin set intersects its glyph
naming set. An element relation retains letters/actions with shared-map support.
A permutation gate retains actions only if all selected input/output origin
intersections are nonempty, and projects their unions in both directions.
Naming matching retains only edges on a perfect matching, by alternating-cycle
components. Each operation only removes values unsupported in its relation;
relaxations may retain impossible combinations, never remove legal keys.

Each supplied crib cell intersects its observation's letter set with a singleton.
Conflicting supplied cells on a merged observation are an immediate contradiction.
Thus a crib removes only disagreeing keys. Language never constrains search.
The chronological physical walk branches over all remaining glyph origins and
all remaining shared-map actions. It follows literal card arrays and reaches a
leaf only after consuming all bodies. Every leaf is independently decoded and
re-encrypted. Unused naming and map entries contribute factorial and product
multiplicities, recounted with Python integers. Canonical unused names fill free
origins in order and unused actions choose their smallest supported value.

Topology and baseline domains are built once per packet/member. Every later
contraction is recorded on an undo trail. Between cribs the complete trail is
reversed and the scheduling queue is cleared. No learned information crosses
calls; no key, letter domain or physical prefix survives from the previous crib.
Children also roll back their domain trail and retain only a small physical
snapshot. Shuffled-order controls compare full key sets, not just verdicts.
A cap is UNKNOWN even when no key was found. EMPTY requires exhaustive completion.

The fresh gate is explicitly crib-conditioned and weaker than unknown-plaintext
recovery. Its owner rule remains at least 3/4 fresh plants with >=98% correct,
legal exact ciphertext-equivalence for every residual, exact full re-encryption,
and readable-free matched strict nulls. Synthetic controls precede all Eye access;
a gate pass and pushed FREEZE1127 are mandatory before the sole raw import.
