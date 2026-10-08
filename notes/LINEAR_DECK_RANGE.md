# Raw linear deck differences cannot stay in the Eye alphabet

October 8, 2026. **A conditional family result; no Eye plaintext recovered.**

This tests a different output law from the
[label-readout potential theorem](DECK_CHECKSUM_POTENTIAL.md). Instead of reading
one card and asking whether its output has a potential, start with a linear
potential on the whole deck and emit its change. The raw 0..82 alphabet already
prevents this construction on the full permutation state space.

## Model and conclusion

Let `q` be any permutation of the labels `C={0,...,82}` and let
`F_w(q)=sum_j w_j q(j)` in F101, for arbitrary fixed coefficients `w`.
For an arbitrary fixed position permutation `T`, composition is
`(q T)(j)=q(T(j))`. Emit the canonical residue

```text
c(q,T) = F_w(q T) - F_w(q) mod 101.
```

If `c(q,T)` must lie in `C` for **every** deck `q`, then `T` preserves `w` and
`c(q,T)=0` for every deck. Thus an encoder with this output law, unrestricted
deck states, and every action legal everywhere cannot emit a nonzero symbol.
This quantifies over all coefficient vectors, initial decks and fixed actions,
not a bounded list of keys. A nonzero-output example meeting all these premises,
or a flaw in the argument below, would falsify the conclusion.

## Proof

Reindex the first sum and put `a_j=w_(T^-1(j))-w_j`. Then
`c(q,T)=sum_j a_j q(j)` and `sum_j a_j=0`.

If `a` is constant, this zero sum and the invertibility of 83 imply `a=0`,
which gives the stated zero-output case. Otherwise apply Theorem 1.1 of
Grynkiewicz, Philipp and Ponomarenko,
[Arithmetic-Progression-Weighted Subsequence Sums](https://vadim.sdsu.edu/gpp.pdf)
([arXiv version](https://arxiv.org/abs/1102.5351)). Their bound for pairing a
sequence with consecutive integer weights gives at least 83 distinct sums:
take the additive group F101, coefficient sequence `(a_j)`, and weights
`0,...,82`. The required absence of a proper subgroup coset containing the
sequence is exactly nonconstancy in this prime-order group. Repeated
coefficients are allowed.

Write this image as `S`. Complementing every card label, `q(j)->82-q(j)`,
is another allowed deck and negates the sum, so `S=-S`. If all outputs lay
in `C`, then `S` would lie in

```text
C intersect (-C) = {0} union {19,...,82}, of size 65.
```

The lower bound 83 contradicts the upper bound 65. Hence `a=0` is necessary,
equivalently `w_(T^-1(j))=w_j` for every position. This proves the claim.

The same argument works for any prime `p` and `2<=n<p`, with a full deck
`0,...,n-1` and an Fp-linear potential: the image lower bound is `n`, whereas
the symmetric part of that raw alphabet has size `max(1,2n-p)<n`.

## Boundaries that matter

The full permutation orbit is essential to the cited bound. On a fixed parity
coset of A83, the conclusion also holds for an action whose difference vector
`a` has a repeated coordinate: exchanging the equal-coefficient positions
changes parity without changing the sum, so both parity images equal the full
image. **All-distinct coefficient vectors on A83 are not settled here.**
Complementing 83 labels is odd and exchanges the two parity cosets; it does
not establish symmetry inside one coset.

An added output bias changes the conclusion. For `T(j)=j+1 mod83` and
`w_j=j/83`, the difference is `q(0)-41`; adding 41 gives exactly `q(0)` in
0..82. That bias also changes a length-L sum by `41 L`, so this example does
not supply the observed raw checksum closures. The control script verifies
this escape explicitly instead of treating the biased model as excluded.

Nonlinear potentials, smaller reachable deck orbits, state-dependent action
legality, other numeric label assignments and extra state remain open. The
observed range of nine finite messages does not establish a global range
restriction on every possible deck. No-repeat, flatness and shared headers
are not needed for this obstruction; it is not a general rejection of deck
ciphers or proof that the observed mod-101 sums arise from a potential.

## Verification

Two independent reviewers checked the primary theorem and its application.
The [frozen protocol](../results/linear_deck_range_v1/PROTOCOL.json) and
[result](../results/linear_deck_range_v1/RESULT.json) cover exhaustive small
zero-sum coefficient controls, the repeated-coordinate parity argument, and
the 83-card biased escape. The [review](../results/linear_deck_range_v1/REVIEW.json)
records independent checks. These controls are not the proof or a planted-key
recovery gate. No Eye inputs or reserved ninth-message data are used, and no
community-first discovery is claimed. Regenerate with Python's standard library:

```text
python scripts/linear_deck_range.py
```
