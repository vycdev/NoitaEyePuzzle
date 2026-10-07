# Context reranker v1 protocol

This implementation is frozen to the numeric, source-free input contract below. The n-gram model must be built only from the designated training region; its counts include only contiguous windows fully contained inside that region. No source text or target map is accepted or emitted.

## Model input

JSON or gzip JSON with this shape:

```json
{
  "format": "context-rerank-ngram-v1",
  "alphabet": "...unique normalized character symbols...",
  "max_context": 5,
  "counts": [
    {"tokens": [0], "count": 123},
    {"tokens": [0, 1], "count": 42},
    {"tokens": [0, 1, 2, 3, 4, 5], "count": 3}
  ]
}
```

Tokens are indices in `alphabet`; rows cover orders 1 through 6, with no boundary sentinel. Repeated rows are invalid. The score uses the recursive Witten–Bell estimate `P(w|h) = (c(h,w) + T(h) * P(w|suffix(h))) / (N(h) + T(h))`, where `N(h)` is the sum of observed continuation counts and `T(h)` is the number of distinct observed continuations. An unseen context backs off to its suffix. The base unigram probability is `(count(w) + 0.5) / (total unigram count + 0.5 * alphabet_size)`. Probabilities are natural logs summed over decoded characters. Each body starts with empty context; no context crosses a body boundary.

## Candidate input

```json
{
  "format": "context-rerank-input-v1",
  "case_id": "opaque-case-id",
  "alphabet": "...same symbols as the model...",
  "ciphertext_bodies": [[0, 1, 2], [2, 1]],
  "seed_maps": [{"id": "seed-0", "map": [0, 1, 0]}]
}
```

Actual maps always have 83 entries. Cipher labels are integers `0..82`, and each map value is an alphabet index. Bodies reset language context and physical-recency state. Seed IDs are opaque identifiers. This interface deliberately contains no source text or truth-map field.

## Frozen search and legality rules

Every seed runs an unrestricted steepest one-label replacement search. A pass scores every alternative alphabet value for every one of the 83 labels, then selects the highest-scoring one-change proposal; exact score ties use lexicographically smaller maps. Stop at a pass with no change or after five accepted passes. The output reports final candidates only; this is bounded local refinement, not a global search.

Physical legality is evaluated exactly as follows, independently for each body: clear `last`; for each cipher label `l`, let `p = map[l]`; the map is illegal if `last[p] == l`; otherwise set `last[p] = l`. This is the specified recency predicate, including its counterintuitive consequence that `[0,1,0]` mapped entirely to one symbol is legal, while `[0,2,0]` with labels 0 and 2 mapped to different symbols is illegal. Singleton bodies `[0]`, `[0]` are legal because the state resets.

A second channel runs the same five-pass steepest search while accepting only physically legal proposals. It starts only from initially legal seeds. The output lists the initial legality of every seed and the number eligible for this channel. `best_unconstrained` is best across unrestricted finalists regardless of legality. `best_legal` is best among legal unrestricted finalists and legal-channel finalists. This distinction prevents an unconstrained score winner from being presented as physically legal.

The result retains at most 32 distinct `(channel, map)` finalists, ordered by score descending and map lexicographically. It also reports explicit best candidates per channel class. There are no confidence values or global-optimum claims.

## Synthetic controls

Run `python scripts/context_rerank_v1.py --self-test`. Embedded hand/brute controls check unigram and context probability sums, additive smoothing, body-boundary resets, the three literal legality cases above, local delta scoring against full rescoring, and exhaustive one-step steepest selection on a tiny case.

## Limitations

The score is a character model trained on the supplied training counts; it does not use language-specific word boundaries, morphology, dictionaries, held-out data, or target truth. Witten–Bell interpolation cannot compensate for a mismatched training corpus or normalization. Five local passes and supplied seed maps may miss better basins. Legal descent cannot enter from an illegal seed. Scores compare maps within the same case/model and are not calibrated as probabilities that a map is correct.
