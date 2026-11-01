# Step807 exact indexed contract and prospective domain

Start UTC 2026-11-01 07:27:00; hard end 10:27:00; delivery reserve begins
09:57:00. One serial, childless scientific worker; one-thread libraries. The
sum of all own science-worker inclusive user+system CPU, including controls,
pilot, main, empty rebuild, cold imports and unsuccessful attempts, is capped600s.
No new source population, source draws, Eye bytes, census or recovery experiment.

The inputs and semantics are exactly804's authenticated sixteen801 native cases
and twelve scaling inputs k=1,2,4,8,16,32 at L24,s0/3. Resolve exact paths through
804 DOMAIN_FREEZE and verify its pins and INPUT_ALLOWLIST; never scan results for
inputs. Additional binary/adversarial units below are exhaustive instrument tests,
not source samples. Metadata UNKNOWN is never authenticated from matching bytes.
All final last-write, donor-ID/column, category priority U/F/C/B/O, strict-overlap
M, original-left trimming, full-position forced blocks and labelled incidence
endpoints retain804's definitions. SUBSET remains lower R/largest only.

## Algorithm and exact enumeration theorem

Let P=sum n_i, B=body count, K=number of qualifying maximal literal runs,
E=sum(run length-s)=number of retained position edges, V=number of all forced
blocks including isolates, H=number of non-F labelled position incidences.
Let A=encoded input length, W=actually clipped written characters, Z=encoded
certificate/output length, n=P+B, N=P+K+E+V+H, T=L+s, and
U=sum(untrimmed qualifying run lengths)=E+sK. L>=1 and s>=0 are input parameters.
Q=sum_{i<j}(n_i*n_j-min(n_i,n_j)) is804's comparison count, for comparison only.
All byte coordinates and counts use sufficiently wide integer words. Encoded
ID and Python integer bit costs add their usual digit-length factors.

Concatenate the ASCII bodies, each followed by its OWN distinct separator outside
the byte alphabet (including the last/empty bodies). Retain owner, local position
and remaining-body-length arrays. Prefix doubling with comparison sorting builds
the suffix array in O(n log^2(n+2)) time and O(n) auxiliary array space. It performs
at most ceil(log2 n) sorting rounds, each on n constant-size rank pairs. Adjacent
suffix LCPs are built by Kasai's carried-prefix algorithm in O(n) symbol tests:
the carried value decreases at most once per position and increments at most
2n times, with at most n failed tests. Sparse-table range minima cost O(n log n)
time/space. LCP of distinct suffixes is the minimum adjacent LCP between ranks;
two overlapping power-of-two ranges return that minimum in O(1).

Split the suffix array at every adjacent LCP<T. In each resulting bucket retain
only body suffixes with at least T body bytes remaining. Sort those occurrences
by body identity and local coordinate, then group by body. Enumerate Cartesian
products ONLY between distinct nonempty body groups. Define **C** as the sum of
these product sizes across buckets, including zero-offset and left-extendible
pairs. Same-body pairs and short matches are NOT enumerated. Count skipped
same-body pairs arithmetically from group sizes. Group construction/sorting costs
O(n log n); every visited group pair emits at least one candidate, so the group
pair loop costs O(C), with no hidden B^2. C is not K. Buckets are equivalence
classes for the length-T prefix: all pairs in a bucket have LCP>=T and no pair
in distinct buckets does. No length-T slices or comparisons hide in enumeration.

Body-group order orients every candidate uniquely to i<j; put delta=q-p and reject delta=0. Reject if p,q>0 and their preceding body
bytes agree. Otherwise query LCP length ell, emit (i,j,delta,p,p+ell), then trim
to [p+s,p+ell). No suffix rank order restriction is imposed on relative body
starts; negative and positive delta both occur. No overlapping occurrences are
suppressed. An empty body supplies no candidates.

Soundness: a candidate's T-prefix equality establishes eligibility. LCP establishes
every equal byte and the first mismatch or body boundary on the right. Distinct
nonmatching separators prevent crossing ANY body boundary; the body-remaining
assertion checks this invariant. The preceding-byte rejection establishes left
maximality, treating either body's start as a boundary. Thus every output is
precisely one eligible maximal equality run with nonzero offset.

Completeness: take any maximal equality run of length>=T on any allowed diagonal.
Its two original left endpoints have equal T-prefixes, hence occur in the same
bucket in distinct body groups. Their pair is enumerated, the offset test does not reject it,
and left maximality prevents the preceding-byte rejection. Its LCP is exactly
the run length. Duplicate elimination: each occurrence is in exactly one bucket,
each cross-body occurrence pair is visited once, orientation is unique, and a given run has
one left endpoint pair. Other starts inside that run are rejected by the left
test. Repetitiveness changes C and E, never this argument.

## Complete downstream proof (no remaining Q traversal)

Reconstruct bytes and final provenance from the last-write plans, validating
every known token; withheld tokens remain UNKNOWN. Every same-donor/equal-column
segment is an equality segment because a donor ID has one immutable book interval.
Consequently a forced segment of length>=T lies inside exactly one qualifying
literal run. Likewise a context segment with eligible literal extension lies
inside a qualifying run. Segments in shorter literal runs produce no forced run
or eligible context output and may be skipped. Scan ONLY the untrimmed U positions
of emitted runs, splitting on same donor/affine column failures. This visits at
most2U provenance pairs (a failed segment boundary can be tested twice).

If [a,b) is the containing literal run and [c,d) is a maximal donor segment,
alpha=c-a, beta=b-d, so its retained intersection is [max(c,a+s),d), with empty
intersections counted but not emitted. Emit a forced run iff d-c>=T and trim
from c+s, independently of the literal trim. This is exactly801/804's context
criterion and forced-run rule. A donor segment cannot cross a literal mismatch
or boundary; starting the provenance scan at a therefore cannot truncate one.
Metadata fields write/book need not stay constant inside a same-donor segment:
the segment criterion remains donor plus affine column, just as804. Islands
are independently output with their full write/book/affine labels.

Expand literal/forced retained intervals, sort exact position endpoints and
assign priority U,F,C,B,O. Forced edges are a subset of literal edges. Union by
size gives logarithmic-height DSU. Output every forced block, including isolates,
its weight and every non-F link with original endpoints (loops/parallel links
retained). A literal path projects to a block walk; each block walk lifts through
F paths. Thus weighted incidence components expand EXACTLY to literal components,
and weights add because the blocks partition all P positions. M separately uses
the strict-positive-overlap interval reducer; it cannot be inferred from R/J.
Graph sorting, DSU, islands, context and output materialization are charged below.

Deterministic full-validator time is

    O(A log(A+2)+W+n log^2(n+2)+C+U+N log(N+2)+Z), U=E+sK.

Space is O(A+n log(n+2)+U+N+Z), conservatively; runs need K, not U storage.
Final expansion includes E edges, V blocks, H links, all P position memberships,
weights and component lists; Z must pay their encoded bytes. Candidate enumeration
is streamed and uses no C-sized output array. Sorting K runs and provenance/context
lists fits O(U+N log(N+2)): disjoint donor segments in runs number<=U, while each
emitted nonempty context segment contains a distinct retained position and thus
their total count<=E. Entirely trimmed segments are counted in U. Forced runs
number<=E as well. Graph forced-edge expansion<=E. Input interning/reconstruction
cost O(A log A+W). No body-pair provenance, forced-edge discovery or extension
scan over Q remains. Canonical verification reconstructs this pipeline a constant
number of times. An INDEPENDENT oracle is deliberately slower and not included
in this validator bound: bounded window enumeration and BFS have804's explicit
Q*T/window-emission and reverse-write/context-rescan costs.

The explicit Q term is removed, but this is NOT a universal subquadratic or
O(K) result. A strict-improvement family is two length-m disjoint-alphabet bodies
A^m and B^m, with fixed L,s: no bucket contains two body groups, so C=K=E=0,
W=0, Q=m^2-m. Full singleton output has O(P log P) encoded bytes and the bound
O(P log^2 P) is strictly below Q. Many same-body pairs are skipped in constant
work per group even on arbitrarily repetitive bodies.

A further discharge is possible without hiding C: define C0 as enumerated
zero-offset candidates, and Z0=sum_{i<j}min(n_i,n_j). Every other candidate is
one length-T window start in a unique qualifying maximal run, so

    C-C0 = sum_runs(ell-T+1) = E-(L-1)K; C0<=Z0<= (B-1)P/2.

Thus the displayed candidate-inclusive bound is also bounded by the same
expression with C replaced by E+Z0. For fixed B and s, the full validator is
O(A log A+W+n log^2 n+N log N+Z), with parameter constants depending on s;
for variable s retain U=E+sK, and for variable B retain C0 or Z0. This does
not prove O(K): expanded E may be quadratic. The implementation still counts C,
C0 and all discarded left-extendible candidates explicitly. These bounds concern
the indexed validator; its slower independent oracle is separately budgeted.

For equal long strings with fixed T, C=Theta(P^2), K=Theta(P), and E=Theta(P^2)
already forces quadratic expanded output. For many shared short matches below T,
the threshold index avoids enumerating those short pairs. None of these timings
prove the bound. Pure O(K) is impossible even when K=0 because input and all
singleton blocks must be read/output. Truth-only subset certificates remain
insufficient for residual absence; this index establishes completeness separately.

## Frozen finite instrument domain (before any timing)

Binary domain: all63 strings over {A,B} of lengths0..5, all3969 ordered two-body
tuples, each at L in {1,2,3}, s in {0,1}:23814 complete graph evaluations.
Empty books/plans and residual metadata; native/overwrite controls supply metadata
coverage separately. Independent empty rebuild repeats all23814 units with a
window observer and BFS. Analytic counts are sum(2^l,l=0..5)=63;63^2*3*2=23814.

Four adversarial shapes, each at m=48 and192, L24,s0/3 (16 cases):
disjoint alphabets with long repeated bodies A^m/B^m;
all-equal A^m/A^m;
same-body-only repetition (AB)^(m/2) with empty and C^m bodies;
many short matches (A^11+B)^floor(m/12) and (A^11+C)^floor(m/12).
Pilot uses ONLY m48 plus scaling k1/2 and a real cold-start worker. No resizing.
Adversarial disjoint alphabets exposes skipped same-body repetition;
the improvement family above is established by proof, not by selecting timings.

Required pre-pilot chain: locator/hash, byte/provenance reconstruction, index,
categories, blocks/incidences, JSON, first-match finalizer, renderer, parser and
independent validator. Mutants include coherent whole-run omission, separator
crossing, skipped left extension, duplicate pair, zero-offset leakage, threshold
23/24 and trim3 errors, overwrite/provenance faults, dropped isolate/link and
count loss. Context-break and coordinate-break are supplied same-geometry pairs.
Pilot must reject omission/separator/boundary/graph faults through final reporting
and agree with the oracle. Factor2 CPU forecast covers frozen domains, full main,
distinct empty rebuild, cold startup and delivery; failure stops before main.

Decision precedence: FAILED_CONTROL; CONTROL_ORDER_MISSED; INPUT_LIMITED/INCOMPLETE;
INSTRUMENT_WEAK/PILOT_TOO_SLOW; INDEXED_VALIDATOR_COMPLETE; INDEXED_RUNS_ONLY;
PROOF_PARTIAL/FORMAT_OBSTRUCTION. Two native UNKNOWN_RESIDUAL rows stay incomplete.
No historical798 scope, counts or labels change. Five ranked ideas remain unbuilt.
