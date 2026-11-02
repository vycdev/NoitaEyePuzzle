# Frozen order-aware opening priors — step912

Frozen before any new Eye-topology price or sampler draw. The full labelled
opening topology is Eye-exposed and known while these laws and orders are
written. This is a retrospective menu price, not a claim of independent
prediction. Five laws, three orders: every choice pays log2(15) bits. Only
RECENCY_COPY has a parameter: alpha on [0,1,2,4], charged log2(4)=2 bits at
all four values, including alpha=0. The other four laws have zero parameters.
No parameter, order or law is added after this freeze. mu=12 and the nine
lengths are held at909's exposed values and are not new fitted parameters.

Body indices use909's framing length vector: 0..8 in the published interleaved
order E1,W1,E2,W2,E3,W3,E4,W4,E5. The code copies bind the same index-labelled
tree. The orders are PUB=[0,1,2,3,4,5,6,7,8], EAST=[0,2,4,6,8,1,3,5,7], and
WEST=[1,3,5,7,0,2,4,6,8]. EAST/WEST preserve each side's number order. The
true side-pair partition is {0,1},{2,3},{4,5},{6,7},{8}. These are named
public ordering conventions, not permutations optimized by a search.

## Complete laws and writer accounts

1. **RECENCY_COPY(alpha).** Visit labels in the named order. The first body
is original; body at position j chooses an earlier body at i with probability
(j-i)^(-alpha) divided by the sum over i<j. Draw an independent support-zero
Geom(mean12) copy length, cap it at min(endpoint lengths)-2, and inherit all
other pair depths by the minimum-along-parent-path rule, exactly as GL_COPY.
A writer drafts each new version from an earlier version, preferring recent
drafts as alpha rises. Tied copy lengths make multifurcations. This is a
normalized parent/length product pushed forward onto labelled depth trees.

2. **INTERVAL_BATCH.** Keep the named order. Recursively, a consecutive block
of size2 or3 becomes a star; a singleton is a leaf. For n>=4 choose arity2 or3
with equal probability, then choose uniformly one of the C(n-1,k-1) sets of
cut positions and recurse on the k nonempty consecutive children. A writer
first groups consecutive drafts into two or three topics, then subdivides
large topics; two or three short final variants share one opening. This is
an interval hierarchy with no selected split position or group size.

3. **ADJACENT_BATCH.** Independently fair-swap each disjoint consecutive pair
of positions (0,1),(2,3),(4,5),(6,7) of the named order, leaving position8.
Then use INTERVAL_BATCH's recursive rule. A writer keeps neighboring drafts
together but may write either one first; larger topics are divided in batches.
All sixteen latent orientations are integrated, including multiplicities
when they yield the same unordered labelled topology.

4. **EW_BATCH.** Form the four East/West pairs and final singleton above;
order these five units by first appearance in the named order. Fair-orient
each two-body pair independently; concatenate, then use INTERVAL_BATCH's
rule. A writer prepares corresponding East and West versions together, while
larger topic batches are assembled around these small drafting units. The
three declared orders induce the same unit order here; their duplicate
prices are disclosed and do not receive a reduced menu charge.

5. **EW_PREFIX.** Use EW_BATCH's paired draft order. For n<=3 use a star
(singleton a leaf). For n>=4 choose b uniformly from {1,2,3}. The first b
bodies are either one child clade or b separate singleton children, with
probability1/2 each when b>=2; for b=1 there is only its singleton child.
The remaining n-b bodies are one child. Recurse on every nonsingleton child.
A writer peels off a short introductory batch from the remaining draft list:
that batch may itself be one related topic or several independent variants.
The remaining list is developed in the same way. Equal latent outcomes must
be summed; the b=1 branch must not be counted twice.

For laws2–5, after the topology draw, let h(node) be its maximum number of
internal edges to a bottom internal node (bottom h=0). At the root draw
Geom(mean12), and below it draw parent_depth+1+Geom(mean12). Cap each at
min(lengths of descendants)-2-h(node). This ensures strictly increasing,
legal fork depths for every sampled topology. All36 pair depths are the
LCA depths. These depth laws are independent of the topology construction,
so conditioning on full topology leaves this depth generator unchanged.
All capped tails retain their entire probability. This completes each law
over labelled trees *and* fork depths, including the endpoint bounds.

## Exact prices, controls and nulls

Marginalize every legal fork depth in RECENCY_COPY by independent fork DP;
sum each recursive law's compatible split histories and all sixteen pair
orientations. The full labelled topology includes clades and multiplicities,
not its exposed numeric depths. Price=-log2(probability)+log2(15)+parameter
bits; a zero support probability has infinite price (JSON null with a reason).
Report all24 law/parameter/order settings, plus per-law minimum prices.
Normalization is a full finite recursive/latent row-sum calculation to1e-9,
including capped depth-tail sums, not a fitted scale factor.

For each setting use an independent2^18-draw ranking sample to select the
fifty most frequent observed topology bins, then a fresh2^22-draw sampler
check of those exact-probability bins plus their residual bin. This avoids
selecting goodness-of-fit bins on the tested counts. If a distribution has
fewer than50 support points use all of them. Pearson chi-square p>=.01 is
required separately for every setting; any failure takes precedence as
FAILED_CONTROL, without reseeding or tuning. Sampling includes depth trees;
chi-square bins intentionally marginalize depths. Also test depth-tail and
parent normalization, GL_COPY909 replay and faults: an omitted normalization,
a dropped orientation multiplicity, and ignoring the named order. Exact
pricing is compared with independent code, and independent capped-depth
probabilities are checked. No cipher/key RNG choice is graded.

Enumerate all distinct relabellings of the same unordered Eye shape for every
setting. Report strict-less, equal, greater probability counts and inclusive
percentile100*(less+equal)/N: high means the exposed labelling is favored.
Zeros remain in this matched shape null. Also report support count and total
shape mass, to distinguish cheap shape from favored labels. Finite enumeration
is exact in coverage; floating comparisons are independently checked, with
high precision used when necessary to resolve near ties.

## MAPW arm freeze and labels

Select the minimum *total* price, ties by law list order, then alpha grid order,
then order list order. If its total exceeds20 bits, skip all MAPW stages. If
at most20 bits: keep909's source factory, source retry rule, null packer,
metric, lengths, balanced EN/FI book schedule and frontier threshold4
unchanged, calling the byte-exact copies. ArmA samples that law's depths
conditional on the full topology; armB samples its trees unconditionally
(report-only). If RECENCY_COPY wins, use exact connected-clade parent/depth
DP to sample its conditional trees, rather than approximate rejection.

Fresh baseline512/source via unchanged906 TGEN_DGEN path. ArmA pilot256/source
is a construction check only. Fresh main1024/source forA andB, and1024 paired
structural nulls/source for *both* arms (B remains report-only). Fixed streams
seed(912,stage,arm[,source,index]); trees shared between C1/G3L, independent
text/null streams. Never select or redraw a tree on MAPW; unchanged source
retries hold that tree fixed. Save all rows and latent construction receipts.
Recount at least16 balanced rows in each source/arm/pilot/baseline/null cell,
and every passing mainA row by separate C++ code. Rebuild all tables/labels
from saved rows. Replay provenance, every exact LCP, frontier and legal depths.

Fixed labels: validation failure or any graded null count>2/1024 gives
FAILED_CONTROL; construction impossibility after bounded logged repairs gives
BUILD_BLOCKED; genuine time/data/rule blockers give INCOMPLETE. Otherwise
ORDER_CHEAP: minimum price<=12 and armA beats baseline on both sources by
one-sided Fisher p<.01, with nulls<=2/1024. ORDER_CHEAP_SCOPED: same price and
one source only. ORDER_DEAR: every setting>=20 bits. Otherwise ORDER_PRICED.
Planner weights are not applied. The late card is untested. These laws and
orders were written after seeing the tree (the menu term charges this declared
menu only, not all historical or unenumerated design freedom); the frontier
rule, MAPW clauses and lengths are also Eye-exposed. No unknown plaintext,
actual ciphertext, data/derived/messages.json or private fixture is accessed.
