# Frozen machine and exhaustive-search argument

The source of truth is the copied `keys437.cjs`, not a prose reconstruction. Its
`actions=T.map(p=>p.map(x=>S[x]))` means `U_a(x)=S(T_a(x))`. The physical codec
emits `D(r_a)` first and then replaces the site-to-face deck by `D o U_a`.
Every body starts with the same original deck and empty history. There is no
active guard on the legal domain. Readers are `r_a=2a`, and `S(x)=x+1 mod83`.
Each candidate starts from `D(x)=alpha*x+beta mod83`, with alpha=1..82,
beta=0..82. The immutable anchors are identity, generator and inverse; RF's
third anchor is identity, because its code reduces the exponent modulo2.
Non-anchor RF choices are identity/generator; other choices are generator/inverse.

Kills precede search. All 40 geometries preserve each parity rail 0..81 and fix
82. Therefore every action takes even reader sites below82 to odd sites and
cannot take one reader to another. At A42, reader82 is present and anchor0
sends82 to0, violating the universal no-double condition. At larger A, readers
are out of range as well. There are no empty geometry cells at N83. The actual
constructor also accepts nonempty alphabet sizes1 and2; these are included in
this exhaustive catalogue. The step545 formula with three anchors has scope
3..41. For A1 andA2 there are 6806 fixed-choice tuples each. For A>=3 the
upper count is6806*2^(A-3), with two distinct later choices in every cell, checked
entry by entry against an independent geometry implementation. Zero letters
cannot encode a nonempty body. The reported canonical alphabet is one plus
the largest decoded reader index. Selectors for absent letters below that
maximum are free. Larger, observationally unused alphabet extensions are not
silently counted as different observed keys; the extension rule is explicit.

The solver builds a ciphertext-prefix trie in original body order. Available
frontiers are checked immediately for legal reader membership. Already fixed
selectors propagate on any body before another selector is guessed. Among
available unknown selectors, the original depth-first body order breaks ties.
The selector tree itself is searched depth first; each body is always decoded
chronologically and each parent precedes its children. This propagation is a
reordering of exact constraints, not a language or plaintext heuristic. It stores each prefix state's
inverse deck, so the next face identifies exactly one physical site. If that
site is not an admitted reader, the current branch dies. Otherwise its reader
index is the only possible next plaintext symbol. A non-anchor selector is
branched only on its first decoded use and the same choice is used everywhere,
including sibling bodies. Both children are visited. The inverse update is
`D'^{-1}=U_a^{-1} o D^{-1}`. Prefix sharing changes no reset semantics.

Completeness follows by induction on that edge order. Fix any legal key and
plaintexts producing the packet. Its affine deck is among the6806 roots. At
each edge the true face's unique site equals its true reader, so that branch
is not rejected. A first-use selector has its true child among the two; an
already assigned selector agrees by the induction hypothesis. Its next deck
is exact. Thus its complete branch reaches a returned cube. Conversely every
returned cube decodes all bodies and extends, by either choice for each free
selector, to legal keys re-encrypting the same packet. A selector left free
was never used; no ciphertext state depends on it. The emitted cubes plus
their explicit independent free bits are the full key set, not a sampled list.

The search knows neither geometry nor alphabet nor language. It runs all40
cells with the maximum41-reader bank and assigns the final canonical alphabet
after decoding. This covers all legal alphabet sizes in one pass; early
rejection for a small alphabet is unnecessary for correctness. Controls may
restrict the bank and compare one exact canonical size to full tuple enumeration.

For a uniform no-double ciphertext on a fixed prefix tree of E unique edges,
a fixed legal key accepts with probability at most `(A/83)*(A/82)^(E-1)`.
The first edge has83 choices; subsequent nonroot edges have82 choices, and
at mostA available reader outputs. Extra root children only improve this
upper bound. A union bound over40*6806*(2^39+1) nominal tuples and A<=41
gives the numerical bound inTHEORY.json. It is conservative about duplicates
between cells/sizes and canonical maxima. For independent bodies use nine
root factors and1027-9 continuation factors. These are rigorous uniform-null
expectations; treating a planted wrong key's next site as independent uniform
is only a heuristic, and these bounds do not apply directly to structured K0
or protected-block nulls. The null-count contradiction margin is conservatively
frozen to zero: any accepted null triggers investigation and NULL_ACCEPTS,
even if its simple readability score is low.

A deliberately pessimistic node forecast assumes a new two-way selector on
every accepted tick: reproduction factor2*41/83=82/83. Summing its geometric
series through E edges and multiplying by6806*40 givesTHEORY.json's forecast.
This is not a worst-case runtime guarantee: previously assigned selectors,
branch correlation and shared-tree structure change the cost. The actual
per-case timer is authoritative. Empty support is never inferred from a cap.

The independent brute-force control enumerates every affine/selector tuple
without a trie or selector inference. It decodes by scanning the physical
reader bank and copying an actual site deck after each tick. Independent
Python geometry and physical routines check the shared serialized actions,
returned keys and all planted texts. Unused bits are expanded only in these
tiny comparisons, never in the production search.

Timing disclosure: the written proof was finalized after initial Stage2
synthetic controls had started. All theory, controls and consumer implementations
are finalized before the excluded pilot or any gate draw. This is not a claim
that the written proof preceded those development controls.
