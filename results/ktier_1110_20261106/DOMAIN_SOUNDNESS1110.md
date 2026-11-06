# KTIER1110 soundness and quotient

Write a deck as D:site->glyph and public actions as U0=C, Ui=tau_i composed C.
Each body emits D(bank[a]) then changes D to D composed U_h[a], resetting to D0.
The bank is injective. Equal ciphertext prefixes under one fixed h and D0 decode
to equal source prefixes, so a reset-prefix trie shares only necessary equalities.
Arm U permits an independent action at each trie node, a superset of every h.
Arm P uses exactly inherited parity (only actions0/1); no invented three-way parity.

Tier A tracks all initial origins reachable by one card under any past actions.
For every site its update is the union over all Ui; the native rotating sparse
update unions old endpoint domains simultaneously. Sequential union would add
slack and is not used. A glyph's initial origin belongs to every occurrence set.
Disjoint occurrence sets or an empty full intersection therefore forbid a key.
A Hall subset of glyphs with fewer possible initial sites also forbids any D0.

Tier B creates equality relations for each affected component under a shared
node-action choice. A choice survives only if every required old/new equality
has support. Each retained component value must have support under some retained
choice. Observation disjunctions retain source ranks whose selected origin meets
the shared glyph domain. A component is restricted by that observation only when
every supported rank selects that same component. Exact bipartite matching
retains all and only glyph-site edges supported by some perfect matching, using
alternating cycles. A complete physical witness supports every local relation and
is itself a perfect matching. Induction preserves it through every deletion;
finite decreasing domains terminate. DEAD is exact impossibility, OPEN remains
only a relaxation. No naming, source class census or readable text follows OPEN.

Translation T(x)=x-v conjugates C+1 to C+1, translates every transposition endpoint
and bank offset, and transfers D0 bijectively. Every unordered edge pair has an
endpoint; its lexicographically least translated tuple has endpoint0. Taking the
minimum over all endpoints is therefore complete and unique. For prime83 no
nonzero translation can stabilize a set of3or4endpoints: its orbits have83sites.
There are choose(choose(83,2),2)/83=69,741edge-pair orbits:3,321shared-vertex and
66,420disjoint. With82*83banks this gives474,657,246members. Edges/action slots
are unordered only because h is unrestricted; sorting actions must transport h.
Public parity distinguishes the first edge; P is evaluated on the ordered
representative only, so it is not used to exclude all physical edge orders.

Reflection R(x)=-x conjugates C+1 to C-1, not C+1. It can organize an equivalent
signed-cycle catalogue if the reflected orientation is retained, but cannot
remove a +1model here. The requested reflection reduction is thus inapplicable
to this fixed-direction family. Reflected edge pairs are retained unless they
already coincide under a translation. This preserves coverage instead of
silently excluding the wrong direction. Literal reduced coordinate changes test
both translations and the signed reflection equation.
