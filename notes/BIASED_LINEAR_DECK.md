# Adding bias does not make a branching linear deck encoder

October 8, 2026. **Conditional family theorem; the Eye messages remain unsolved.**

The [raw linear-deck result](LINEAR_DECK_RANGE.md) left an explicit bias-41
escape. That escape cannot encode two distinct plaintext choices while
guaranteeing no adjacent repeated outputs on the full permutation state space.
This follows from a classification of every coefficient vector whose
permutation sums fit the 83-label interval, not from a key search.

## Model and conclusion

Decks `q` range over all permutations of `C={0,...,82}`. Fix any one vector
`w` in F101 and the potential `F(q)=sum_j w_j q(j)`. Each plaintext action has
an arbitrary fixed position permutation `T` and constant bias `b_T`; even
different biases for different actions are allowed. At each step emit

```text
c(q,T) = F(q T) - F(q) + b_T mod101,
where (q T)(j)=q(T(j)).
```

Require the emitted canonical residue to lie in `C` at every deck, and require
unequal consecutive outputs for every deck and every ordered pair of actions,
including repeating the same action. Every action is legal everywhere.

**There is at most one effective action.** If a nonzero potential difference
is possible, its bias is 41, and its action is either one particular 83-cycle
or that cycle's inverse. Allowing both causes an adjacent repeat on a valid
deck. Any zero-difference action repeats its constant output when used twice.
Thus this family cannot encode two distinguishable plaintext symbols. If its
actions are also required to generate the full S83 state orbit, no such
encoder exists: one cycle generates only its cyclic subgroup, not S83.

All coefficients, actions, action-dependent biases and initial decks are
quantified. A branching encoder satisfying every premise would falsify the
result. No claim is made about which premises the Eye author used.

## Classifying the permutation-sum image

For an action put `a_j=w_(T^-1(j))-w_j`. Its coefficients sum to zero.
Write `S(a)={sum_j a_j q(j): q is a permutation of C}`.

For nonzero `a`, the earlier argument gives `|S(a)|>=83` and `S(a)=-S(a)`.
Containment `S(a)+b_T` in `C` therefore forces equality and, by summing the
distinct image elements, `83 b_T=sum(C)=70 mod101`. Hence `b_T=41` and
`S(a)=C-41`.

We now prove that `|S(a)|=83` forces **82 equal coefficients and one exception**.
The additive tools are Theorems 1.1 and 2.1 of Grynkiewicz, Philipp and
Ponomarenko's [published paper](https://vadim.sdsu.edu/gpp.pdf): a nonconstant
coefficient sequence paired with consecutive weights has at least its length
in distinct sums here, and two subsets of F101 have a sumset of size at least
the smaller of 101 and their combined sizes minus one. The latter is the
prime-order specialization of Kneser's theorem (Cauchy-Davenport).

**Two coefficient values.** If one value occurs `k` times, the image is a
translate and nonzero multiple of the sums of `k` distinct members of `C`.
These integer sums fill an interval of length `k(83-k)+1`. Indeed, write the
ordered selected labels as `x_i=(i-1)+y_i`, with nondecreasing `y_i` between
0 and `83-k`. Every total from 0 to `k(83-k)` is attained by taking `k-r`
copies of `m` and `r` copies of `m+1`, where the total is `km+r`.
For `2<=k<=81` this interval has at least 163 members and covers all F101.
Only `k=1` or `82` gives 83 image values.

**Three coefficient values.** Let `a` now denote a most frequent value, and
call the others `b,c`. Reserve coefficients `(a,a,b,c)` for labels `0,1,2,3`.
After an affine normalization, this block's image has the cardinality of

```text
R_t={x+t y: x,y in {0,1,2,3}, x!=y},  t!=0,1.
```

It has at least six values: it contains both `{1,2,3}` and `{t,t+2,t+3}`.
These are disjoint unless `t` is one of `-2,-1,0,1,2,3`. Excluding 0 and 1,
six explicit values for the remaining cases are:

| t | Six distinct members of R_t |
| --- | --- |
| -2 | -4, -2, 0, 1, 2, 3 |
| -1 | -3, -2, -1, 1, 2, 3 |
| 2 | 1, 2, 3, 4, 5, 7 |
| 3 | 1, 2, 3, 5, 6, 7 |

The remaining 79 coefficients are nonconstant unless the original multiset
is `a^81 b c`. When nonconstant, their consecutive label block `4,...,82`
gives at least 79 values. The block assignments are independent, so their
sumset is contained in the full image and has at least `6+79-1=84` values.

In the exceptional multiset, subtract the background coefficient. The image
is a translate of `beta*x+gamma*y` with nonzero `beta,gamma` and distinct
`x,y` in `C`. For any target, two sets of size 83 in F101 give at least
`83+83-101=65` solutions before removing the diagonal. If `beta+gamma!=0`,
at most one solution is diagonal. If `beta+gamma=0`, every nonzero target has
no diagonal solution. Thus at least 100 targets remain, again more than 83.

**At least four coefficient values.** Choose a most frequent value `a` and
two others `b,c` forming a non-arithmetic-progression triple with it. Such a
choice always exists in F101. Otherwise, after normalizing `a` to 0 and one
other value to 1, every further value would lie in `{-1,1/2,2}`. Any two
distinct members of that three-element set already form a non-progression
triple with 0, contradicting the assumption.

Assign `0,1,2` to this triple. Its six outputs are the coefficient sum plus
the six oriented pair differences; all six are distinct precisely because
the triple is not an arithmetic progression. The remaining 80 coefficients
are nonconstant: if the mode occurs at least twice, a copy and an unused
fourth value remain; if it occurs once, every coefficient was distinct.
The remaining labels `3,...,82` give at least 80 values. Their sumset therefore
has at least `6+80-1=85` members.

These cases exhaust every multiplicity pattern. The zero-sum condition now
forces `a=d(e_r-1/83)` for some nonzero `d`, where the constant term is in
every coordinate. Its image is `d(C-41)`. For equality with `C-41`, compare
sums of squares: `sum_{x in C}(x-41)^2=71 mod101`, which is nonzero. Thus
`d^2=1` and **d is either +1 or -1**.

## The only possible actions

We have `w_(T^-1(j))-w_j=epsilon(1_(j=r)-1/83)` with `epsilon=+1` or `-1`.
On a cycle of `T` avoiding `r`, summing this equation would give
`-epsilon*length/83=0`, impossible for a length between 1 and 82. Thus `T`
is one 83-cycle. Along it,

```text
w_(T^k(r)) = w_r + k*epsilon/83,  k=0,...,82.
```

All weights are distinct. For fixed `w`, the positive action is unique: the
83 consecutive weights with step `1/83` have a unique first weight whose
predecessor is absent, and every successor is then fixed. The negative
action is exactly its inverse. Denote the positive cycle by `T`, its first
position by `r`, and its last by `h=T^-1(r)`.

With the forced bias 41, `T` emits `q(r)` and `T^-1` emits `82-q(h)`.
Using `T` then `T^-1` consequently emits

```text
q(r),  82-(q T)(h) = 82-q(r).
```

A deck with `q(r)=41` produces `41,41`. Such a deck is in the full state
space, so both actions cannot be allowed under universal no-repeat. Any
action with identically zero potential difference emits its bias constantly
and fails on two consecutive uses. This proves the conclusion, including
action-dependent biases and constant weight vectors.

## Evidence and limits

Two independent mathematical reviews checked the classification and action
orientation. The [frozen controls](../results/linear_deck_bias_v1/PROTOCOL.json)
check the finite field lemmas, subset-sum witnesses, and the explicit adjacent
repeat. See the [result](../results/linear_deck_bias_v1/RESULT.json) and
[review](../results/linear_deck_bias_v1/REVIEW.json). These are proof checks,
not actual-input recovery or a blind planted-key test. No Eye packet was read.

This is not an exclusion of general deck ciphers. A nonlinear or time-varying
potential, nonlinear output map, smaller reachable orbit, additional state,
or grammar restricting which actions may follow each other escapes these
premises. Fixed weights differing between messages do not escape a theorem
that already quantifies over every fixed weight vector. The observed finite
alphabet and absence of repeats do not establish universal encoder guarantees.
The selected message and trie sums still lack a generating explanation.

Regenerate the compact control record with Python's standard library:

```text
python scripts/linear_deck_bias_boundary.py
```
