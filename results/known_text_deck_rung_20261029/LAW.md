# Identifiability and certificate conventions

All functions map sites to sites, except the initial deck `D`, which maps sites
to distinct ciphertext labels. A letter emits `D[r[a]]` and updates the deck by
right composition with `U[a]=S*T[a]`. Every message resets to the same `D0`.

Relabel sites by `g(p)=D0[p]`. Then `D0'=id`, `r'=g*r`, and
`U'=g*U*g^-1`, `S'=g*S*g^-1`. This is a bijective change of coordinates, with
83! equivalent names. It preserves cycle type, transposition count, reader-bank
conditions, and every prediction. Fixing `D0=id` supplies no planted component.
Original generating swap order is additionally non-unique; the solver returns a
legal tuple, not a claim to recover the original ordered random transcript.

For a reset history `a0,...,a(t-1)` and current letter `at`, the output is

`D0 U[a0] ... U[a(t-1)] r[at]`.

The solver follows the observed card using inverse actions. Between times `t`
and `t+1`, its site changes by `U[a(t)]^-1`. For each card only the path through
its last observation is needed. Shared plaintext prefixes share exactly the
same path variables. Distinct prefixes are distinct **histories**, not a proof
of distinct hidden physical states. The918 nonduplicate observations therefore
give an upper bound of `918 log2(83)=5852.2862` output bits, not independent
constraints or a Shannon-information measurement.

Products of exactly m transpositions are precisely permutations whose minimum
transposition distance d satisfies `d<=m` and `d=m (mod2)`. Their number is
`sum_d c(83,83-d)`, using unsigned Stirling numbers of the first kind. This gives
77.88654 bits for m8 and140.47357 for m16, before reader/no-double conditioning.
The requested `12m` bits per letter describes ordered endpoint recipes and
overcounts commuting/repeated factorizations. Even the corrected sum with an
unknown shuffle and injective readers is an upper support count, not entropy,
a lower bound on observable behaviors, or an identifiability proof.

TC's crossing probability `.015673386` is strictly between0 and1. For any
41/42 partition and any shuffle S, the F-to-N and N-to-F crossings have equal
cardinality; pair their domain sites, undo those disjoint crossing swaps, and
the resulting permutation preserves regions. Extend that partial matching to
41 pairs. Thus every S has positive proposal probability. Every transposition
endpoint pair likewise has positive probability. Any distinct reader bank of
size27 or30 extends to41 F sites. An arbitrary initial deck is obtained by
choosing its F-site labels as favorites. Consequently TC's **legal support** has
arbitrary S and exact-m transposition products, plus universal no-double
legality. Its highly nonuniform prior can still matter greatly to search;
this solver does not turn prior probabilities into hard exclusions.

For the post-seal residual certificate, walk every output history backwards
from its reader through known planted U actions, recording each queried input
site to each letter action. If a replacement U agrees at all its queried sites,
induction down every recorded history proves all training outputs unchanged.
For a displayed factorization `U=S*tau0*...*tau(m-1)`, also walk these queries
through each transposition layer. When neither endpoint of a layer is ever
queried, replace its pair by any pair of unqueried sites. Keep only replacements
that preserve universal no-double legality. The modified exact-m factorization
is an explicit legal-key certificate; fixed left/right permutation factors make
distinct replacement pairs yield distinct final U actions. Alternatives at
different letters combine independently because every recorded query remains
unchanged. We enumerate one selected free layer per letter and multiply those
counts. Free-layer totals are not themselves counts of independent variables.

Initial deck sites never reached by any output dependency path can permute
their distinct labels, adding a factorial factor. Every reported class size is
a constructive lower bound at the planted key, conditional on its coordinates
and other supplied components. A zero lower bound in log2 units proves nothing
about uniqueness. These oracle certificates are not solver recovery results.

Training-equivalent keys need not predict another message. The displayed
alternative is selected lexicographically without using held-out accuracy,
then independently physically re-encrypted and evaluated. A differing held-out
prediction directly disproves prediction identifiability for that training
packet; a matching one does not prove identifiability.

All-word functional equivalence is checked by BFS from all synchronized reader
pairs, closing under simultaneous U actions. There are at most83^2 pairs; all
must have equal initial deck labels. This checks all reversed action words,
which are also all finite words. Functional equivalence is stronger than merely
fitting the training ciphertext. Nonexact held-out predictions receive no rung
credit without this certificate. The primary success rule also accepts exact
held-out prediction with a legal exact training fit, as requested.
