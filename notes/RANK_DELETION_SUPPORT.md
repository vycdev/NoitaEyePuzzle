# A support bound for previous-symbol deletion under any fixed order

The isolated first eight bodies require **at least 42 distinct ranks** in the
model below, whatever its fixed alphabet order. A contiguous rank interval
requires all 82 available ranks. These are necessary bounds, not a decoder
or a recovered key.

## Model and proof

Fix an arbitrary ordering of 83 output labels. At each event, delete the
previous output from that order and select the next output by its zero-based
rank in the remaining list. One fixed rank book `A` is shared across all
bodies. Each body may have its own initial seed. The order stays fixed;
deletion affects the current selection list and does not permanently reorder
the alphabet.

Let `p(y)` be the position of the selected output `y` in the full order, and
let `x` be the previous output. The selected rank is

`d = p(y) - [p(x) < p(y)]`.

Consequently `p(y)` is either `d` or `d+1`. Across every body, all output
positions therefore lie in `A union (A+1)`. For `k=|A|`, this union has at most
`2k` positions. If `A` is any contiguous interval, it has at most `k+1`.
The bound is independent of the labels' unknown order, the seed, language,
and any proposed equalities of plaintext across messages.

The arbitrary-book bound is sharp as a structural statement. The synthetic
rank book `0,2,4,...,80,81` has 42 ranks, and a literal 123-event stream under
a shuffled order emits every one of the 83 labels. This demonstrates only
that full inventory alone cannot require more than 42 ranks. It is not a fit
to the Eye sequences or evidence that a 42-rank Eye key exists.

## Controls and first-eight certificate

The [producer controls](../results/rank_deletion_support_controls_v1/COMPLETION.json)
enumerate all 4,094 rank books for alphabet sizes 2 through 12, checking
229,374 literal deletion/selection transitions. Their attainable output
unions equal `A union (A+1)`, and the smallest rank book reaching every label
has size `ceil(N/2)`. The separate 83-label sharpness stream round-trips exactly.

An [independent preflight](../results/rank_deletion_support_independent_v1/preflight.json)
reproduces the control counts, sharpness stream and inverse, and checks the
formula and framing slices. It also checks round-trips from every possible
seed. The reversed framing uses the same target set as the original sequence
with its last symbol removed; the count does not depend on traversal order.

The [inventory protocol](../results/rank_deletion_support_actual_v1/STARTED.json)
was recorded before reading or hashing the isolated input. It counts three
declared policies, with no fitted alphabet order or text:

| Body framing | Pooled output labels | Arbitrary rank book | Contiguous rank book |
| --- | ---: | ---: | ---: |
| Every body symbol is an output; external seed | 83 | At least 42 | At least 82 |
| First body symbol is the forward seed | 83 | At least 42 | At least 82 |
| Last body symbol is the reverse-reading seed | 83 | At least 42 | At least 82 |

The [completed certificate](../results/rank_deletion_support_actual_v1/COMPLETION.json)
saves per-body counts and every pooled target set. The input is the same
previously reused eight-body, 914-event snapshot used in the recent work;
initial markers and the ninth actual body were not accessed. This is a
deterministic inventory consequence, not a statistical discovery or blind test.

The [independent actual audit](../results/rank_deletion_support_actual_independent_v1/COMPLETION.json)
recounts the isolated input with separate code and matches every per-body
count, all three pooled label sets, and both derived lower bounds. Its fresh
protocol and source pins precede input access. Neither implementation searches
over alphabet orders or consults the ninth actual body.

The saved per-body counts give a further
[analytic corollary](../results/rank_deletion_support_actual_v1/independent_body_corollary.json).
West4 has 68 target labels under each of the three policies. Even if each body
chooses its own static order and fixed rank book, that body alone therefore
needs at least 34 arbitrary ranks, or 67 contiguous ranks. Thus independent
body keys do not rescue books of at most 33 arbitrary ranks. This consequence
was derived after the inventory audit; it is not another input trial.

## What this closes and leaves open

The result excludes every shared rank book of size at most 41 within this
fixed-order, one-deletion model and these framing policies. A direct
one-rank-per-character encoding with 26, 27 or 30 ranks is therefore impossible
under these assumptions. The weaker body-specific result still excludes
books of at most 33 even without a shared order or book. These bounds do not
identify or exclude a language under arbitrary encodings. Changing the order
within a body, using more distinct ranks, multiple ranks per character, or
interpreting different physical units are different hypotheses.

The [earlier triangular decoder](TRIANGULAR_DECODER.md) already implements
this primitive for numeric and complemented orders with full radix-82 byte
packing. The present result extends a support restriction to **every** fixed
order; it neither repeats that byte-format menu nor excludes the full-radix
representation itself. With all ranks allowed, any repeat-free sequence can
be represented, so a content or format prediction is still needed.

The original [design review](../results/repeat_suppression_design_v1/review.json)
and its synthetic controls are retained. Its general-book synthetic case
checks target containment; the later independent sharpness control supplies
the full explicit forward/inverse replay described above.

## October 9: an unknown history length does not rescue small rank books

The [generalized family](../results/history_exclusion_v1/DESIGN.md) removes the
`k` most recent **distinct** prior outputs from the static order before selecting
a rank. The order and rank book remain fixed within a body. Initial history is
arbitrary; every marker-omitted body symbol is an emitted event, with no hidden
interior emissions or resets. This extends the one-deletion model to every
fixed memory length, rather than testing a menu of guessed orders or keys.

If the emitted label has full-order position `p` and selected rank `d`, then
`p=d+h` for some `0<=h<=k`. A rank book `A` can therefore emit at most
`(k+1)|A|` distinct labels; a contiguous book of size `K` emits at most `K+k`.
If a label returns after `g` distinct intervening labels, it is still excluded
whenever `k>g`. Thus each record gives a key-independent upper bound on memory.
Combining its inventory and return witness bounds the rank book without a
search over either memory or order.

The [first-eight certificate](../results/history_exclusion_v1/RESULT.json)
contains a particularly short witness. East3 has **67 distinct output labels**
and `13,60,13` at zero-based body indices **26,27,28**. Consequently its `k`
is at most 1 and its rank book needs at least `ceil(67/2)=34` ranks. This
holds even when **every body has an independent order, book and fixed memory
length**. At most 33 ranks is impossible for this whole stationary-history
family; a direct one-fixed-rank-per-character encoding with 26, 27 or 30
characters cannot fit. This does not exclude a language using multiple ranks
per character or another unitization.

Under the stronger common-memory/common-order/common-book assumption, the
pooled 83-label inventory retains the old lower bounds of **42 arbitrary ranks**
or **82 contiguous ranks**, now without assuming the memory length in advance.
If the memory is common but orders/books differ, West4's 68 labels give the
34-rank bound too. Do not pool inventories when the underlying orders or books
differ, or transfer a memory bound between bodies when memory lengths differ.

The [literal controls](../results/history_exclusion_v1/CONTROLS.json) cover
7,538 support cases, 51,366 transitions and 24,344 encode/decode roundtrips,
including empty and partial initial histories. The proof and the
[independent replay](../results/history_exclusion_v1/REVIEW.json) establish
scope; finite controls alone are not the universal argument.

Two implementation failures are preserved. A hand-written positive fixture
reversed its most-recent-first history; the [one-line correction](
../results/history_exclusion_v1/CONTROL_CORRECTION.json) preceded actual-input
access. The first packet run then assumed dictionary rows where the stored
format uses two-element lists. The [schema repair](
../results/history_exclusion_v1/PACKET_REPAIR.json) preserves the failed source,
the original freeze and the repaired freeze. All mathematical function ASTs,
the input, model and budget stayed unchanged. The repaired source was frozen
after that disclosed access, so this is not a fresh or blind validation claim.

Reproduce with Python 3.10 or later:
`python scripts/history_exclusion.py actual --input results/coordinate_order_eye_v1/REPRESENTATION.json --output <fresh-result-path>`.
No key solver, plaintext scoring, ninth body or new checksum test ran. Changing
order or rank book over time, adaptive memory, hidden resets/events, or larger
rank alphabets remain outside this exclusion. Passing the necessary bounds
would establish neither a compatible key nor an exact minimum. No community
novelty, mod101 explanation, or decoded content is claimed.
