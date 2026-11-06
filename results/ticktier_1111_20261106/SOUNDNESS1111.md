# TICKTIER1111 soundness, frozen before plants

For output index i in body b let T_i count earlier ranks in R and q_i=i+T_i.
T_0=0 and T_(i+1)-T_i is 0 or 1, forced by the emitted source rank.
The rank bank is injective and each chart is a permutation; its exact late switch
is by output index 49, never by q. The inherited 351 banks and body charts are
unchanged. L contains exactly the 341 retained 1105 members. Optional W contains
the same original 351 banks under R={space} and R={space,e}, without quotienting
or fitting a new source order, and must pass the declared synthetic screens.

An observed glyph g has a physical naming domain D_g. At position (b,i),
M_(b,i,x,c) is the exact set of integers k in [0,i] for which some rank of tick
class c emits physical site x at clock i+k. It is calculated directly from the
bank and inverse chart. Domains for T are sets (therefore stronger than bounding
intervals); every reported q interval is only their enclosing interval.

Tier A considers every same-glyph occurrence pair. For i<j in one body, endpoint
counts k,l are reachable with all other source emissions free exactly when an
emitting rank at i has class c and l-k-c lies in [0,j-i-1]. The implementation
stores these exact endpoint relations as bit-set shifts and unions rather than
allocating all (q_i,q_j) pairs. For single-class mutants the middle count is fixed.
Across bodies the histories reset independently, so endpoint reachability is a
Cartesian product. A physical site is removed only if no endpoint pair supports
it. Intersection over all occurrences additionally uses an exact single-glyph
automaton, with every other emission free. This is stronger than pair-only
intersection, and still necessary. Every adjacent distinct-glyph fact is treated
with its exact one-step clock relation and unequal physical sites, pruning only
sites without a witness at that pair. No post-switch no-double theorem is assumed.

Tier B repeats exact forward/backward body reachability using current D and T
domains. An edge (i,k)->(i+1,k+c) exists only if an emitting rank of class c has
physical site in D for the observed glyph. Nonobserved cells in core subproblems
admit every rank class that actually exists. Keep only edges and count values on
a complete reset-to-end path; intersect supported physical sites over every
occurrence. If only one source class remains, the edge forces/forbids the tick.
Adjacent distinctness is maintained at the fixed point. A complete perfect
matching on all n physical sites and glyphs checks Hall's condition exactly;
unused glyphs receive unrestricted domains and complete any injection. Matched
edges and edges in an alternating cycle are precisely the edges appearing in
some perfect matching. All other edges can be deleted. Forward/backward and
matching are iterated until no deletion, death, or time cap.

Induction proves soundness: every full puzzle witness starts in every initial
domain, follows a reachable endpoint relation and every body path, and supplies
a perfect naming matching at every iteration. Thus it survives each deletion.
DEAD is a necessary-condition contradiction. OPEN_RELAXATION merely survives
these tests; inconsistent pair choices, cross-body schedules and naming choices
can remain. It is not a legal key, nonempty exact census, readable source, or gate
credit. A timeout is UNKNOWN. Faults using supplied naming or a supplied source
prefix retain that extra premise explicitly; they do not support unknown-key
exclusions. The supplied-prefix version also fixes its literal emitted sites.

Finite controls compare against independent literal source/tick word enumeration
and every physical naming; each legal witness must retain its site/count values.
Slack is the number of empty exact packets still surviving the relaxation. The
tick-off mutant uses R empty, fixes all T_i=0, and reduces exactly to the static
1094 physical-domain intersections plus naming matching.
