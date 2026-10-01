# Key-free history bounds for selected-to-last deck rules

`python scripts/prefix_history_probe.py` rebuilds the deterministic stdlib result in about a second. The result is a **conditional action-equality exclusion, not an Eye decoder**. No initial deck, plaintext alphabet or language is supplied to the Eye analysis.

The operation family emits the card at numerical slot `p`, puts that selected card last, and sends every old slot `x>p` to `x-1`. The remaining `p` cards can be permuted arbitrarily into the first `p` slots. Prefix reversal followed by left rotation is one member:

```
Dnext = reversed(D[:p]) + D[p+1:] + [D[p]]
```

Move-to-bottom with the earlier cards unchanged is another. The history proof even permits a different prefix permutation at each event. The contradictions still require equality of the numerical selected ranks at the specified paired events; an unknown message-specific plaintext-to-rank substitution would change that hypothesis.

## Invariant and proof

Let `R` be the longest distinct suffix of the ciphertext emitted so far, in chronological order. These cards occupy the last `r=len(R)` deck slots in precisely that order. This holds for every initial permutation, separately for each reset message.

Initially `R` is empty. If the next selected card `c` is outside `R`, its rank precedes the whole known tail, so `0<=p<=N-r-1`. All cards in `R` move left one slot unchanged, and the new suffix is `R+[c]`. If `c=R[j]`, its rank is exactly `N-r+j`. All younger cards `R[j+1:]` lie after that selected slot, move left one slot unchanged, and the new suffix is `R[j+1:]+[c]`. Nothing about the earlier cards is needed.

The producer computes this suffix by forward updates and checks it independently by a backward distinct-card scan at every event. Each displayed certificate stores the complete observed body prefix through its selected event, the suffix, its original indices, and every forced card/slot assignment. A verifier can start with no known deck positions.

## Two direct Eye conflicts

The registered contexts come from `results/nonlinear_feedback.json`; every window is checked against `data/derived/messages.json`. Indices below are zero-based body indices; original stream indices are one greater because the leading marker is separate.

| Retained conditional equality | First endpoint | Second endpoint |
| --- | --- | --- |
| Map 0, `first_group_core`, relative column 4: E1 original window 40 vs 68 | E1 body 43, card 19, forced rank 70 | E1 body 71, card 4, rank 0..63 |
| Map 10, `last_phase1_17`, relative column 3: E4 original window 48 vs W4 window 50 | E4 body 50, card 47, forced rank 77 | W4 body 52, card 50, rank 0..69 |

The first known suffix is `[19,0,40,51,65,26,14,21,70,47,44,48,42]`. Its first card therefore occupies slot 70. The second suffix is `[24,3,43,59,67,33,49,41,60,21,26,30,5,25,20,71,11,74,56]`; card 4 is absent, so it must occupy a slot before that 19-card tail, at most 63. The paired ranks cannot be equal.

The second certificate uses E4's suffix `[48,54,55,19,62,64,14,47,51,70,75,5,11]`, placing card 47 at slot 77. W4's suffix is `[39,14,78,0,25,65,43,66,64,38,81,23,24]`, so its next card 50 has rank at most 69.

Each certificate needs only its one stated action equality. Both relative columns survive omission of the first **two** action columns. No other registered window, common reset deck, common ciphertext prefix, numerical alphabet bound, or propagation through action classes is used. The first certificate is wholly within E1. Independent reset decks cannot repair either contradiction.

All nine bodies contain 1,027 events. This invariant forces 123 exact numerical ranks and has maximum distinct suffix length 27. Across all 177 retained equalities, it finds five directly disjoint endpoint intervals in two contradictory action classes. The other direct conflicts are map 2/column 4, map 4/column 4 and map 11/column 3. Neither all 177 equalities nor a language/codebook prior is needed to reproduce the two compact witnesses.

## Correct two-anchor scope and controls

For the fixed prefix-reversal rule, selected card `c_i` ends in slot 82. If the next card differs, the earlier selected card then occupies slot 81. Consequently two output cards anchor an arbitrary entry deck after the first two emissions. Equality of action codes only at relative columns 2..L-1 permits isomorphism of the full original L-card output windows, despite different first two actions and independent entry decks. Adding the external predecessor is not justified by that weaker premise.

The correct registered action count under this two-entry policy is 177 across 14 window pairs, or 112 on the first eight messages. This bookkeeping is distinct from a one-anchor model's 191 columns. The broader history invariant does not require a fixed prefix action and does not use the output-window isomorphism argument.

The deterministic controls include:

- All 16,698 initial-key/rank-word combinations at sizes 3, 4, 5 with three unrestricted ranks: 50,094 physical transitions, inverse decoding and reencryption. Immediate repeats and rank `N-1` are included; the history invariant does not assume their absence.
- 24,300 random physical transitions at sizes 5, 11, 83, with unchanged, reversed, and independently shuffled prefixes. Every actual selected rank lies in the inferred interval, and every materialized deck tail equals the inferred history.
- 240 independent-entry pairs at sizes 5, 11, 83 with both first action columns different. All full windows have matching equality patterns; all 240 augmented external-predecessor patterns differ.
- Two full nine-message materialized positives with the Eye body lengths and all 177 retained numerical-rank equalities. One uses a common shuffled reset deck; the other uses independently shuffled reset decks. A 27-rank book `[0..23,79,80,81]` is fixed before generation. The late windows' first two action pairs are deliberately `(0,1)`, `(5,6)`, `(79,80)`. All 2,054 true ranks satisfy their key-free history domains, all 14 windows per plant match their output patterns, no action-class contradiction is found, and literal inverse decoding/reencryption passes.

These positives match the hypothesized action equality graph. They do not preserve the Eye's individual repeat histories or pairwise initial-prefix topology, which are not premises of this result.

Holdswap's independent raw review reconstructed both suffixes and all five direct conflicts without importing this producer. It replayed both complete saved certificates, all 2,054 saved positive events using an independent old-to-new position update, and 25,200 additional physical events with reversed, unchanged and randomly permuted prefixes. The full review passed after the maximum-suffix summary was corrected to 27. Feedback's independent literal check replayed 13,500 random events, including immediate repeats, and confirmed the same physical suffix slots and both exact conflict pairs.

## Limits and reproducibility

Equal ciphertext patterns do **not** establish equal plaintext or equal numerical action codes. Thus this result excludes the retained-action hypothesis for this operation family; it cannot exclude a cipher in the family whose plaintext does not obey those equalities. No developer-selected mechanism, Eye plaintext, unknown codebook, initial key, or unconditional cipher-family exclusion is claimed.

The producer reads the canonical messages and registered contexts only. It records the message file's SHA256 and a canonical hash of the context object. It uses no solver, timeout result or prior output, and writes UTF-8 with LF. Output `results/prefix_history_probe.json` is 113,294 bytes, SHA256 `e7fd214273d5758b85223e80eac01f6304fec0cefd9c56a29788765e358db4a6`.
