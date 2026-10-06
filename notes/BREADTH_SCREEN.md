# Three distinct mechanisms after the character-language searches

The user requested broader parallel investigation on 2026-10-04. The recent
English/Finnish character searches produced no verified plaintext. Changing
their language again would retain the same main cipher assumption, so this
batch instead examined coordinate fractionation, graph paths and variable-length
codewords. These are three separate hypotheses. **No solution was recovered.**

| Hypothesis | New work | Outcome |
| --- | --- | --- |
| Mix coordinates in blocks, then regroup them into visible trigrams | Exact support screen over all relevant block lengths, in both complete digit-stream directions | All 272 settings require at least 83 shared codewords; no alphabet of at most 30 characters fits this model. |
| Each label names one directed graph edge with different endpoints | Equality constraints with short contradiction certificates | The combined sample and each of eight separate bodies contradict this model. |
| Each label emits one fixed string of 1–3 letters | Tiny exact word-equation prototype and independent exhaustive controls | Controls passed; no Eye or historical-source screen performed yet. |

## Coordinate fractionation

Give each plaintext character one distinct, otherwise arbitrary coordinate
triple in a 5 by 5 by 5 cube. For each block of B characters, write the first
coordinates, then second coordinates, then third coordinates. Regroup that
digit stream into visible trigrams. Decoding splits each 3B-digit block into
three equal runs and zips the corresponding positions back together.

The screen uses the canonical base-5 expansion of the observed trigram
values. Each body resets the block boundary, its initial marker is omitted,
and a short final block uses its actual length. Both the forward and reversed
**complete digit stream** are tested. This is not reversal of token order
while retaining each token's digit order. Periods 1–136 cover every positive
integer period for these bodies: larger periods are identical to a whole-body
block because the longest body has 136 tokens.

If the unknown shared character alphabet has K members, the reconstructed
coordinate triples can have at most K distinct values. This necessary condition
does not require knowing which character occupies which cube cell. A common
digit relabeling or a permutation of recovered coordinate axes cannot shrink
that support. Arbitrary digit-position shuffles within cipher trigrams are
outside the screen.

The fixed controls pass 18,768 encode/decode boundary checks. Four constructed
plants use periods 2, 5, 67 and 136, with 27- or 30-character keys. Each recovers
the planted codewords and plaintext using its known key. The first three
periods are uniquely supported; whole-body period 136 retains the expected
direction ambiguity. Four digit-count-preserving shuffles have no support of
30 or fewer. These are capability controls, not a significance test, and they
do not reproduce every observed property of the Eye messages.

The sole new first-eight screen completed with **minimum shared support 83**,
attained at period 1 in both directions. None of the 272 settings passes the
27- or 30-character caps. This exactly rejects the stated small-alphabet
coordinate-block model. It does not reject other fractionation, arbitrary
transposition, homophones per character, polygraphic alphabets, framing or
stateful encodings.

## Fixed directed edges

Let a label c name one fixed directed edge, with endpoints T(c) and H(c), and
require T(c) != H(c). Every consecutive pair c,d forces H(c) = T(d). Union-find
computes the forced equality classes. If an edge's endpoints merge, a chain of
observed adjacencies proves a contradiction. Otherwise the distinct equality
classes themselves supply a compatible graph. Parallel edges and separate
body entry states are allowed; a passing graph would not supply semantics.

The no-self-loop condition is an additional hypothesis. Absence of adjacent
equal ciphertext labels does not establish it. Models where a label acts on
different edges depending on state, or denotes a displacement, are different
models and remain outside this result.

Five named controls and 562 independent tiny cases pass, covering 76,635
literal endpoint partitions and 1,124 reversal/relabeling comparisons.
The actual combined sample is rejected by just three observed adjacencies:

| Observation, zero-based body positions | Forced equality |
| --- | --- |
| east3 positions 126–127: 1,0 | H(1) = T(0) |
| west2 positions 81–82: 1,25 | H(1) = T(25) |
| west1 positions 31–32: 0,25 | H(0) = T(25) |

Together they force T(0) = H(0), contrary to the premise. Each of the eight
individual bodies also supplies its own contradiction, with certificate
lengths 5–15. Thus giving each body a different fixed graph does not rescue
this particular loop-free-edge interpretation. Reversal is equivalent to
swapping all edge endpoints and needs no second actual search.

## Variable-length codewords

The new prototype solves a specified, complete target as a word equation.
Each observed label emits one shared nonempty string of length 1–3. At the
first occurrence it tries the possible target prefixes; later occurrences
must emit that same string. The map is shared between bodies. Exhausting the
finite search rejects only that fixed target; reaching the node cap returns
UNKNOWN without a key.

A plant with mappings 0=TH, 1=E, 2=RE is recovered where a one-character map
cannot work. Other controls exercise three-character tokens, inconsistent
shared keys and budget exhaustion. All nine named controls and 15,330
comparisons against a literal enumeration oracle passed with zero mismatches.
There are 800 legitimate tiny matches, reinforcing that a short fit alone
does not establish the Eye mechanism.

This implementation deliberately accepts at most two bodies and 16 total
cipher positions. It is a capability prototype, not a full-message decoder.
A future source search needs full-body calibration and a fixed source, complete
offset/length accounting, explicit search limits and independent validation.
Unfinished offsets must remain UNKNOWN. Richer state, empty emissions, escape
commands and general compression are outside this prototype.

## Artifacts and reproduction

The [actual result](../results/breadth_first_eight_v1.json) retains all 272
support rows, nine graph decisions with certificates, the first-eight bodies,
source/control identities and the immutable-reader receipt. The exclusive
start marker was written before raw input was opened; the ninth numeric record
was not decoded. This sample has been used in earlier research and is not an
untouched validation set.

Sources: [fractionation](../scripts/breadth_fractionation.py),
[graph edges](../scripts/breadth_edge_trace.py),
[word equations](../scripts/breadth_polygraphic.py), and
[first-eight driver](../scripts/breadth_first_eight_screen.py).
All three synthetic results are retained in the corresponding
`results/breadth_*_controls_v1.json` files. The unchanged promoted sources have
the same byte hashes as the original scratch prototypes recorded by the controls.

With the checked sources and controls, choose fresh paths for reproduction:

```text
python scripts/breadth_first_eight_screen.py --started scratch/breadth_reproduction_STARTED.json --output scratch/breadth_reproduction.json
python scripts/breadth_edge_trace.py --output scratch/breadth_edge_controls_reproduction.json
python -c "import sys; sys.path.insert(0, 'scripts'); import breadth_fractionation as f; print(f.controls())"
python scripts/breadth_polygraphic.py
```

An independent [saved-result audit](../scripts/breadth_independent_audit.py)
confirmed all 272 support rows and all nine graph certificates using its own
coordinate reconstruction and literal adjacency-chain checks. It checked
source/marker identities and receipt metadata without importing the producer,
opening raw input or rerunning the actual screen. Input byte hashes were not
reconstructed in that audit. Its [receipt](../results/breadth_independent_audit_v1.json)
and the original start marker are retained. Run it without writing a new file:

```text
python scripts/breadth_independent_audit.py
```

These checks verify the computation under the declared assumptions. They do
not turn the two scoped exclusions or the polygraphic controls into a solution.

## Body-local fractionation axes

A separate finite screen tested a body-specific extension of the coordinate
fractionation rule. For each body independently, it tried all six fixed
permutations of the three base-5 digit positions within each ciphertext
trigram, forward or reversed reading of the resulting whole digit stream, and
every reset-aligned period from 1 through that body's length. Each block is
deinterleaved into its three coordinate rows; a final short block uses its
actual width. This differs from the earlier common-axis menus, which required
one input-trigram permutation across all bodies.

All 10,968 settings completed. The minimum decoded-triple supports for the
eight bodies were 56, 56, 61, 55, 67, 65, 61, and 63. Any shared injective
codebook fitting every body must contain at least the largest per-body
minimum, 67 triples, so this exact menu cannot fit a codebook of at most 30.
This is a necessary support bound, not a construction of a shared codebook or
a decryption. Independent reproduction matched every setting's support and
ordered decoded-vector digest in the [comparison receipt](../results/framing_body_local_root_actual_v1/COMPARISON.json).
The complete per-setting records and frozen source/menu are in
[`result.json`](../results/framing_body_local_actual_v1/attempt_02/result.json)
and [`STARTED.json`](../results/framing_body_local_actual_v1/attempt_02/STARTED.json).

The first synthetic positive used only 27 triples from the 0–2 digit cube,
making every digit permutation trivially remain inside that cube. It is
preserved but not relied on for validation. A strengthened synthetic control
sampled 27 triples from the full 125-triple space and passed 720 complete
vector round trips, including 672 partial-final-block cases; an independent
full-space control also passed. These controls validate the implementation,
not natural-text recovery. Only the previously reused first eight bodies were
screened; no ninth message was used.

## Leading short-block framing

The next finite model relaxes the aligned first block. Each body independently
chooses its input-trigram digit-slot permutation, whole-digit direction,
period `B=1..n`, and `q=0..B-1`. With `q=0`, blocks start aligned. Otherwise
the first `q` tokens form a separately serialized short block, followed by
full `B`-token blocks and an actual-width tail. Each block has three coordinate
rows, which are zipped into triples. This does not model a cut inside an
already serialized block or arbitrary subsequent widths. Periods above `n`
produce no new partition: a short leading block and tail, or one whole block.

Both implementations completed **639,132 settings**. The per-body minimum
supports are **54, 56, 61, 53, 64, 62, 59, 61** in the standard body order.
No setting has support at most 30. Any shared injective codebook needs at
least 64 triples in this model, although the per-body relaxation does not
construct such a shared codebook. The implementations agree on every decoded
vector through an ordered record-stream digest, as well as all minima, first
minimizing settings, minimizing vectors and support counts. See the
[source and record audit](../results/recency_framing_checkpoint_v1/REVIEW_RESULT.json)
and [cross-implementation comparison](../results/leading_block_producer_v1/comparison_v1/RESULT.json).

The earlier design's attempt05 applied reversal twice in its menu and is
invalid as support evidence. The actual scanners use the corrected semantics.
Root controls include 18,480 inverse round trips, 84 cases using all 125 triples,
and a full tiny-menu record comparison; producer controls independently check
1,056 oracle vectors and 84 full-domain cases. The actual-used producer source
is pinned and verified. Earlier producer control attempts01/02 have missing
historical source snapshots and are not relied on. A first wrapper preflight
failed before launch; the successful wrapper checked the current frozen
sources and imposed a total 55-second child limit. All bodies completed.

These results reuse the first eight bodies with markers omitted. They provide
neither plaintext nor an all-nine explanation, and do not exclude other
framings, larger or noninjective codebooks, or different coordinate mechanisms.
