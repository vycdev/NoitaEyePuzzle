# Recency cardinality bound: proof and scope

Let the observed labels be `A`. For a pool `S` and each body separately, project that body's sequence onto labels in `S`. Call `S` legal when no adjacent entries in any projected body are equal. Equivalently, for every `a` in `S`, each pair of consecutive occurrences of `a` within one body has some other `S` label between them. Bodies reset independently: no last/first pair across bodies is tested.

For each observed `a`, let `L(a)` be the minimum size of a legal subset of `A` of size 1, 2, or 3 that contains `a`; use 4 if no such subset exists. For any legal pool `S` of size `m`:

- If `m <= 3`, then `S` is one of the candidate subsets, so `L(a) <= m` for every `a` in `S`.
- If `m >= 4`, the definition gives `L(a) <= 4 <= m`.

Thus every `a` in `S` contributes `1/L(a) >= 1/m`, and the pool contributes at least `m(1/m)=1` to the sum. In a partition into `K` legal pools, summing over its disjoint pools gives `K <= sum_(a in A) 1/L(a)`. Since `K` is integral, `K <= floor(sum_(a in A) 1/L(a))`. Compute the sum as an exact rational before taking the floor.

This bounds only classes containing at least one observed label. A class containing no observed labels does not occur in the observed plaintext. If a real pool contains unobserved labels, intersect it with `A`: projection is unchanged because those labels never occur, so the nonempty intersection is legal and has size no larger than the pool. The same `L(a) <= m` argument therefore holds for every observed class. This argument does not assume legality is preserved by arbitrary deletion of observed symbols.

For a singleton `{a}`, legality means its projection has no adjacent `a,a`; equivalently, each body contains at most one occurrence of `a`. Repeated occurrences in different bodies do not invalidate the singleton because bodies reset.

The union of legal pools is legal: if the union projection had adjacent equal `a` entries, the gap would contain no member of the union, hence no member of the original legal pool containing `a`, contradicting that pool's legality. Arbitrary supersets need not be legal because a newly added label may itself repeat adjacently after projection; the synthetic control `{0} ⊂ {0,1}` on body `[0,1,1]` demonstrates this.

`check.py` exhaustively checked exact small synthetic alphabets and partitions. This report does not read Eye sequences and does not compute the Eye-specific `L(a)` values or cardinality bound. Applying the result to Noita requires the exact per-body observed sequences and a completed subset enumeration; this proof alone excludes no particular `K`.
