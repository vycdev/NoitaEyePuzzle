# Consecutive returns under prefix reversal and right rotation

The exact higher-return necessary filter leaves all six Eye cases with nonempty domains. It recovers no common deck, codebook, or plaintext, and produces no mechanism exclusion. This extends the speculative, unattributed family in `PREFIX_RIGHT.md`; its earlier files remain unchanged.

The rule emits `D[p]`, reverses physical positions `0..p`, and cyclically rotates the entire deck right by one. The selected card ends at physical position 1. A first-event rank 1 is allowed; after the first event it would immediately repeat the preceding card and is absent from these ciphertexts. The initial physical deck remains arbitrary, with no coordinate gauge.

## Necessary return paths

Immediately after a card is emitted at body event `s`, its position is 1. If its next occurrence is at `t`, every event `s+1..t-1` selects a different card. For each intermediate rank `q`, track the target position `z` by

```
q != z
z_next = ((q-z if z<=q else z)+1) mod N
```

At the final event `t`, rank `q` must equal the target position before that event's update. These constraints use all consecutive occurrences of each card, including the five gap-two returns. The maximum observed return gap is 114. There are 469 consecutive-return words and 1,009 exact two-step return/nonreturn rows on the 1,027 body symbols.

The implementation constructs the complete physical position permutation for every rank. The forward partial map removes the selected input position `q`, because selecting the target early would contradict consecutiveness. Its inverse removes post-update position 1, the unique image of that selected input. Byte lookup tables apply these exact partial maps to sets of possible positions. Cached images change runtime only.

Forward reachable sets start from `{1}`. The final reachable set is intersected with the last rank domain. Backward preimages then determine every individual occurrence's supported ranks. A repeated action variable is deliberately allowed to choose different values inside this local word calculation. Its occurrence supports are subsequently intersected into its single global domain. Any genuine common-codebook/deck assignment gives a path in the relaxed calculation and survives every intersection. The relaxation can retain assignments that no common deck realizes.

All supports for one constraint application use the same domain snapshot. The proof log records explicit pass and constraint indices, so a later pass over the same row cannot reuse an earlier snapshot. Propagation ends at a fixed point or an empty domain. A contradiction would support a minimized, independently replayable subset of original rows; no Eye contradiction occurred.

## Frozen policies and outcomes

The same two previously frozen priors are used: every physical rank `0..82`, and ASCII32 uppercase plus space `{0,33..58}`. Rank 1 is removed from any action class containing a nonfirst event. No numerical alphabet search or guessed plaintext is introduced.

The independent-reset baseline asserts no motifs or common prefixes. The second independent-reset case adds the 191 registered suffix-action equalities, but permits arbitrary separate initial decks. Those equalities use relative plaintext columns `1..L-1`; full cipher column zero is an entry anchor. The common-reset case adds the same conditional suffix equalities and automatic equal ranks along identical literal ciphertext prefixes. Deterministic selected-rank decoding from the same reset deck justifies these prefix equalities; separate reset decks do not.

| Reset/equality policy | Action classes | All83 passes / reductions | ASCII passes / reductions |
| --- | ---: | ---: | ---: |
| Independent reset, no motifs | 1,027 | 2 / 5 | 4 / 543 |
| Independent reset, 191 suffix columns | 884 | 2 / 5 | 4 / 457 |
| Common reset, suffix columns and literal prefixes | 775 | 2 / 5 | 4 / 419 |

Every case is `incomplete_nonempty_domains`. The five all-ranks reductions are the gap-two return columns losing rank zero; the higher-return words add no further pruning under that unrestricted prior. The smallest remaining all-ranks domain has 81 ranks. ASCII domain sizes range from 23 to 27 without motifs, and from 22 to 27 under either suffix policy. No singleton rank, actual key, or simultaneous complete rank assignment is established by these surviving domains.

The earlier six-rank capacity witnesses in `prefix_right_probe.json` cover only two-step relations. They are not asserted to satisfy this new higher-return filter.

## Controls and reproducibility

Run `python scripts/prefix_right_returns.py` using the standard library. The output uses explicit UTF-8/LF, contains no elapsed time or solver version, and regenerates identically. Default runtime on the current host is about 22 seconds. The immutable earlier plant artifact is an explicit calibration input, with its SHA256 saved in the result.

Controls execute before Eye propagation:

- 320 per-occurrence domain comparisons across deck sizes 3, 5, 11 and 83. Direct materialized decks enumerate 15,546 rank words, including rank 1 and repeated global-variable IDs; their relaxed individual supports match the position tables exactly.
- 180 repeated-variable global constraint problems, with 2,498 complete literal assignments. Every one of the 88 satisfying assignments survives; any reported contradiction has zero literal solutions.
- A fixed size-five regression with domains `[[0,4],[0,2],[0,3,4],[0,2,3,4]]` and return word variable IDs `[3,3,1,0,1,1]`. It reaches an empty domain in three passes, its proof log replays, and all 48 literal assignments fail. The unused third variable is retained in the archived problem.
- The four previous actual nine-message plants, 4,108 emissions total, spanning independent/common reset and both rank priors. Every literal initial-deck encryption and inverse replay agrees with the saved ciphertext. All 191 suffix equalities and distinct late entry actions are preserved, and every true rank survives the higher-return filter. Known planted ranks are checked only after propagation; these are not blind key recoveries.

An independent read-only verifier, without importing the producer, reconstructed all six Eye action-class graphs from the raw corpus, original registered window indices, and pairwise literal prefix lengths. It replayed all 1,434 reductions using scalar forward/backward position sets and direct Cartesian two-step supports, reproduced all compressed final domains, and independently verified the three-pass regression's 48-assignment contradiction.

The result stores every reduction, a deduplicated final-domain pool, the variable-to-domain IDs, exact corpus/control source hashes, and the frozen reconstruction policies. Surviving domains are necessary capacity only. They provide no negative conclusion about arbitrary decks and no positive evidence of Eye plaintext.
