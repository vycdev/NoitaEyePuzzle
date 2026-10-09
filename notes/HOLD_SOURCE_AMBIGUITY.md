# Fixed-hold recovery needs a plaintext source model

October 9, 2026. This closes the proposed legality-only key-recovery direction,
not the fixed-hold cipher family. There are distinct keys with exactly the same
ciphertext law for iid uniform plaintext, at every length and with arbitrarily
many reset messages. A legal fitted key need not be the generating key.
No claim about ambiguity of the actual Eye plaintext follows.

## Family and exact condition

A deck of distinct labels emits its card at selector position `p`, swaps `p`
with hold `h`, and then moves each physical position `i` to `B(i)`. The fixed
permutation `B` fixes `h`. Selectors are in a fixed nonempty set `C` excluding
`h`. Every message starts from the same deck and local time zero. This is the
[existing arbitrary-base model](GENERAL_ORBITS.md); `B` here is a **forward
position permutation**, not an array-index pullback.

In the hold-only frame, determined by replaying the ciphertext swaps without
`B`, let `x_t` be the selected coordinate. The physical selector is

`p_t = B^t(x_t)`.

This follows by induction: a physical swap conjugates to the frame swap at
`B^-t(p_t)`; the subsequent forward shuffle raises the power of `B` by one.
Distinct cards make conversion between the frame-coordinate word and output
word invertible, for the fixed reset deck and hold.

Consequently, two bases `B1,B2` with selector sets `C1,C2`, the same deck/hold,
and iid uniform selectors have the same output law at every length **if and
only if**

`B1^-t(C1) = B2^-t(C2)` for every integer `t >= 0`.

Sufficiency: the frame coordinates are independent uniform draws from these
time-indexed sets. Necessity: invert the output process to get their marginal
supports. This criterion quantifies over every allowed deck size, base pair,
selector set and finite message length, under these source/reset assumptions.
It concerns output distributions, not encryption of the same plaintext.

## Concrete 83-card pair

Take `h=82`, `C={0,...,26}`, and any common reset deck. Let

`B1 = (0 1 2)(3 4 ... 81)`, and `B2 = (3 4 ... 81)`.

Both fix `h`; `B2` also fixes 0, 1 and 2. For every legal `B1` selector word,
define the `B2` word at the same local times by

`p'_t = B2^t B1^-t(p_t)`.

This map is identity outside `{0,1,2}` and is `(p_t - t) mod 3` inside it.
It permutes `C` at every time and gives exactly the same frame coordinates,
hence exactly the same ciphertext. It is a bijection on all finite selector
words. It preserves equal-length shared prefixes across reset messages too.
Thus iid uniform input gives identical output laws under both keys. All
deterministic ciphertext statistics, including sums and trie checks, inherit
that identity. Neither key guarantees mod-101 closure. No finite-corpus
frequency-flatness claim is made.

These keys are **not** equivalent under one fixed plaintext-symbol relabeling.
The first event with the same reset deck forces that relabeling to be identity
on `C`. At the second event, however, `B1` word `[0,0]` couples to `B2` word
`[0,2]`; direct encryption of `[0,0]` differs. Both mechanisms forbid adjacent
repeats because the emitted card moves to the unselectable hold.

## Consequence and limits

With an equiprobable hidden choice between these two keys and iid uniform
plaintext, any ciphertext-only key estimator has expected success at most
one half, however many messages it sees. A finite four-case sample can still
pass a three-of-four threshold by chance; the result is not a claim that such
a pass is impossible. Distribution-equivalent keys can decode different text,
so they cannot automatically count as equivalent *decoders*.

Do not launch a legality-only arbitrary-base recovery campaign on this basis.
A future proposal needs a specified source law or independent plaintext
constraint that breaks the demonstrated ambiguity, followed by the existing
fresh-control gate. This is not permission to tune the stopped solvers. The
legal-seed solver used English/Finnish controls in a different model; this
uniform-source counterexample does not revise its 0/4 result.

Natural-language dependencies, unequal symbol probabilities, markers or
nonreset boundary transitions can distinguish the pair and must be modeled
explicitly. The result does not exclude a 27-selector Eye model, identify its
language, fit any Eye ciphertext or justify an actual-input recovery run.

## Reproduction

`python scripts/hold_source_ambiguity.py` uses Python >=3.10 standard library.
The frozen protocol checks all 5,461 words of lengths 0..6 in a six-card pair
by literal forward shuffling and complete output histograms. Nine deterministic
83-card fixtures check the coupling and frame identity; an uncoupled word
checks the important boundary above. These visible controls are not a blind
recovery suite. The all-length statement rests on the proof, not finite tests.
See [protocol](../results/hold_source_ambiguity_v1/PROTOCOL.json),
[result](../results/hold_source_ambiguity_v1/RESULT.json) and
[independent review](../results/hold_source_ambiguity_v1/REVIEW.json).

The relevant community deck definitions were reviewed in the
[finite-machine audit](PERFECT_ISOMORPHISM_MACHINE.md). No community-first
claim is made for this standard identifiability argument.
