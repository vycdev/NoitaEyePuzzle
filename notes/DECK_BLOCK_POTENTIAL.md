# Action-dependent readouts and a deck divided into blocks

October 9, 2026. **Conditional family reduction; no Eye decoder.**

Lymm's [Extended Group Autokey (XGAK)](https://github.com/Lymm37/eye-messages/wiki/Extended-Group-Autokey-%28XGAK%29)
allows each plaintext symbol its own fixed permutation and readout position.
This source motivates dropping the earlier fixed-hold restriction. The checksum
equation below is our additional hypothesis, not a claim made by that source.
The source page was inspected directly; no community-first claim is made.

## Family and conclusion

Partition 83 positions into arbitrary nonempty blocks A. A reference deck q0
assigns a fixed label set to each block. Let K be the direct product of the
full symmetric groups on the blocks, and Q=q0 K: **every rearrangement within
every block** is included. Each plaintext action has a fixed block-preserving
permutation T and arbitrary pre-update readout r_T. It emits c=q(r_T) and
updates q to qT, where composition is (qT)(j)=q(T(j)). A post-update readout
h_T is equivalent when r_T=T(h_T).

Every action is legal at every state. Assume one arbitrary, possibly nonlinear,
potential F:Q->F101 and one common bias b obey

```text
F(qT)-F(q) = q(r_T)-b
```

for every state and action. A common nonzero scale can be absorbed into F.
All initial arrangements, block partitions, fixed actions, readouts, biases and
potentials are quantified. There is no bound on the number of plaintext symbols.
An **active block** is one read by at least one action; it need not be the only
kind of block that actions move. Body resets may choose any member of Q, but
cannot move labels between blocks.

**Reduction:** the observable output is a collection of independent cyclic
pools. Each active block has one fixed cycle and readout. An action reading it
advances that cycle once and fixes every other active block. Different actions
can still differ on unread blocks; those differences cannot affect any output.

Universal no-adjacent-repeat forbids singleton active pools, so there are at
most floor(83/2)=41 active pools. The already independently checked first-eight
corpus needs at least 78 such pools. Thus this entire stated family is rejected
by existing evidence, without a new raw-input or key-recovery run.

This does **not** reject XGAK generally. Its potential might exist only on a
smaller reachable orbit, instead of on all Q; its checksum need not be a state
potential at all; actions or legality might depend on extra state. The observed
selected sums do not establish our universal equation or no-repeat premise.

## Proof of the reduction

For a block A of size n let mu_A be the mean of its fixed labels in F101.
Since n<=83<101 this is defined. Average the potential equation over Q.
Right multiplication by T permutes Q and each label of A appears equally often
at r_T, so any action reading A forces mu_A=b.

Put v_j(q)=q(j)-mu_A for j in A and L(w)=sum_j w_j v_j. The kernel of L is
exactly the coefficient vectors constant within each block. One direction is
the zero sum of the centered coordinates. For the other, vary a deck by a
swap of any two positions i,j of one block. If L(w)=0 everywhere, subtraction
gives (w_i-w_j)(q(i)-q(j))=0. Labels are distinct modulo 101, hence w_i=w_j.
Singleton coordinates are zero and satisfy the same description.

The coordinate-function space U=image(L) is K-invariant. Since 101 does not
divide |K|, averaging any projection onto U over K gives an equivariant
projection. Apply it to every potential equation. The right side belongs to U
because mu_A=b for the read block. Thus **one shared** coordinate-linear L(w)
satisfies all equations, even though the original F was arbitrary. This is the
same averaging argument used in the [earlier proof](DECK_CHECKSUM_POTENTIAL.md).
The action set need not generate K for this step: the equation holds on all Q,
and the averaged projection commutes with every member of K.

For an action reading r in A, coefficient comparison and the blockwise zero
sums of w_(T^-1(k))-w_k give

```text
w_(T^-1(k))-w_k = 1_(k=r)-1/n  on A,
w_(T^-1(k))-w_k = 0             on every other block.
```

The forward recurrence on A is
`w_(T(j))-w_j = 1/n - 1_(j=T^-1(r))`.
The exceptional position is the predecessor of the pre-update readout, not
the readout itself. Any cycle avoiding that predecessor would telescope to
ell/n=0, impossible for 1<=ell<n<101. Therefore T is a single n-cycle on A.
Starting from r, its weights are `w_r+k/n`, k=0,...,n-1, all distinct.

This is a proper consecutive run in the 101-cycle with step 1/n. It has a
unique first occupied value whose predecessor is absent. The common weight
set therefore fixes r. It then fixes all successors and the closing edge,
so every action reading A uses the same cycle and readout on A.

For any other active block B, an action reading B has already shown that its
weights are distinct. The zero coefficient difference on B then forces an
action reading A to fix B pointwise. Unread blocks need not have distinct
weights and may move arbitrarily. This proves the observable pool reduction.

## Two different consequences: do not conflate them

1. **No generation requirement.** At most 41 non-singleton cyclic pools can
   nevertheless emit all 83 labels. The construction below demonstrates this.
   The contradiction with Eye data uses the existing **78-pool lower bound**,
   not an invalid 82-label cap. Orders and phases may differ by body in that
   prior test, so its scope includes resets anywhere inside Q.
2. **If the actions additionally generate K**, their restrictions on any
   active block generate just its one cycle, yet must generate its full
   symmetric group. That requires n<=2. Universal no-repeat excludes n=1,
   so active blocks are pairs and at most 82 labels can ever be emitted.
   Unread blocks can have arbitrary size and can be moved by actions.

## Positive boundary construction

Take the label/position triple {0,41,82} and the 40 pairs {i,82-i}, i=1,...,40.
Each has mean 41. Give each pool one cycle, read its first position before
updating, and fix the other pools. For a pool of size n assign coefficient
k/n to its kth position in the cycle. Then F(q)=sum_j w_j q(j) satisfies
`F(qT)-F(q)=c-41` on **every** block-compatible deck.

This reversible 41-action cipher uses every label, always avoids adjacent
repeats, and advances each pool cyclically. Its generated group is C3 times
40 copies of C2, not S3 times 40 copies of S2. It is a positive control for
the reduction and shows why the additional generation premise matters.
One complete tour emits each label once; its centered checksum closes, but
its raw sum is 70 modulo 101. This construction supplies no rule for the
Eye message boundaries or trie sum and is not proposed as their encoder.

## Verification and existing data

The [frozen protocol](../results/deck_block_potential_v1/PROTOCOL.json) tests
potential existence by direct finite-state consistency, without assuming F is
linear. It exhausts all position partitions for n=3,4, all two-action choices
with distinct readouts and universal no-repeat, all biases in F5 and F7, on
every compatible deck. Every admitted model must have the proved pool form.
An explicit seven-card case checks that unread blocks may move. The 83-card
positive checks all local block permutations and a visible roundtrip.
These are mathematical controls, not blind tests or unknown-key recovery.

The Eye application uses [the existing cyclic-pool result](HOMOPHONES.md#plaintext-independent-cyclic-pool-lower-bound),
[producer completion](../results/cyclic_pool_pair_actual_v1/COMPLETION.json),
and [independent comparison](../results/cyclic_pool_pair_independent_v1/comparison_v1/attempt_04/COMPLETION.json).
They record all 3,403 pair decisions and 3,003 replayed witnesses supporting
78 pools on the reused first eight bodies. No ninth message is opened here.

Regenerate with Python's standard library:
`python scripts/deck_block_potential.py --output <fresh-result-path>`.
The frozen source and proof hashes are checked; existing outputs are not
overwritten. The controls and review determine verification status.
