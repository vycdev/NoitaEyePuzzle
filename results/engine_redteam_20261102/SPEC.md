# Step 949 physical specification and frozen comparison contract

Start 2026-11-02T22:57:04Z. Synthetic only. One serial numerical worker;
100 numerical machine minutes and 3.5 hours elapsed awake. Own paths only.
No Eye array, actual ciphertext, job directory, live request, 947 or 948 paths.
No gate credit or actual-input authorization is requested.

Sources: 936 reference.py/physical.py, 937 model.py and the six repetitive
plaintext cycles in generate.py, 942 and 946 reference.py/physical.py,
936/939 LEGAL.md and LEGAL4.md. The independent implementation imports none
of these modules. A historical builder unexpectedly exposed its embedded
prototype search during interface/build discovery before implementation.
This exposure is recorded: independence means separately authored physical
algorithm and no production code reuse, not author blinding. Final engine.cpp
search source will be read only after the independent source is sealed.

A key is (six keyword symbols w[0..5] in 0..A-1, multiplier 1..82,
offset 0..82), A=27 or 30. Stable sort columns by (w[j],j); concatenate
j,j+6,...<83 in that order. Face at initial position p is (m*route[p]+o)%83.
Readers are R[a]=floor(83*a/A). Each body resets the full deck and history.
At t emit deck[R[(a_t+sum(a_s+1 for max(0,t-3)<=s<t)) mod A]]. Then
rotate deck left by one. At t>=3 swap three disjoint pairs on each of the
first 14 reader positions and first 13 nonreader positions, keyed by a[t-3].
At t<3 there are no swaps. This equals the specified swap-then-advance pull
map, with the swaps performed in the advanced frame. Legality means every
cipher face occupies a reader at every emission of all nine reset bodies.
No language, opening, equality or readablity predicate is part of legality.

On each support of length n (14 or 13) order local indices as follows,
then swap entries (0,1),(2,3),(4,5) of that order. Put z=a+w[a mod 6].

* T1: sort i by (gcd(i+1,z+1), (i+w[(a+1) mod 6]) mod n, i).
* H2: perform 1+(z mod 12) perfect out-riffles; split after ceil(n/2),
  interleave left then right, retaining the extra left element.
* H3: three rounds k=0,1,2. Remove marker n-2 and insert at
  (old position+1+(a+w[k]) mod 3) mod (n-1); then move marker n-1
  similarly with 1+(a+w[k+3]) mod 4. If marker positions are x<y,
  reorder as suffix after y, inclusive x..y, prefix before x.
* B3: size M=n+(n mod 2). Rotate [1,...,M-1] left z mod(M-1), prefix 0;
  pair symmetric ends. Append a pair iff both are <n. Append unused indices.
* L1: sort i by (reverse four bits of (i XOR ((z+w[0]) mod16)), i).
* B2: scan x=(w[(a+1) mod6]+j) mod n for j=0..n-1;
  y=(z-x) mod n. Take the first three nonidentity disjoint pairs.
  Completing the order with other pairs/unused indices has no effect.

Independent search assigns keyword symbols in coordinate order 0..5.
A complete keyword is checked in bodies 0..8 and chronological positions,
using a literal face-to-position map and swaps. Every body is checked even
if another fails, recording its longest legal prefix. There is no lazy
keyword binding, cross-body rejection, memoization or native rank-window
search. Shard word lists are materialized independently outside the solver;
the solver receives explicit allowed complete words and coordinate domains.
The complete visited-prefix profile records every visited key prefix; before
all six coordinates are bound its legal depth is zero (no inference made).
All full-key per-body profiles are retained, including failures and successes.

Before production comparison, independently authored Python deck-pull brute
force must match C++ physical location-map decoding on exhaustive binary
keywords, six affine labels, all six rules and both alphabets. Then at least
10 of 12 actual engine-source mutants must disagree on a frozen pilot suite.
Main packets: per A/rule two fresh public-book word-window plants, two
synthetic OPENINGS_ONLY parents with explicit copied isomorph blocks and
histogram-preserving transpositions, first/last-body one-face near misses,
and all six 937 repetitive cycles. Main domains include supplied-two-symbol
full alphabet completions for selected affine labels/routes plus at least
eight full-width independently materialized rank shards per A/rule.
Complete key and whole plaintext sets use zero tolerance. On zero-key domains,
per-body full-key depths must also match a diagnostic-only native decoder
adapter; frozen unmodified search remains authoritative for accepted sets.
ENGINE_SOUND is finite tested-domain agreement, never a universal proof.
