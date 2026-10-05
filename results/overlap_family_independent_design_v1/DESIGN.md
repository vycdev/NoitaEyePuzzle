# Independent audit of the connected-overlap theorem

## Proof

For each label `c`, `T_c` denotes its prefix-side value at position `k`, and `H_c` its suffix-side value at position `w-r+k`. Every observed within-body adjacency `c -> d` enforces `H_c = T_d` for every `k=0..r-1`. Ignore edge direction only after translating it into this equality: the resulting bipartite graph has vertices `H_c,T_c`, with one undirected equality edge per observed adjacency.

If that graph is connected on all `2N` vertices, equality propagates through paths, so for each `k` there is one value `q_k` shared by every `H_c` and every `T_d`. This statement is per-position; it does not assert `q_k=q_j` for different `k,j` unless positions overlap within a word.

Every word's first `r` positions are therefore `q_0..q_{r-1}`, and its last `r` positions are also `q_0..q_{r-1}` in that order. When `2r>=w`, those two regions cover all positions, so every label has the same complete word. An injective codebook with `N>1` is impossible.

When `2r<w`, the uncovered interior has `m=w-2r` positions. Prefix and suffix are fixed across labels; only those `m` positions can distinguish words. Hence injectivity requires `N<=K^m` over a K-symbol alphabet. This is exact as a worst-case bound: choose a constant symbol for both borders and assign distinct interior strings. Every possible transition then satisfies the overlap. When `2r>=w`, the only possible injective case is `N=1`.

## Premises and limits

The theorem requires one shared injective codebook, fixed width `w`, and one common overlap length `r` for every modeled adjacency. Build edges only from real adjacent tokens within each body. Do not connect a body's last token to another body's first token across independent resets or framing. Connectivity must include every `H_c` and every `T_c`; if the graph has multiple components, the values may differ by component and the global conclusion does not follow. Noninjective/homophonic maps, variable widths/overlaps, state-dependent words, and other read orders are outside the theorem.

## Relation to prior work

The checkpoint already records the width-2/r=1 and width-3/r=2 connected-graph contradictions, and the width-3/r=1 pooled bound `K>=83`. This result is a general theorem unifying those cases and expressing the full `(w,r,K,N)` tradeoff; it is not a new independent Eye discovery or a new data screen.

## Controls

The corrected frozen attempt exhausts 3,026 satisfying assignments across all N=2 bipartite edge graphs, widths 2--4, all overlap lengths, and alphabets of size 1 or 2. Every connected graph obeys the per-position equalities and identical-word consequence where applicable. Eighty-one exact constructions obey all possible transitions when the bound permits them. A disconnected three-label example remains injective while satisfying its edges, confirming that connectivity is essential. The first harness attempt failed only because its control concatenated overlapping border blocks when `2r>w`; it is preserved separately, and the corrected attempt's status is PASS.

Synthetic/source-only: no Eye data, numeric results, or private inputs were read.
