# Matching outputs do not require matching deck states

October 8, 2026. **Synthetic family result; no Eye plaintext or key.**

A large permutation state space does not make long matching output passages
impossible or universally assign them probability `83^-L`. A fixed-base swap
family can retain different full deck states indefinitely while emitting long
identical passages. The explicit example below has an action group equal to
the full symmetric group on 83 cards and only 27 plaintext selectors.

This addresses the universal conclusion in the pinned
[reconvergence analysis](https://github.com/GarethLowe/Noita-Eyes/blob/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/tools/resync_analysis.py)
and its [notebook](https://github.com/GarethLowe/Noita-Eyes/blob/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5/NOTEBOOK.md).
Those sources extrapolate sampled mechanisms to the wider deck family.
Our earlier [source review](EYE_SOURCE_UPDATE_20261003.md) already warned that
sampled failures do not prove impossibility. The result here is more specific:
an exact discrepancy bound, a full-group witness, and a conditional probability
bound. No community-first claim is made.

## Family and quantifiers

Let `D` be a bijection from `N` positions to card labels. Function composition
is `(A B)(x)=A(B(x))`. Fix a hold `h`, any permutation `B` satisfying `B(h)=h`,
and a fixed set `P` of `m` distinct selectors excluding `h`. For plaintext
selector `p`, define `F_p = swap(h,p) B`, update `D <- D F_p`, and emit `D(h)`.
The emitted card was previously at `p`, which differs from the previous hold
card. Adjacent ciphertext repeats are therefore impossible. The selector is
uniquely recoverable from the current deck and emitted label.

All statements below quantify over every such initial deck, base, book and
pair of aligned action words. The two words use a common initial deck and key.
They do not assume any known correspondence between actual Eye plaintexts.

## A differing action changes only three label correspondences

For two current decks `D` and `E`, define the label discrepancy
`sigma = E inverse(D)`. On a common action `F`,

```text
(E F) inverse(D F) = E inverse(D) = sigma.
```

The discrepancy stays constant. Corresponding next outputs satisfy
`c_right = sigma(c_left)`, so equality occurs exactly at fixed labels of
`sigma`. Output agreement need not imply state equality.

Starting from the same deck, distinct selectors `p,q` give

```text
sigma = D (F_q inverse(F_p)) inverse(D)
      = D (swap(h,q) swap(h,p)) inverse(D).
```

This is a three-cycle: it moves exactly three labels and fixes the other
`N-3`. Under any subsequent common actions the states remain unequal forever.
More generally, `d` aligned differing actions give a discrepancy with support
at most `min(N,3d)`. At each differing action the discrepancy is multiplied by
a conjugate of a three-cycle; shared actions leave it unchanged. Conjugation
preserves support size and the support of a product is contained in the union
of the factors' supports. This proves the bound by induction.

## A probability statement with its assumptions supplied

At a given pair of decks with discrepancy support `s`, the `m` selectors access
`m` distinct labels. At most `s` of them are moved by the discrepancy. Thus at
least `max(0,m-s)` common selectors produce equal outputs at every step.

If the following common plaintext selectors are independent uniform draws
from the fixed book, conditional on any preceding history,

```text
Pr(L consecutive equal outputs) >= max(0,1-s/m)^L.
```

This uses a conditional bound at each step and the multiplication rule; it
does not assume the output agreement events themselves are independent.
For one action difference and `m=27`, a 13-output matching passage has
probability at least `(24/27)^13 = 0.2162804219` under this synthetic distribution.
State-space cardinality alone supplies no contrary universal probability.
This is **not an estimated probability for the Eye messages** or natural text.

## A full-S83 witness

Take `h=82`, `B=(0 1 ... 80)` fixing 81 and 82, and
`P={0,...,25,81}`. The disjoint factors of `F_81` commute, giving

```text
F_81^81 = swap(82,81)
F_81^82 = B
F_0 inverse(B) = swap(82,0).
```

Conjugating the last swap by powers of `B` supplies `swap(82,k)` for every
`k=0..80`. Together these 82 star transpositions generate all of `S83`.
The construction therefore does not rely on a tiny reachable subgroup.

The frozen program selects one shuffled initial deck and 24 common prefix
selectors, then branches on selectors 0 and 1. It constructs 128 subsequent
matching selectors by a fixed cyclic preference among currently matching
choices. The branch outputs differ; all 128 suffix outputs agree; both
streams avoid adjacent repeats; the three-label discrepancy stays nonidentity.
The suffix was deliberately constructed to demonstrate possibility, not drawn
as a random sample. Its length does not estimate the probability bound above.

The program also checks all base permutations fixing the hold and all distinct
branch-selector pairs for `N=3..6`, using one reversed initial deck and nine
specified common steps per case. This covers 2,728 branch pairs, 24,552 shared
steps and 119,412 one-step selector children. Another 64 generated 83-card
traces check 4,096 steps of the `3d` bound. These finite controls support the
proof; they do not enumerate all histories or recover unknown keys.

There is also a source-level qualification to the published simulation. Its
`full_shuffle` assigns a generator to each plaintext symbol on first use,
consuming a sequential random stream. Its two branches start with separate
empty generator tables and the same random seed. If new symbols appear in
different orders, the branches can assign different generators to the same
symbol. Thus the same seed does not guarantee one common key in that code.
We did not execute it or determine whether its particular sampled pair had
this problem. The independently constructed fixed-key example above does not
depend on that issue.

## Reproduction and limits

Run `python scripts/deck_discrepancy.py` in a checkout without its generated
result, or import `controls` and `witness` to compare a replay in memory.
The entry point refuses to overwrite the result. The implementation uses only
Python's standard library and the literal settings in the
[frozen protocol](../results/deck_discrepancy_v1/PROTOCOL.json).
See the [saved witness](../results/deck_discrepancy_v1/RESULT.json),
[source capture hashes](../results/deck_discrepancy_v1/SOURCE_RECEIPT.json), and
[independent review](../results/deck_discrepancy_v1/REVIEW.json).

This construction does not explain the Eye mod-101 observations, frequency
profile or plaintext and is not proposed as its encoder. Existing constraints
on particular fixed-base cycle structures remain in force. Interpreting a real
shared ciphertext passage using this theorem still requires independently
justifying the shared-action premise and the common-key/reset convention.
The result keeps a broad deck family from being dismissed for an invalid
reason; it supplies neither a mechanism selection nor a decoder.

## Applying the bound to the registered Eye isomorphs

October 8 follow-up to the user's proposed isomorph test. This is an analytic
scope review of existing observations, not a fresh corpus run. The engineered
checksum layer of the earlier prototype adds no evidence for an Eye mechanism;
the discrepancy theorem does not supply a natural mod-101 explanation either.

The proposed necessary rule is valid with an explicit alignment. Suppose two
windows begin at the same absolute action count `t`, use a common key/reset,
and have identical plaintext actions throughout the windows. Their partial
output substitution `pi` is then a restriction of their entry-state discrepancy.
Define

```text
S = union of {a,b} over observed pairs pi(a)=b with a != b.
ceil(|S|/3) <= d <= t-l,
```

where `l` is a common initial ciphertext-prefix length and `d` is the number
of differing plaintext actions before the windows. Both endpoints of a
nonfixed pair must move in a bijection. Given a common initial state and this
family's injective decoder, the common ciphertext prefix implies common
actions and identical states through that prefix. Later ciphertext differences
do not count plaintext differences: two different states may emit the same
label for different selectors, or different labels for the same selector.

The rule falsifies that aligned model if `|S| > 3(t-l)`. It does not make an
arbitrary ciphertext-pattern map an entry-state discrepancy. That requires the
shared-action premise. Also, if markers update state differently before the
bodies, the common-body-reset argument must be established separately.

The [registered alignment table](AFFINE_ACTION.md#conditional-correspondence-families)
has ten comparisons that avoid E5. Nine start at different absolute indices.
The only equal-start pair is E1:40 / W1:40, length 9; indices include the marker.
Under marker-separated common reset its body start is 39. The pinned public
notebook reports a common 24-symbol initial body prefix. There are therefore
15 prior slots that could differ. Any nine paired outputs force at most 18
moved labels, so the support lower bound is at most 6. It cannot exceed the
available 15, whatever those nine pairs are. This is a proof that this coarse
test cannot reject that pair, not a proof of a compatible complete key.

If only the actions after the first output are shared, use the state just
after that first action as the anchor. The output map is still a restriction
of one discrepancy, but up to 16 preceding actions could now differ. The
same capacity argument remains inconclusive. The later
[anchor correction](SHIFTED_HOLDSWAP.md) explains why this distinction matters.

An unequal start cannot be charged as another three-label change. For example,
in the full-S83 witness above, `F_81` moves all 83 positions: it combines the
81-cycle with the disjoint hold swap. Two consecutive states along the very
same repeated-selector trajectory therefore differ on all 83 labels. One
unmatched action can do this with no aligned selector substitutions. Thus the
other nine comparisons need an explicit time-offset treatment, not `3d` alone.

## The time-offset treatment is already in the ledger

The earlier [rotating-frame method](HOLDSWAP_VERIFY.md) handles those offsets
exactly. It writes the position movement as a push permutation `B_old`; this
note uses right composition by the pull permutation `B = inverse(B_old)`.
These are the same transition family, since both emit the selected old card.
The saved conditional results have distinct premises:

| Assumed shared actions | Reset policy | Existing result |
| --- | --- | --- |
| Every action in the E4/W4 late30 window, including its first | Independent initial decks allowed | Already contradicted. Two equalities at columns 0 and 22 would make `B_old^3` map different rotating positions to the same position. The external-predecessor pattern also contradicts the full-action premise for a general fixed-slot permutation-action cipher. |
| Only columns 1 through `L-1` in the registered windows | One common initial deck | The saved 162-equality orbit graph rejects all 83 candidate hold labels, without a small-alphabet assumption. |
| Only those suffix actions | Independent initial decks | Not excluded by either certificate above. |

The two-equality certificate uses
`p(E4[68])=p(W4[71])` and `p(E4[90])=p(W4[93])`. Each message's rotating-frame
coordinate pair is respectively equal and distinct for every admissible
initial hold label. Independent reset gauges preserve those within-message
relations, so a common bijection cannot satisfy both equations. However, the
first equation is precisely column 0, which is removed in the weaker suffix
interpretation. Reusing that proof after dropping the equation would be wrong.

All these are conditional model tests. Ciphertext isomorphs do not establish
their plaintext interpretation; an equal-pattern plaintext word with changed
selectors is also not the identical-action word required here. The full-action
and suffix-only distinctions, plus the predecessor conflicts, were already
recorded in `SHIFTED_HOLDSWAP.md`. This review connects them to the new sparse
bound; it claims neither a new exclusion nor a new independent Eye validation.

Decision: retain these conditional rejections, keep broader deck models open,
and do not run the guaranteed-nondiscriminating support calculation on raw
bodies. A further isomorph test needs a new justified correspondence or a
constraint that does not presume shared plaintext. See the
[review receipt](../results/deck_discrepancy_v1/ISOMORPH_SCOPE_REVIEW.json).
