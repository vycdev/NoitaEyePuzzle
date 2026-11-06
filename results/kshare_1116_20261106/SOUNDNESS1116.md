# KSHARE1116 soundness, fixed before controls

The puzzle model is exactly the selected KTIER1110 U member: 83 sites, the
ordered injective bank `(m*a+s) mod 83` for the fixed alphabet a-z and space,
and ordered actions `U0=C`, `Ui=tau_i C`, with C(x)=x+1. A body emits
`D(bank[a])`, then replaces D by D composed U[h[a]]. All nine bodies reset
to the same D0. The unknowns are one map h from 27 letters into three actions,
one initial naming N from glyph to site (the inverse of D0), and source letters.
Given N and h, all source letters and states are deterministic. No source word,
known opening, language threshold, or planted answer prunes this search.

The 1110 translation/action-slot representation is retained without additional
quotienting: source-rank bank order is fixed, no h[0]=0 is imposed, and reflection
is not identified with the opposite cycle. Unobserved glyphs are canonically
completed, with their factorial multiplicity counted. Unused letters retain
all legal h values and their multiplicities. These completions do not change
the decoded packet. They are not exact-original-key recovery claims.

Each search node keeps concrete site-to-initial-origin permutations and a
cursor for every body, shared assigned N values, and shared h domains. It also
keeps the full 1110 reset-prefix circuit, including origin domains, source-rank
domains, action domains, shared glyph domains and exact naming matching. Equal
ciphertext prefixes can share a circuit node: with an injective naming and bank,
the deterministic decoder must give them the same source and next action.
Bodies with different prefixes remain independent except for their N and h.

Lookahead is exact constraint propagation, not exact solution enumeration. The
1110 endpoint equalities and observation disjunctions are retained. The added
element relation is action=h[source]: a source rank survives only if its h domain
intersects the observation action domain; the action domain is intersected with
the union of these supports. If the source domain is a singleton a, h[a] is
intersected with that observation's action domain. The shared naming domains
also undergo the same perfect-matching support test as 1110. Every deletion is
supported by a necessary relation of every complete legal key. No relation
assumes two unrelated bodies use different maps. This global circuit provides
multi-body future lookahead even before a concrete body reaches those clocks.

Concrete advancement scans every body until its next unresolved naming or action.
A known glyph has exactly one physical site; failure to lie in the bank rejects
the branch, otherwise its letter is fixed. A singleton h advances the exact
physical permutation and constrains that circuit observation to the fixed letter
and action. This repeats with lookahead to a fixed point. Among remaining
frontiers choose the smallest local clock, then body index. At a first unresolved
glyph, branch over every unused current bank origin allowed by its glyph domain.
At a first unresolved letter action, branch over every allowed h[a]. Branches are
disjoint and exhaustive. They introduce no language preference or answer input.

A complete leaf has consumed every ciphertext cell; independent literal physical
reencryption must reproduce every body. Complete counts include the canonical
unused-entry multiplicities. EMPTY requires exhaustive search with zero leaves;
a time, node or output cap returns CAPPED/UNKNOWN and never EMPTY. Knuth random
path estimates are stochastic diagnostics, not proofs or upper bounds; truncated
paths are labeled and cannot certify affordability. The map-unshared mutant uses
the literal 1110 U circuit, permitting independent node actions, and is expected
to reproduce its OPEN/DEAD relaxation, not the complete legal key set.

KCLASS1106 also has a shared hidden map and naming, but sends a symbolic sparse
swap circuit to a general SAT solver and tries to obtain witnesses. KSHARE uses
concrete deterministic prefix advancement, explicit first-appearance branching,
the 1110 unary-origin/matching domains, and the shared-map element propagation.
The selected shared-endpoint transpositions differ from 1106's named disjoint
extensions. Neither slow mixing nor this change proves the new search affordable.
Reduced exhaustive all-map/all-naming comparisons and proved faults are required
before any full-size pilot; failures terminate the step without Eye access.
