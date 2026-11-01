# Step808 independent contract, algorithm and obligations (untested)

Written before step807 scientific access or scientific evaluation. This is an
independent algorithm design, not a claim of completed implementation, measured
complexity certification, finite agreement or historical defect. The prescribed
metadata gate remains controlling. No omitted recipe is reconstructed from code.

## Semantics

Use finite ASCII bodies, books and base strings. Validate donor-ID consistency,
write/book bounds, clips and provenance-mask values. Reconstruct every position
by the last clipped write, retaining known residual roles and UNKNOWN separately.
Byte equality cannot authenticate provenance. Known supplied tokens must match
the reconstruction; masked tokens cannot be promoted by the plan.

Distinct body pairs i<j only, delta=q-p nonzero. Each maximal literal interval
[e,f) qualifies exactly when f-e >= T=L+s, and retains [e+s,f). The trim is
relative to the original maximal start, never a selected window or donor start.
F is generated independently by maximal same-donor/equal-column intervals of
untrimmed length >= T, then trimmed by s. Label each retained literal edge in
priority order UNKNOWN, F, same donor/column C, different donor same normalized
book coordinate B, otherwise O. Contract every F-component including isolates;
weight each by its distinct members. Each non-F link retains label, physical
endpoints and block IDs, including loops and parallel links. Weighted incidence
components must expand exactly to the full literal partition. R counts vertices
in nonsingleton components, J counts such components, largest is0 if absent.
M merges only positively overlapping intervals per body-pair and delta;
touching intervals stay separate. For the full maximal literal list M=K.

## Independent indexed design

1. Reconstruct bytes/provenance by clipped forward writes. Intern symbolic IDs
   by deterministic sorting. Concatenate bodies using distinct separator symbols
   outside the ASCII alphabet. Include one terminal symbol. Store body and local
   coordinates for every suffix position; separators have no body.
2. Construct a suffix array by rank doubling with comparison sorting, its inverse,
   and an LCP array. Form LCP clusters at threshold T. Every qualifying T-window
   start belongs to exactly one cluster; enumerate unordered distinct suffix pairs
   within each cluster. Charge every pair, including same-body and zero-offset.
   Discard same-body and zero-offset candidates explicitly. Canonicalize body
   order and offsets; reject starts whose preceding in-body bytes match. A maximal
   run contributes only its leftmost candidate; use LCP/RMQ for its right end.
   No extension loop may rescan entire untrimmed runs on every overlapping start.
   Sort accepted tuples, reject duplicates, apply trim only after maximality.
3. Provenance requires a separate index. For every known donor occurrence, index
   (donor-ID,column) positions with body/local coordinates. Enumerate equal-key
   cross-position pairs, counting same-body and zero-offset rejections. Sort their
   tuples by (i,j,delta,p); consecutive p values define maximal affine donor runs.
   These pairs are a potentially large quantity D, NOT automatically bounded by E
   when donor runs are shorter than T. This naive provenance index is therefore
   insufficient to establish the proposed full bound. A proved suffix/run index
   on provenance token streams, with its own candidate charging lemma, is needed
   to remove D. Do not silently declare the design fully certified.
4. A possible replacement for step3 is an independent suffix/LCP index over
   interned (donor,column) tokens, giving forced runs directly at threshold T.
   UNKNOWN and residual positions must use unique tokens so they cannot match.
   Classification then reads provenance only at the E expanded retained edges.
   This avoids scanning residual diagonals; its candidate accounting must include
   same-body/zero-offset token matches. No implementation/test is asserted here.
5. Expand E literal edges and forced edges, union by size, produce sorted member
   partitions, all forced blocks, weights and labelled endpoint links. Build and
   expand the incidence graph and compare partitions. Serialize canonical JSON;
   decision precedence, renderer, parser and separate validator all compare the
   complete semantic object, counts, classifications and table bytes.

## Literal oracle and empty rebuild design

A separate program reconstructs each position by reverse write lookup. Enumerate
all legal T-windows of distinct bodies at nonzero offset, compare each character,
and union their retained L-windows. Independently extend each successful window
left/right, deduplicate maximal runs, and reconstruct forced runs without the
primary index. Use adjacency lists plus BFS, not the primary DSU. Classify every
edge directly and construct blocks/incidence endpoints from the independent
position map. Start from an empty owned directory, with no primary objects or
cached certificates. This intentionally slower oracle is separately charged;
finite agreement cannot establish an unproved complexity lemma.

## Loop proof obligations fixed before testing

I1: suffix construction sorts all suffixes, including empty-body boundaries;
unique separators and local remaining lengths prohibit cross-body spill.
I2: threshold clusters enumerate every equal T-window exactly once and no other
cross-body T-window; same-body/zero-offset work is counted, not hidden.
I3: preceding-byte rejection leaves exactly one candidate per maximal run;
RMQ gives the exact end, original-start trim and both maximality boundaries.
I4: provenance index enumerates all/only forced maximal runs independently of the
supplied literal list. Omission of a residual run cannot remove surviving F
classification. UNKNOWN does not participate in forced proofs.
I5: expansion and classification cover exactly E edges; the forced subset is
contained in the literal set. Every physical position occurs in exactly one F
block, and each link carries its original endpoints and correct block IDs.
I6: path projection/lifting preserves components, isolates and distinct weights.
I7: strict-overlap reduction computes M independently of R-J.
I8: JSON, decision, renderer, parser and validator preserve complete counts,
missing/cap labels and precedence; no incomplete graph can be labelled exact.
I9: cold imports, preparation, two complete passes, control replay and all own
children count against600 inclusive CPU seconds; factor2 pilot forecast must fit.

## Cost argument and unresolved conditions

Let n=sum n_i, B=body count, A=encoded input bytes including empty bodies/books,
W=clipped written characters, K=qualifying maximal literal intervals,
E=sum(f-e-s) over those intervals, C=all unordered distinct suffix pairs in the
same T-cluster (including rejected pairs), C0=its same-body or zero-offset pairs.
For legal cross-body nonzero candidates:

 C-C0 = sum_runs (f-e-T+1) = E-(L-1)K.

Proof: a maximal equality segment of length r>=T contains r-T+1 legal T-window
starts. T=L+s and its retained edge count r-s. Distinct maximal segments partition
these window starts. This identity requires C to count each unordered start pair
once; it is false if C denotes character comparisons or all extension work.

The proposed C0<=sum(i<j)min(n_i,n_j) is false for this definition. Same-body
candidates alone on a single all-A body of length m, T1, number m(m-1)/2 while
the stated right side is0. Even with two bodies, a long constant body plus an
empty second body refutes it. If C0 counts *only* cross-body zero-offset pairs,
its bound is valid (at most min(n_i,n_j) per pair), but same-body candidates then
need a separate term or an enumeration algorithm that excludes them without
visiting them. Fixed B does not remove quadratic same-body work. This is an
analytic conditional counterexample to this design's C0 convention; step807's
actual definitions remain unopened and unaudited, so no HISTORICAL_FAULT claim.

Rank doubling with comparison sorts costs O(n log^2(n+2)) and storage O(n),
plus encoded empty bodies accounted by A. RMQ construction/query costs must be
specified (sparse table O(n log n), O(1) query suffices). Literal enumeration pays
O(C+K); explicit expansion pays E; directly checking untrimmed output intervals
would pay E+sK, not O(K). Provenance-token indexing adds its own suffix-array and
candidate terms; that candidate lemma remains unproved here. Graph/sort costs
fit O(N log(N+2)), N=n+K+E+V+H, and encoding costs O(Z), never O(K). Reconstruction
adds O(A log(A+2)+W). The proposed full formula is not certified without a proved
filtered enumeration lemma controlling same-body work in both indexes. Variable
B can make zero-offset pairs quadratic in B even when all bodies are short;
that work must be excluded efficiently or covered by an explicit C0/A term.
Expanded E and encoded Z can themselves be quadratic. The separate oracle pays
O(n times plan entries + Q*T + successful-window expansions/extensions + graph
and output costs); it is never hidden in the indexed-checker formula.

## Prospective controls (design only; no results)

- Omission: keep every supplied surviving F run, F edge and F classification;
  omit one eligible residual maximal run, then rebuild subset categories, edges,
  blocks, links, partitions, R/J/M/largest and counts coherently. Check each field
  against a subset oracle. Only completeness may fail; matched full object passes.
- Left extension: choose a maximal run length at least T+1 and shift its start by1,
  preserving length>=T, matching preceding byte, all other interval predicates,
  and rebuilt downstream fields. Local checks with left maximality disabled pass;
  left maximality alone rejects. Full valid companion must pass.
- Isolate separator spill, zero offset, duplicate canonical pair, lengths23/24,
  s3 eligibility/trim boundary, matching/unequal overwrite, UNKNOWN provenance,
  dropped isolate/link/physical endpoint, count loss and missing/cap-as-exact.
- Preserve redundant mutants and give them no isolation/detection credit.
- Send every required label through JSON -> decision -> renderer -> parser ->
  independent validator; priority starts FAILED_CONTROL then CONTROL_ORDER_MISSED,
  INPUT_LIMITED/INCOMPLETE, INSTRUMENT_WEAK/PILOT_TOO_SLOW, HISTORICAL_FAULT,
  REPLICATION_COMPLETE and PROOF_PARTIAL as applicable.
- No pilot/main before full exact metadata domain and independent isolation
  audit. No late exemption, replacement recipe, outcome-driven shrink or census.
