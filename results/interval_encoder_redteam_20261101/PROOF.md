# Owned derivation — step818

Derived 2026-11-01, beginning 10:36:22 UTC. This is a known-outcome
replication, not a blind trial. Before this derivation I read the task,
AGENTS, boot754, and the explanatory step816 note. No historical encoder,
decoder, summarizer, control implementation or catalogue was read. The sole
permitted implementation-boundary exposure before our seal is spec816.py:
literal domain/fixture recipes, transcribed into domain818.py. Historical
numeric observations in the note are known, not new measurements.

Fix integers a>=1, q=a+1, b=82, source order 0,...,a-1 and EOF=a.
The protocol constants include these orders and virtual previous label p=82.
There is no seed search, length field, delimiter or transmitted seed. A
variable alphabet, order, or initial p would need additional framing/cost;
none is variable here. Three public output permutations rename the WHOLE
rule, including p. They are covariant descriptions, not new mechanisms.

For each source symbol s, refine [L,U) to
[L+(U-L)s/q,L+(U-L)(s+1)/q). Append exactly one EOF, including for the
empty source. All intervals include the lower endpoint and exclude the
upper. An exactly equal right boundary is legal for cylinder containment:
[x,y) subset [L,U) iff L<=x and y<=U. The real point U itself is excluded.

For length m and integer k in [0,b^m), define C(k,m)=[k/b^m,(k+1)/b^m).
Choose the smallest m>=0 for which k=ceil(b^m L) satisfies k+1<=b^m U,
and choose that least k. The EXACTLY m base-b digits retain leading zeros.
This is the shortest leftmost contained cylinder, not an arbitrary point
inside the source interval. Refine with EOF before making this selection.

Termination: a length-n source's EOF interval has width w=q^-(n+1).
For b^m>=2/w, ceil(b^m L)+1<=b^m L+2<=b^m U. Thus a candidate exists
for every finite source, including endpoint alignments and empty words.
The algorithm is exact but has unbounded precision, memory and delay.

Let h=(n+1)log_b(q). Containment implies m>=h. Taking
m0=ceil(h+log_b(2)) proves m<=m0<h+log_b(2)+1. Hence
0<=m-h<1+log_82(2). This is a per-word bound, not a finite-data inference.
EOF contributes log_b(q); cylinder rounding contributes m-h. Compared
with a uniform-a symbol-only reference the law mismatch contributes
n log_b(q/a). The pre-EOF/EOF split is an emission schedule: the flush
also carries delayed source information and is not all coding overhead.

Before EOF, emit precisely the common base-b prefix of EVERY POINT of the
current interval. At depth r the containing cell index must satisfy
floor(b^r L)=ceil(b^r U)-1. This accounts for an excluded upper grid
endpoint. A nonzero-width interval eventually spans multiple depth-r cells,
so its point-common prefix is finite. Refinement nests intervals, so emitted
digits can never be withdrawn. Every eventual terminal cylinder lies inside
the current interval and therefore extends this emitted prefix. A cylinder
coarser than that prefix cannot fit inside the narrower terminal interval.
The iterator reads a single source symbol, refines, and yields available
digits before requesting another symbol. It never uses source length,
indexing, lookahead, pre-listing, or EOF before the iterator supplies it.
No bounded-delay, one-symbol-per-output, or equal-position claim follows.

Density/maximality is EXCLUDED. For binary q=3, immediate EOF is [2/3,1).
The open interval (.70,.71) is strictly inside this terminated leaf; no
other legal EOF leaf can lie there because no symbols follow EOF. Thus
legal future leaves are not dense in the parent interval, and a density
argument cannot equate the point-common prefix with the longest prefix of
canonical future codes. Even the chosen cylinder in a leaf leaves open
gaps. We assert only the point-common and extension guarantees above.

Map digit d in 0..81 to label c=d if d<p else d+1; update p=c.
Inverse: reject c=p or c outside 0..82; d=c if c<p else c-1.
These maps are inverse bijections between 82 digits and the 82 allowed
labels at each state. Applying any fixed output permutation to seed and
labels preserves that tree bijection. Thus no adjacent labels repeat.

Distinct source words have disjoint EOF leaves: the first differing symbol,
including one word's EOF versus the other's next source symbol, selects
disjoint children. Their chosen cylinders are disjoint. Base-b cylinders
are nested exactly for prefix-related digit strings (or disjoint otherwise),
so no two canonical code strings coincide or are prefixes of one another.
The rooted-tree exclusion bijection transfers injection and prefix freedom
to label strings for each fixed initial state/order.

The decoder incrementally inverts labels into a growing cylinder J, and
refines the current q-ary source interval only when all of J fits in one
child. It consumes another label if J straddles children. On a canonical
code every selected child is the true one, and by the final digit the
entire source and EOF can be decoded. It cannot hit EOF earlier: that
would give a shorter contained cylinder, contradicting minimality.
On reaching EOF require the digits to equal the canonical shortest-leftmost
choice for the recovered leaf; a single-body decoder also requires no
trailing labels. This rejects noncanonical padding, incomplete bodies and
arbitrary noncanonical contained cells. Some mutations ARE other valid
sources, e.g. binary empty's one-digit code changed to binary [0]'s code;
these are legal decodes, not universally invalid ciphertexts. Re-encoding
the decoded source and initial state must replay every label exactly.

For concatenation, reset arithmetic at EOF and carry the last label p into
the next body. Prefix freedom finds each body end without a length field,
and the inverse tree map with known carried p establishes sequential unique
decoding by induction. Every first label excludes that carried last label;
boundary no-doubles follows, even for empty source bodies. If p is reset
instead, two empty binary bodies produce equal boundary labels. Reset
concatenation is decodable with that convention but lacks boundary no-doubles.

Copied-block transport is false: binary block [0] emits zero pre-EOF digits
at reset, whereas after [0,0,0,0] that same block emits one (digit 0), since
[0,1/81) spans depth-one cells but [0,1/243) lies inside the first.
No fixed output-length or label-bijection transport theorem follows.
No flatness theorem for this stopped rational law, mod101 explanation,
natural-text law, actual Eye model, key recovery or recovery-gate credit is
asserted. All universal lemmas above are proved under their stated exact
arithmetic conventions; finite replication is corroboration only.
