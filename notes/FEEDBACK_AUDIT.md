# Independent feedback audit, 2026-10-01

No plaintext or decoder is recovered here. `scripts/feedback_followup.py` reads
the corpus directly and imports no code from the original cipher tests. Its
independent sparse elimination reproduces all 192 correspondence audits, all
114 saved certificate sums, and all 16 alphabet bounds in
`results/nonlinear_feedback.json`. Planted nonlinear feedback, mixed-label,
bilinear two-symbol, contradiction and coordinate-collision controls pass;
both fields 83 and 101 have positive controls. No implementation error was
found in the original algebra or circular-interval bounds.

Run `python scripts/feedback_followup.py`. The full new output is
`results/feedback_followup.json`, including the frozen corpus SHA-256 and
all-scale witnesses for the new alphabet bounds.

## What is actually assumed

For each registered family, every window is assumed to encode the same
plaintext string at the same relative offsets. An equality-pattern match
does not establish that assumption. The tested common model is

`x[c_i] = a*p_i + F(c_(i-d))`.

The raw model fixes `x[c]=c`; the mixed model requires distinct ciphertext
coordinates `x[0]` through `x[82]`. The plaintext scale and coordinate map
are common across messages. Arbitrary F on the visible labels is also
arbitrary F on their injective coordinates, so this input convention loses
no generality for the tested lookup model.

The original full-context test uses the actual visible predecessors even
when they lie before a registered window. Its entry-omitted variant drops
the first d relative positions of *each* window. At all retained positions
the predecessor lies inside that window. This relaxation handles a reset
whose only subsequent state is the visible symbol d positions back. It
does not model a persistent hidden seed or a separate function per reset
occurrence. A two-symbol model similarly omits the first two positions.
Overlapping registered families are imposed simultaneously; these are
assumptions about plaintext correspondence, not independent observations
of known plaintext.

## Small certificates over the integers

Subtracting equal-plaintext equations gives
`x[ac]-x[bc]-F(ap)+F(bp)=0`. The following signed sums cancel every F term
over the integers, without field arithmetic. Therefore their conclusions
hold in any additive coordinate group, provided x is injective and the
listed correspondence assumptions hold. Every listed position is zero
based in `data/derived/messages.json`. All positions satisfy the original
entry-omitted policy.

| Lag | Signed equations | Forced coordinate equality |
|---|---:|---|
| 1 | 6 | x[6] = x[25] |
| 2 | 3 | x[21] = x[25] |
| 3 | 4 | x[41] = x[57] |
| 4 | 3 | x[19] = x[49] |

For lag 2, use these current-position pairs and their actual lag-2 inputs:

```text
E4[57], E5[58]: x[25]-x[26]-F(69)+F(31) = 0       (A)
E3[85], E4[94]: x[30]-x[26]-F(16)+F(31) = 0       (B)
E3[85], W4[97]: x[30]-x[21]-F(16)+F(69) = 0       (C)

-A+B-C: x[21]-x[25] = 0.
```

The first pair belongs to the last core (relative position 6) and the
17-position bridge (relative position 9). The other pairs belong to the
last long-gap family (relative position 10). All involved messages have
the same typed header, so separating F by that header does not remove this
certificate. Separating F by message does remove its cancellation.

For lag 4:

```text
E1[44], E2[49]: x[19]-x[49]-F(47)+F(6) = 0        (A)
E4[55], E5[56]: x[69]-x[31]-F(47)+F(7) = 0        (B)
E4[92], W4[95]: x[31]-x[69]-F(7)+F(6) = 0         (C)

A-B-C: x[19]-x[49] = 0.
```

Here A is first core relative position 4, B is last core relative position
4 / bridge relative position 7, and C is late phase relative position 24.
Unlike the lag-2 certificate, it spans two typed-header groups and needs a
common F across them.

The complete lag-1 and lag-3 signed equations, all predecessor positions,
all current values, and family membership are saved as
`integer_collision_certificates` in the new JSON. Their sums are
`+A-B-C+D-E+F = x[6]-x[25]` and
`-A+B-C+D = x[41]-x[57]`, respectively. They also span both typed-header
groups. The raw model contradicts these same identities because the
numeric residues in each forced pair are different modulo both 83 and
101.

## Header and message specificity change the conclusion

The two typed groups are the visible first five symbols after the marker:
`66,5,48,62,13` for E1/W1/E2 and `66,5,49,75,54` for the other six
messages. These are fixed before any new fitting.

The following counts are the same in fields 83 and 101. Each cell lists
forced equal ciphertext-coordinate pairs for lags 1, 2, 3, 4.

| Mixed-coordinate F scope | Full context | First d positions omitted |
|---|---|---|
| Common to all messages | 2628, 2349, 2416, 2279 | 1, 1, 1, 1 |
| Separate per typed header | 1, 2, 1, 2 | 0, 1, 0, 0 |
| Separate per message | 0, 0, 0, 0 | 0, 0, 0, 0 |

The raw numeric model is inconsistent at all four lags for all three
scopes, with either entry policy. The mixed model with a separate F per
message survives the necessary linear condition. A zero forced-pair
count does not prove that a simultaneously injective assignment exists,
and no passing arbitrary table is a recovered rule.

## Explicit two-symbol models

The ordered-pair table `F(c_(i-1),c_(i-2))` and the separable form
`F1(c_(i-1))+F2(c_(i-2))` avoid all tested correspondence contradictions,
including full context, for raw and mixed coordinates in both fields.
This materially shows that the single-predecessor exclusions cannot be
extended to general two-symbol state. The unrestricted pair model has
too many unobserved states to establish a decoder.

Two low-degree raw arithmetic forms were tested exactly: an affine
function of the two predecessors and the complete quadratic polynomial
(including both squares and the product). Both fail even with separate
coefficients per message and with the first two positions omitted.
The raw forms `b*c_(i-1)+F(c_(i-2))` and
`F(c_(i-1))+b*c_(i-2)` also fail for each of the three scopes.

For the narrower common rule `F(c_(i-1))+lambda*F(c_(i-2))`, every lambda
in each field fails in raw coordinates. With mixed coordinates, every
lambda fails with full context and every lambda survives the necessary
condition after omitting the first two positions. This is boundary
sensitivity, not a discovered coefficient. No low-complexity actual
update rule or meaningful content follows from these passing systems.

## Alphabet bounds without correspondence assumptions

For any fixed predecessor state, differences between raw current outputs
equal a times differences between plaintext codes. Thus after one common
inverse scale, each state's successors must fit a cyclic interval of K
consecutive residues. Minimizing the worst interval width over *every*
nonzero scale gives the following lower bounds for an arbitrary ordered
two-symbol lookup. The JSON supplies an observed state and actual
successor coordinates for every scale, so the global minimum can be
checked independently; one witness at the best scale alone would not
certify that minimum.

| Reading order | Field | Shared F | Typed-header F | Message-specific F |
|---|---:|---:|---:|---:|
| Forward | 83 | 42 | 40 | 30 |
| Forward | 101 | 50 | 49 | 36 |
| Reverse body | 83 | 41 | 38 | 23 |
| Reverse body | 101 | 49 | 46 | 26 |

The reverse experiment keeps the marker separate, reverses every other
symbol, and preserves the *original* typed-header groups. Marker inputs
and outputs are omitted. Witness positions refer to the selected stream;
for reverse body, reverse index i maps to original index `len(seq)-i`.

These are necessary bounds, not proofs of an attainable alphabet size.
They exclude a forward raw ordered-pair lookup encoding 27 consecutive
codes even with a separate table per message. They leave reverse
message-specific pair feedback open at 27 codes. Neither arbitrary
nonconsecutive plaintext codebooks nor unknown mixed ciphertext
coordinates are covered by the interval calculation.

The next actual decoder must therefore explain the registered motifs
without relying on the excluded common single-predecessor mechanism;
it can instead weaken the same-plaintext assumptions, use a richer
state/update, use message-specific mixed coordinates or functions, or
use a different alphabet/readout. Those alternatives still need a
concrete generating rule and content that explains all nine messages.
The solve goal remains active.
