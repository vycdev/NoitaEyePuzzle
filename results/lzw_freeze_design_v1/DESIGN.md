# Fixed-capacity LZW freeze: necessary capacity and pair-timing bounds

## Model and timing convention

Each body resets to the same initial dictionary of `m` entries, while all bodies share one injective label-to-index map. The encoder has a hard capacity of `C` entries (`1 <= m <= C`), adds one phrase after each emitted phrase/code when a miss occurs, and stops adding once the dictionary reaches `C`. It continues greedy matching against entries already present after freeze. `h` is 0 or 1 completed code step(s) immediately before the body; under the established convention, each contributes one possible insertion before body position 1. This is the encoder-side timing that permits the next-code value before the next output is emitted.

Before the body code at 1-based depth `d`, at most `h + d - 1` additions have occurred: `h` prefix additions and one after each of the preceding `d-1` body outputs. Thus the number of available entries is `min(C, m+h+d-1)`, and the largest usable index is:

`D(d) = min(C-1, m+h+d-2)`.

This gives the index-only condition. Let `d(x)` be the earliest body-local depth of label `x`, `U(t)` the number of distinct labels whose earliest depth is at most `t`, and `N` the total distinct labels across bodies. A fixed injective map exists exactly when:

`N <= C` and `U(t) <= min(C, m+h+t-1)` for every `t`.

Equivalently, for fixed `C,h`, the index-only minimum is `M_index(h)=max(1, max_t(U(t)-h-t+1))`, with `m <= C` and `N <= C`. Sufficiency assigns labels in nondecreasing earliest-depth order to indices `0,1,...`; the count condition ensures each rank stays within its capped deadline. This retains the prior capacity minimum when `C` is large enough to avoid saturation over the relevant labels.

## Repeated-pair freeze constraint

Within one body, define a pair type as two adjacent emitted labels `(x_p,x_{p+1})`, with 1-based start position `p`. Under an injective label-to-index map, equality of pair types is preserved coordinate by coordinate, so remapping cannot remove a repetition.

The encoder attempts the phrase insertion associated with this pair after emitting the first code `x_p` and before emitting `x_{p+1}`. Before that attempt, the dictionary has at most `m+h+p-1` entries: the `h` prefix insertions and the `p-1` earlier body-boundary insertions. If this is below `C`, the pair's phrase is inserted. A later occurrence of the same adjacent code pair then names a phrase already in the dictionary; a canonical greedy encoder would consume that phrase instead of emitting the same two codes separately. Therefore, if a pair type repeats in a body and its first occurrence starts at `p`, canonicality requires the dictionary already be full at that first insertion attempt:

`m+h+p-1 >= C`, or `m >= C-h-p+1`.

Let `P` be the set of pair types that repeat within at least one body, and let `p_b(P)` be the first start position of `P` in that body. The combined necessary lower bound is:

`M_combined(C,h) = max(1, M_index(h), max_{(b,P) in P}(C-h-p_b(P)+1))`.

If there are no repeated pair types, omit the final maximum. Feasibility also requires `M_combined <= C` and `N <= C`. Pair occurrences are checked within each body only because the dictionary resets at body boundaries. This rule is necessary, not a complete characterization of canonical LZW: other phrase-extension patterns can also contradict a greedy encoder.

The off-by-one is strict. A pair starting at `p` is inserted when `m+h+p-1 < C`. Repetition is allowed by this test only when the table is already full before the attempt, `m+h+p-1 >= C`. Reaching capacity by inserting this pair is too late; that first phrase remains available and makes a later repeated pair noncanonical.

## Why the rule is stronger than index legality

Consider the synthetic code stream `[0,1,2,0,1]` with `m=2`, `C=5`, `h=0`. Its labels satisfy the index deadlines: codes 0, 1, and 2 first appear at depths 1, 2, and 3, so `U(t)` is 1, 2, then 3 and `M_index=1`. But pair `(0,1)` repeats, first at `p=1`, so the pair bound requires `m >= 5`. At `m=2`, the first pair inserts phrase `0` followed by the first symbol of code `1`; emitting `(0,1)` again is not canonical greedy output. A permissive decoder can accept this stream, but canonical re-encoding of its decoded `ABABAB` text with initial A/B literals and `C=5` produces `[0,1,2,2]`, not `[0,1,2,0,1]`. Thus the new condition can reject a parameter setting that the index-only bound permits.

This is a genuinely stronger falsifiable rule when `m` and `C` are constrained or when the combined lower bound is compared with a proposed initial dictionary size. If `m` is entirely unknown and may equal `C`, repeated pairs alone do not make every frozen-LZW explanation impossible: an initially full dictionary has no insertions, so its repeated pairs pass this particular test.

## Pinned synthetic canonical-encoder controls

`synthetic_freeze_controls.py` is a standard greedy LZW encoder over alphabet `{A,B}` with initial literals A→0 and B→1. It appends only on a miss while the table has fewer than `C` entries, then keeps encoding greedily with the frozen table. Before execution, `STARTED.txt` pinned all binary source strings of lengths 1–8 for `C={2,3,4}`, plus `h=1` cases with prior source prefix `A` and each body source of lengths 1–8 beginning with `B`. The checks inspect canonical encoder outputs, not merely decoder acceptance.

All 2,295 synthetic cases passed. Every repeated adjacent emitted code pair had its first occurrence when the dictionary was already full and was not inserted. The pinned `C=3` alternating source control produces repeated `(2,2)` pairs only after freeze for both `h=0` and `h=1`. An injective relabeling `{0:8,1:3,2:11}` preserved repeated-pair positions.

## Limits

This is a design-only derivation and synthetic canonical-encoder check. No actual input was read or screened. It makes no claim about a language, plaintext, or any puzzle stream. The result is a necessary rule for the stated reset, shared-map, freeze, and canonical-greedy model.
