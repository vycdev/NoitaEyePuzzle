# Affine repeated-output ranks for fixed-depth insertion

This is an exact consequence of the `remove selected; insert at k` operation
defined in [the reviewed primary implementation](https://github.com/trapperl/noita-eye-puzzle/blob/main/harness/mech.py).
It is about that mathematical model only.

After the first event, the previous ciphertext label is the pivot at rank `k`.
Assign one latent owner tag to each of the other `N-1=82` labels. Each tag has
one fixed binary side bit `L_s`: 1 means its owner slot is in the left list and
0 means right. Exactly `k` bits equal 1. The tag owner of a nonpivot label
routes by ciphertext alone: when current output `c` replaces old pivot `z`,
exchange their owner tags, so `c` receives `None` (pivot) and `z` receives
`c`'s former tag. If `c=z`, this is a no-op.

For a label `c` that has appeared before and is not the current pivot, let
`S(c,t)` contain every other previously emitted label whose last output time is
later than `c`'s last output time, excluding the current pivot. `S` is determined
by the ciphertext history and the deterministic owner routing. Its members are
exactly the more-recently-emitted nonpivot labels whose side can affect `c`'s
rank. Let `n=|S|`, let `L_c` be the side bit of `c`'s owner tag, and sum `L_s`
over the owner tags of labels in `S`.

The ordered-list invariant gives:

- on the left, `c` is at rank `k-1-Σ_{s∈S}L_s`;
- on the right, `c` is at rank `k+1+n-Σ_{s∈S}L_s`.

Both cases combine to the affine expression

```text
rank(c,t) = k + 1 + n - Σ_{s∈S(c,t)} L_s - (n+2)L_c.
```

To see the list invariant, initially all never-emitted labels remain in their
initial relative order. A left output removes its label from the left list and
appends the old pivot, so previously emitted left labels are ordered by
increasing last-output time toward the pivot. A right output removes its label
from the right list and prepends the old pivot, so previously emitted right
labels are ordered by decreasing last-output time from the pivot. Never-emitted
labels remain beyond those recent labels on each side. Therefore the rank of a
repeated label depends only on its side and on which more-recent labels share
that side, not on the initial order of never-emitted labels.

Now center each bit by `x_s=2L_s-1 ∈ {-1,+1}`. Since there are 82 tags and
`k=ΣL_s`, substitution yields

```text
rank(c,t) = 41 + 1/2 ( Σ_all x_s - Σ_{s∈S(c,t)} x_s - (n+2)x_c ).
```

For a known plaintext candidate and an injective stationary plaintext-to-slot
map `R`, every repeated ciphertext output at time `t` imposes
`R[plaintext[t]] = rank(c,t)`. If the same plaintext symbol occurs at two
repeated-output events, their right-hand affine expressions must be equal. The
resulting homogeneous system is `D x=0`, with no products of side bits.

This enables a cheap necessary recovery gate. Over a chosen odd prime greater
than 83, full column rank 82 rules out every ±1 vector. Rank 81 leaves one
projective null direction; a ±1 solution can exist only if that direction is
proportional to a sign vector. Verify the resulting candidate sign vector(s)
against the original integer equations before accepting it. If rank is at most
80 modulo that prime, report unresolved; modular rank loss cannot justify
exclusion. The homogeneous constraints have the expected global mirror
symmetry `x→−x`, which complements `k` and each recovered rank `R→82−R`.

Immediate repeated ciphertext labels are the pivot and instead impose rank
`k`. First occurrences are not covered by this rank formula because their
within-side initial order is unknown. Thus the linear system can determine
side variables and many used character ranks without supplying a complete
decoder. A complete known-plaintext witness still needs consistent ranks for
every used character, initial-order bindings from first occurrences, a full
re-encryption, and the declared reset/framing policy.

Independent synthetic checks in `attempt_03` compared this affine expression
against literal full-permutation ranks on 42 events and 22 repeated outputs
across four fixed 7-card controls. This is a small algebra/control check, not an
Eye-data result.
