# A whole-family bound for fixed overlapping codewords

The first-eight adjacency graph is connected on all 166 head/tail vertices
for its 83 labels. This extends the earlier width-two and width-three checks
to **every fixed width and overlap** under the same injective-codebook premise.
It is a generalization of existing evidence, not an independent discovery of
another cipher and not an Eye decoding.

## Model and exact bound

Give each label c a distinct word W_c of length w over an alphabet of K
characters. Every adjacent ciphertext pair c,d requires the last r characters
of W_c to equal the first r of W_d, with 1 <= r < w. All bodies use the same
codebook and overlap. Body boundaries are separate; no artificial adjacency
is added between messages.

Form a bipartite graph with vertices H_c and T_c for each label, and edge
H_c--T_d for each observed adjacency c,d. If this graph is connected, then for
each offset j < r, every W_c[w-r+j] and every W_d[j] must have the same value.
Consequently every prefix and suffix character is independent of the label.

- If 2r >= w, those boundaries cover the whole word. All labels have the same
  word, contradicting injectivity when more than one label occurs.
- If 2r < w, only m = w-2r middle characters can distinguish labels. Thus
  N <= K^m, where N is the number of observed labels. This bound is exact:
  choose constant common boundaries and N distinct middle words. The resulting
  codebook satisfies every adjacency, whatever the streams contain.

Overlapping boundaries can force additional equalities between their shared
characters, but cannot restore label-dependent characters. Connectivity is
essential: words 01 and 10 fit the alternating two-label stream at w=2,r=1;
its bipartite graph has two components, so the theorem does not apply.

## Actual result and scope

The [frozen screen](../results/overlap_family_actual_v1/STARTED.json) used only
the isolated first-eight bodies, with initial markers omitted. Its
[result](../results/overlap_family_actual_v1/result.json) contains 906 observed
adjacencies, 764 distinct pairs, one component of size 166, and a 165-edge
spanning certificate with body names and positions.

| Width w | Overlap r | Free middle characters | Exact implication |
| --- | --- | --- | --- |
| Any w | 2r >= w | 0 | No injective codebook |
| Any w | w-2r = 1 | 1 | At least 83 characters |
| 4 | 1 | 2 | At least 10 characters |
| 8 | 3 | 2 | At least 10 characters |
| 12 | 1 | 10 | At least 2 characters |

For example, w=4,r=1 survives an ordinary letter-alphabet bound, but the
universal construction alone has no linguistic meaning. Compatibility is
not a proposed plaintext. The result does not cover homophonic label-to-word
maps, variable lengths or overlaps, different codebooks per body, transposed
streams, or unrelated stateful mechanisms. The first eight are reused research
data. No ninth-message numeric input was accessed in this follow-up.

## Validation and reproduction

The producer's controls compare 124 small cases against literal injective
word enumeration, verify 120 attaining constructions, and retain the
disconnected counterexample. An independent mathematical review and its
separate synthetic checks are preserved in
[the independent design record](../results/overlap_family_independent_design_v1/DESIGN.md).
That review's initial harness failure and corrected attempt remain preserved.
The [independent actual audit](../results/overlap_family_actual_independent_v1/COMPLETION.json)
rebuilt the graph, checked every certificate edge against the isolated input,
and verified all ten width/overlap illustrations using its own per-coordinate
equality construction. Its two superseded hash-field attempts are preserved;
the third attempt used the correct root completion receipt and passed.

The [implementation](../scripts/overlap_family_invariant.py) writes an exclusive
STARTED record before tests or input reads. Use fresh output directories:

```text
python scripts/overlap_family_invariant.py controls --output results/overlap_controls_new
python scripts/overlap_family_invariant.py actual --controls results/overlap_controls_new/result.json --output results/overlap_actual_new
```

The exact input digest is parsed from the isolated-input brief before opening
or hashing the input. Existing broader repository rebuilds are unnecessary.
