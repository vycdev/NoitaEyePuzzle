# Step804 specification and mathematical target (before rehearsal/pilot)

Start 2026-11-01T06:29:43Z; deadline09:29:43Z; delivery reserve starts08:59:43Z.
Only synthetic finite inputs. This is a complete checker with an honest diagonal
scan term, and a separate sound-subset interface. No population or recovery work.

Inputs are finite ASCII strings: B bodies, bases, synthetic books, ordered donor
writes (body,start,book,book-start,length,donor-ID), plus an explicitly pinned
provenance mask. A donor ID must always name the same book interval. The full
unclipped write must lie in its book; physical writes are clipped to the body.
Negative body starts are allowed. Reconstruct the last surviving write and exact
body bytes. A known provenance token must equal that reconstruction. A masked
token stays UNKNOWN even if the supplied plan provides a possible reconstruction;
the checker does not promote withheld metadata to authenticated knowledge.

An island is a maximal contiguous final provenance interval with constant
write, donor, book and affine column/coordinate (or one known residual role, or
UNKNOWN). Islands partition every position. Literal and provenance evidence are
different: equal letters cannot authenticate donor names or last-write metadata.
SHA256+size authenticates exact file bytes against the supplied immutable manifest
(conditional on the hash assumption); canonical case hashes bind newly generated
certificates to independently located inputs. No self-supplied hash is a trust root.

For i<j and delta!=0, scan D=[max(0,-delta),min(n_i,n_j-delta)).
A maximal equal run [e,f) is bounded by a mismatch or D endpoint on each side.
It qualifies iff f-e>=T=L+s, then retains [e+s,f). Thresholding precedes left
trimming. A certificate must list **all** qualifying maximal runs, not merely a
list of valid equality intervals. Full verification reconstructs this list by
scanning every diagonal, including all residual letters. It compares canonical
lists exactly, so omitted, extra, duplicate, split/nonmaximal or shifted runs fail.
Every retained aligned position is an edge; zero offsets never enter this graph.

Final same-donor/equal-column affine intervals of untrimmed length>=T provide F
after their own left trim. All remaining literal edges have priority C (same
donor/column), B (different donor, same book coordinate), O (other literal), U
(either provenance unknown, tested first). F cannot contain a masked endpoint.
Each forced component, **including every isolated position**, is a block with
weight exactly its distinct position count. Canonical blocks partition [0,P).
For each non-F position edge keep one labelled incidence link between its two
blocks, including loops and parallel links; retaining the original position IDs
makes absence and duplication checkable. H counts these links, not just distinct
block pairs. Weighted incidence components must expand to the literal components.

Contraction proof: an F-path stays in one block. A literal path projects to a
walk of non-F links between blocks. Conversely lift every link and connect its
endpoints inside their F blocks. Thus connected blocks correspond exactly to
literal components. Disjoint whole-position coverage proves component weight is
the sum of its block weights. Isolates cannot be dropped even when they contribute
zero to R,J: a later link can attach them. R is total weight of components>=2;
J is their count; largest is maximum weight, or0 for the empty nonsingleton set
(historical max(1,largest) is separately recorded). Exact weights are mandatory.

Context proof: for a nonempty equal island I=[a,b), take maximal left/right
literal extensions alpha,beta in D. Absence of internal mismatches makes the
unique containing maximal equality run [a-alpha,b+beta). I is inside a detected
untrimmed run iff delta!=0 and b-a+alpha+beta>=T. Its retained intersection is
[max(a,a-alpha+s),b), empty if its lower endpoint>=b. An admitted short donor can
be wholly trimmed; left context can restore a long donor's previously trimmed
prefix. Clipping and unequal overwrites change the final islands; equal overwrites
can change provenance without changing literal runs. The implementation finds
extensions from the containing diagonal equality segment, without repeatedly
rescanning a long context for each island.

R/J/largest need the position/block graph. M requires separate diagonal support
intervals and is not determined by components. Reduce intervals at (i,j,delta)
only on **positive** overlap: touching endpoints do not merge. Final complete
maximal-run intervals are already disjoint on each diagonal, hence M=K, but this
does not hold for arbitrary overlapping supplied subset intervals. Intermediate
category supports are maximal contiguous selected positions before the declared
strict-overlap reducer. Category increments are descriptive and order-dependent.

Complexity variables: P=sum body lengths; B=number bodies; K=qualifying maximal
literal intervals; E=expanded retained position edges; V=all forced blocks; H=all
non-F incidence links; W=number of actually clipped written characters; A=encoded
input length (including books, bases, plans and metadata); Z=encoded certificate
length. Q=sum(i<j)(n_i*n_j-min(n_i,n_j)), exactly the nonzero-offset aligned pairs.
There are at most (B-1)P nonempty diagonal traversals; call this D0. All counters
use nonnegative integer words wide enough for the finite input.

The claimed algorithmic bound is

    O(A log(A+2) + W + B^2 + D0 + Q + N log(N+2) + Z),
    N=P+K+E+V+H; storage O(A+P+K+E+V+H+Z).

This is a conservative deterministic comparison/word-RAM bound, not O(K).
Input hashing/byte reads are O(A+Z); donor-ID interning/sorting and plan validation
are charged to A log(A+2). Reconstruction is O(P+W) after plan preprocessing;
loop only over the clipped ranges, never an enormous off-body write. The diagonal
algorithm makes exactly Q literal character comparisons. Constant-pass provenance
scanning and equality-segment indexing cost O(Q+D0); no repeated long extension.
Qualifying forced/context intervals are O(E): charge each to a distinct admitted
position on its diagonal (disjoint donor islands). Their edge expansions are O(E).
Sorted edge intersection/label assignment costs O(E log(E+2)); DSU uses union by
size, with height<=log2(P), so O((P+E+V+H)log(P+2)), without a hash-table hypothesis.
Canonical component/edge/interval sorting fits N log(N+2); all-position block and
weight output costs O(P+V+H+K+E) words. Direct index arrays handle positions and
block IDs. M sorting costs O(K log(K+2)). JSON/renderer comparison costs O(Z) after
canonical output. Python big-integer/string bit costs add their usual digit/ID
length factors; measured fixtures use short IDs and machine-sized integers.
The reference is intentionally slower: reverse-write reconstruction costs O(P*C)
for C plan entries, window comparison O(Q*T), and Ew retained window-edge emissions
cost O(Ew), Ew<=Q*L. Its independent donor-context left/right rescan has the safe
worst-case bound O(Q*P); its BFS/sorting is charged separately as above. This is
not part of the fast claim. Primary masked-letter bounds use two diagonal Boolean
scans O(Q+D0) plus their own lower/upper expanded edges; independent masked bounds
pay O(Q*T+Ew). These are reported separately, never hidden in the known-byte claim.

Proof of completeness at the residual stage: diagonal domains partition all
cross-body aligned pairs. The scanner compares every position and emits exactly
the maximal contiguous true segments of length>=T. A qualifying omitted residual
run therefore appears in the freshly built list and cannot pass canonical equality.
This is a complete proof with a quadratic scan term, not an output-sensitive
general speedup. No quadratic lower bound for *all* possible indexed algorithms
is asserted. Pure O(K) is impossible: K=0 on two arbitrarily long all-A/all-B
bodies, yet inputs and all P singleton blocks must be read/output. For T=1 an
unread adversarial changed byte can create a nonzero-offset match, proving an
Omega(P) character-query worst case even without block output. An interval-only
format has a stronger obstruction: a true supplied donor run can coexist with an
omitted disjoint residual run; checking only listed intervals certifies no absence.
We will independently construct and serialize that witness before the pilot.

Sound-subset product: verify every listed interval's bounds, nonzero offset,
letters, original T eligibility, trim and optional maximality, but do not assert
no omissions. Its graph is a subgraph. It gives lower bounds only for R and
largest; J and M of that subgraph are exact only *for the subset*, not endpoint
bounds on the complete graph. No upper bound or exact-completeness field may be
set. A forged promotion reaches FAILED_CONTROL. Even all valid maximal listed
runs do not imply completeness without the diagonal scan or another proved index.

UNKNOWN provenance leaves the known-byte literal graph exact, classifications U
and native metadata status incomplete. With those bytes independently withheld,
the lower graph requires every equality in a T-window known; the upper unions
individually feasible windows (independent unknown positions). These bound R and
largest only; possible edges need not be simultaneously realizable. No24 is an
additional separate constraint; periodic native failures and overwrite/append-only
limitations are not changed by a successful theorem check.

Prospective stages: specifications<=40min; implementation/rehearsal<=30min;
pilot<=15min; main<=55min; delivery<=40min, all within the overall180min cap and
30min reserve. The frozen main list will be exactly16 supplied native certificates
and k=1,2,4,8,16,32 at L24,s0/3 in 801's stated family. Rehearsal exercises all
required mutants, actual matched native controls and every finalizer branch before
freezing. Pilot k1/2 plus matched controls precedes main, uses a factor2 forecast
for checker+reference+empty rebuild and measures cold setup separately. All pilot,
main and empty-rebuild CPU together are capped600s, a stricter inclusive cap than
scaling alone. No changed family, threshold or subset after the pilot.
