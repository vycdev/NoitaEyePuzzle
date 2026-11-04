# Middle-out exact puzzle engine

For each nominal action keyword, choose one supplied copied span as the anchor.
The initial search chart is its entering deck, not the reset deck. The free
local naming q_s maps public glyphs to sites in that chart. A forward track
starts at the copied span; the seed phase decodes its complete length. Every
plaintext occurrence in every supplied copy class shares one letter variable.
Supplied opening letters constrain those variables from the beginning.

After completing the seed span, a backward track starts at the anchor's left
edge and a forward track continues from its right edge. For a backward letter
a, the preceding ciphertext glyph must occupy

    F_current(U_a^-1(r_a)).

The previous map is F_current U_a^-1. This branches on letters, including
different letters which happen to share the same preceding emission site;
it does not assume that backwards decoding is injective. At the reset the
resulting map R identifies every other body's common initial deck in the local
chart. Fixed initial naming bindings are imposed as q_s(y)=R(q_initial(y)).
Other bodies then propagate from that common deck. Every active frontier is
checked for a zero domain; singleton domains propagate until fixed. A smallest
remaining letter domain branches, with reverse-frontier tie preference.

All forward and backward transitions use the same frozen per-keyword action
permutations. A27 A4 consumes the pinned991 table, A30 A4 the pinned993 table;
the reduced and wall controls use the native pinned CL equation. Naming and
its inverse are both maintained, enforcing an injection at every assignment.
The keyword domain is an explicit Cartesian product, enumerated in order.

At a leaf, q_initial=R^-1 q_s. Unobserved names are completed in ascending
**initial** sites, not ascending local sites. Complete reduced censuses enumerate
all these permutations. No language score, corpus, answer, preferred key or
plaintext apart from the serialized crib and copy predicate enters the search.
Every emitted witness contains its complete physical key and all plaintext.

Completeness follows by transporting each legal reset witness into the unique
chart of its anchor entering deck. At each forward step its letter is in the
enumerated domain; at each inverse step its previous letter is retained.
Every copy class and fixed binding is satisfied by that transported witness.
At the reset this chart converts back to its original naming. Conversely every
leaf has obeyed all physical transitions, common resets, naming injection,
cribs and supplied copy equalities, so conversion gives a legal witness.
Each complete key deterministically decodes its text, and uniquely determines
its anchor chart, so no key is lost or spuriously duplicated by the chart.

Without copy equalities this answer set is identical to981/991. With them it
is exactly the equality-conditioned subset. The controls compare full tuples
(keyword,naming,plaintext), rather than merely witness counts. Exhausted zero
means EMPTY; a clock cap means UNKNOWN. A cap or witness limit never proves
absence. Search telemetry separates seed, bridge, and reset-connected nodes.

This seed-first ordering is the tested implementation. It does not propagate
unknown prefix products symbolically into an unfinished seed. A cap here
cannot exclude stronger simultaneous formulations or the cipher family.
