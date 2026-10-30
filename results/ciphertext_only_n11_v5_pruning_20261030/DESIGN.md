# Exact source-support pruning

The separate v5 source includes the unchanged v4 physical search and adds
`support463` immediately after physical advancement. It receives only the
ciphertext packet's frozen source parameters. Branch ordering, random base
draws, action normalizers, action weights and reset semantics are unchanged.
The source rejection cites the permanent base and every currently assigned
action. This conservative reason cannot justify an unsound independent-child
backjump: every completion preserving those assignments preserves the rejected
decoded prefixes. Unused action entries remain marginalized exactly as in v4.

For the frozen source, every term of the source marginalization is a product
of nonnegative rational factors. Both background noise factors are strictly
positive. For columns zero through five, the check enumerates the surviving
block-edit child alternatives and tests whether some base letter and injective
fork-child assignment satisfy the deterministic observed cells. It also tests
the prescribed pairwise first-divergence tree. For the later columns, all
background cells have full support; the only hard constraints are equality of
the four copies of each motif token, after exempting the possible block-edit
cell at column six. Every allowed motif length, both start sites, and all
three possible final block-edit children are searched. Unknown cells impose
no equalities. These tests use integer indices, exact equality and Boolean
existence only; there is no floating zero threshold.

If a prefix fails, every complete extension fails each allowed latent source
choice and therefore has exactly zero rational source likelihood. Conversely,
every positive-source full text has at least one latent witness, which remains
feasible on every one of its partial prefixes. Thus no positive-source physical
class or any of its key contributions is removed. At unlimited search effort,
v4 and v5 have the same positive-source class set and the same class prior
mass on that set. Multiplication by the unchanged exact source likelihood,
normalization with Fraction arithmetic and the same global-alignment ball
rule yield the same exact posterior and selected balls. This is an unlimited
catalogue statement; equal time budgets can sample different base sets.

The frozen source is invariant under any one global permutation of its letter
alphabet. All the pruning predicates depend only on equality or inequality.
Consequently they already integrate the anonymous alignment without choosing
or fixing any new letter names. Physical labels and letter names are separate.

Supported geometry is deliberately checked at load: nine bodies, alphabet at
least three, maximum opening five, source columns zero through six unchanged,
and nonoverlapping repeated motifs. This does not assert correctness for a
different source model. The exhaustive tiny controls range over all reader
subsets containing the first ciphertext label, all legal class regions and
every base permutation; effective action recipes are fully marginalized.
Their rational TC base weights, action masses and legal normalizers are
reconstructed independently in Python. Every returned witness is replayed
with the independent physical scatter implementation.
