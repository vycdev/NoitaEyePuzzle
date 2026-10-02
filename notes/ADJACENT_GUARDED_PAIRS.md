# Adjacent guarded paired returns

The single frozen guarded-pair run adds **zero real rank removals and zero model exclusions**. All four previously surviving numerical alphabets remain nonempty. English27 was already rejected by the earlier single-return baseline and was skipped. No Eye rank word, deck key, plaintext, or full decoder has been recovered; the all-nine solve goal remains unsolved.

This checkpoint strengthens the same existing paired-return observations by retaining their internal two-gap correlations. It proves a stronger local necessary-condition filter on a literal tiny example, then records its lack of incremental effect on the real first-eight bodies. It does not establish globally simultaneous deck states.

## Frozen scope and result

The input is the public trigram CSV, SHA256 `2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4`. The leading marker of each panel is removed. The training bodies are East1, West1, East2, West2, East3, West3, East4, and West4, in that order: **914 independent per-event rank variables**, deck size83. There is no common-reset, literal-prefix, motif, source-text, or ninth-message linkage.

The procedure keeps all898 two-gap factors and all414 previously guarded consecutive single returns, without a single-return gap cap. It replaces exactly the previously frozen34 interleaving paired-return windows of union span at most12. The windows consume320 rank occurrences. They include286 internal two-gap observations;110 compare two anonymous endpoints and can add information beyond the tracked A/B observation masks. The uniform kernel enforces all286 guards.

The starting masks are the exact saved guarded-single fixedpoint, attempt SHA256 `9c604fe8134d0f4f2c5fdcbb0a8903e0eb2ea4a519ffd080067433d756d625bd`. This fixedpoint already includes the earlier paired-return pruning. The new gate uses the original mixed constraint order, computes every local support from one immutable input tuple, then intersects occurrence domains immediately. It repeats to a fixedpoint or the first empty domain; there is no search, sampling, node, or time cap.

| Numerical rank alphabet | Initial values | Final values | New values removed | Sweeps |
| --- | ---: | ---: | ---: | ---: |
| Contiguous0..29 | 25,548 | 25,548 | 0 | 1 |
| Space0 plus uppercase33..58 | 24,608 | 24,608 | 0 | 1 |
| Raw uppercase ASCII plus space, modulo83 | 23,642 | 23,642 | 0 | 1 |
| Unbounded0..82 | 74,956 | 74,956 | 0 | 1 |

Each surviving book has1,346 unchanged applications:5,384 total. The frozen independent postcheck reconstructs every support application, including unchanged applications, all reductions, and all final masks. It verifies the English27 skip. Owner work counters are preserved but are not independently verified.

Recipe SHA256: `4b7d862f2d4b2d7bce7f357ff090e0fcc4533ec9da903e313805ef9eafd666bb`.

Actual attempt SHA256: `9386dfccef5db3bf508cce74453c29b1c551cc716008b5f0ac66aecb4ab2677e`.

Independent postcheck SHA256: `41f716ba8a479b1759e2b1702d376d10cb5cc8b755e01aa9ccf80095bc0f58e1`.

## Exact tracked-pair operator

For selecting rankq, rotating the deck leftq, then swapping slots0/1, a tracked pre-emission positionz moves to

`T_q(z) = phi((z-q) mod N)`, where `phi(0)=1`, `phi(1)=0`, and `phi(z)=z` otherwise.

Store two distinct tracked positions at bit `x*N+y` of an `N²`-bit integer. After the omitted firstA emission, the initial states have `x=1` and `y!=1`. Before each subsequent emission at rankq, observingA requires `x=q`; observingB requires `y=q`; an anonymous emission forbids both. Equivalently, retain rowq forA, columnq forB, or remove their union for an anonymous emission, with diagonal states excluded.

The bit-parallel forward map rotates the row coordinate by a cyclic right shift of `q*N` bits, rotates each row's column coordinate with a repeated low-q-column mask and two shifts, then exchanges whole rows0/1 and every row's columns0/1. These operations apply the same permutation `T_q` to both coordinates. Their inverse exchanges rows/columns first and then rotates both coordinates in the opposite direction. Distinctness is preserved because the same bijection acts on both coordinates.

The observed bodies contain no adjacent equal ciphertext symbols. Selecting rank1 after an emission would emit that same previous card again, so later rank1 is impossible. The guarded kernel explicitly uses this premise. The first event retains any rank1 allowed by its book. Plain operator controls separately include rank1 and adjacent repeats.

After distinct adjacent outputs, a two-gap return is equivalent to `q=f(p)`, with `f(0)=0` and `f(p)=N+1-p` for `p!=1`. The relation is symmetric on the allowed ranks. Each guarded layer therefore stores one pair-state bitmap per previous rankp. For a currentq, a repeat uses only the predecessor row `f(q)`; a nonreturn uses all rows except `f(q)`. Prefix/suffix bitmap ORs perform the latter exactly. Observation filtering and the coupled permutation then produce the currentq row. Reverse supports use the inverse permutation, the same symmetric guard restriction, and the actual reachable predecessor rows.

For a window from bodya throughb, ranks are `a+1..b`; internal guards join rank pairs `i-1,i` for `i=a+2..b`, using the actual equality `cipher[i]==cipher[i-2]`. No rank at the omitted a event is invented. A factor is exact for its tracked A/B observations and declared internal two-gap comparisons. Anonymous longer-range identities remain relaxed.

The implementation uses `O(span*N)` operations on `N²`-bit integers and retains `O(span*N³)` bits. This counts bigint operations, not constant-time operations inN. It replaces explicit per-state/per-rank edge enumeration without changing the represented transition rule.

## Literal strict-strengthening control

At N5, use the fully labeled ciphertext `ABCDAEB` and six later-rank domains:

`{0,2}, {0,2,4}, {0,2,3}, {0,2,3}, {0,2}, {2,3}`.

Every old two-gap, guarded-single, and unguarded paired factor supports every rank in these domains. Their unary fixedpoint is unchanged. There is exactly one existing paired window, `AB..A.B`.

The old pair has six allowed rank words. Its two words with fourth later rankq4 equal0 are `(0,2,2,0,0,2)` and `(2,0,3,0,0,2)`. Both require `q4=q5=0`, forcing the anonymous outputsD andE two steps apart to repeat. The observedD andE differ, so the guarded pair removes rank0 at **body event4 / fourth later rankq4 / zero-based rank-word index3**. It leaves four partial-observation words.

The default replay enumerates all24 distinct post-A decks and216 rank words per deck:5,184 complete key/rank-word checks. The fully labeled ciphertext has exactly one valid path, rank word `(2,2,0,2,0,2)`, which survives. The four partial words are not identified with that one complete solution. This is a synthetic positive control, not an Eye key or plaintext.

Before the actual gate, the producer checked300 literal tiny fixtures and24,630 materialized words. The independent prospective verifier checked120 further literal fixtures and16 separately scoped narrow N83 tuple-state controls. Independent operator verification checked every571,787 N83 singleton state/rank map, observation masks, mixed bitsets, inverse maps, and180 exact tiny support cases against79,460 literal full-key/rank-word checks. These full operator controls are preserved evidence; default replay regenerates only small matrices.

The original matched N83 positive fixture is preserved through the prior paired archive, SHA256 `0bbf61696bf03fecf26252b7c45c3b6f949eacddaae49b8ebfd763d9bb9bda57`. Its entire first-eight914-event procedure, with56 paired windows, retains every true rank and reaches1 sweep with0 new reductions. Producer and independent application/final-mask hashes agree. The private key, seed, truth ranks, and ninth message are not inference arguments. Narrow conditional N83 controls that deliberately include true ranks in their small domains are separately labeled and are not the truth-withheld whole-procedure control.

## Durable evidence and offline replay

The15-member archive [adjacent_guarded_pair_attempt.json](../results/adjacent_guarded_pair_attempt.json) preserves exact new operator/design bytes, independent operator proof, producer/controls, frozen recipe/started/attempt, frozen independent pre/post verifier and results, and the two additional transitive imported sources. Its SHA256 is `91c9c08f28d41d22fcd0037b91a53b44233b3ab81c18c640a1f4b85a7c097ef5`.

Exact older dependencies resolve through the17-member guarded-return archive, SHA256 `d52fd4f8d2b67658d2bc7ee555d4f4bcb04188d11f78401db1807d0431eb4ba8`, and22-member paired-return archive, SHA256 `4fbfa715bc4b2bfd754f7c452a904cf5d443dc37199fa9cd9fdae44a29092d03`. The resulting closure contains54 exact members; archived sources are parsed as ASTs and never executed by default.

Run `python scripts/adjacent_guarded_pair_archive.py`. The default reads exactly four input files: this archive, the two prior archives, and the raw CSV. It checks hashes, dependency bindings, source ASTs, raw34-window selection and286 guards/110 anonymous comparisons, the saved mixed schedule, all captured audit bindings, unchanged final-mask summaries, the cheap literal control, and495 small singleton plus15 mixed matrix controls.

It does not rerun full N83 propagation, regenerate the full operator census, import producers, execute archived sources, use a solver, read game files, or search keys/plaintext. Full real supports remain independently checked captured evidence. The real marginal gain is zero. Resolving globally consistent labeled deck states and shared local rank correlations remains necessary before this candidate mechanism could establish content.
