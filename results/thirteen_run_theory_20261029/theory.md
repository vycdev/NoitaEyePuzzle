# Exact mask algebra (step 213)

Permutations are functions on sites; `(P Q)(x)=P(Q(x))`. A deck maps a site
to its face. Write `U_a=S T_a`, `r_a=read[a]`. Immediately after the common
24-token prefix let the decks be `D_*` and `D_* Delta_0`, with `Delta_0=id`.
For the post-prefix words `a,b`, define `A_t=U_a0 ... U_a(t-1)` and likewise
`B_t`. Then

```
D^L_t = D_* A_t,             D^R_t = D_* Delta_0 B_t
Delta_t = A_t^-1 Delta_0 B_t
Delta_(t+1) = U_at^-1 Delta_t U_bt
equal at t <=> Delta_t(r_bt)=r_at
           <=> Delta_0(B_t(r_bt))=A_t(r_at).
```

Deck injectivity makes these biconditionals, without a distributional assumption.
The exact mask is the conjunction of inequalities for `t=0..3,8..11` and
equalities for `t=4..7,12..24`. Each equality/inequality refers to the displayed
transported readers. There is no requirement that a ciphertext difference
continues to be a plaintext difference, or that an equality is equal plaintext.

For any block `v,v'` beginning with relative state `delta`, the ending state is
`U_v^-1 delta U_v'`. Exact merger is equivalent to `delta U_v'=U_v`.
Starting from `delta=id`, this reduces to `U_v=U_v'`. A shared block `q`
conjugates the discrepancy, `U_q^-1 delta U_q`; an unequal state cannot merge
during a shared block. Thus four ciphertext equalities in the bridge do not
prove either product equality or merger. If its plaintext is shared, they only
require the entering discrepancy to fix its four transported readers.

For a shared 13-token suffix `q`, let `P_t=U_q0 ... U_q(t-1)`. The entering
discrepancy must fix every `P_t(r_qt)`. There can be fewer than 13 distinct
sites. **Fixing the untransported reader list is insufficient.** More generally,
different suffixes require `delta(B_t(r_bt))=A_t(r_at)` at each tick.

Relations, with mutually exclusive run-census priorities:

* R1, equal plaintext from the common start: impossible for this mask in any
  deterministic reset machine. Equal plaintext only during the return is R3
  after a genuine split, not R1.
* R2, exact merger followed by shared plaintext: equal products suffice only
  when entering states agree. Commuting actions make anagrams sufficient;
  equal products do not imply commuting actions or anagrams. The four mismatch
  predicates must still be checked. The census records merger at run start;
  it does not call a longer product identity a four-token identity.
* R3, shared suffix with a nonidentity discrepancy: its transported read path
  avoids the discrepancy support. It is a finite-path stabilizer condition,
  not necessarily an all-word inaccessible region or a full state merger.
* R4, a return containing different plaintext: exact two-reader compensation.
  Calling this coincidence requires a source/key probability model. A run with
  one differing token cannot be assigned the probability for 13 differing tokens.
* R5, synchronized-reader/guard exceptions in TS4, or a mixed extended-state
  case. The fixed-action algebra has no other case once R2/R3/R4 are separated.

## Exact probabilities and what the action prior does not specify

For a specified source law `nu(a,b)` and any of the actual keyed action priors
`mu_F`, the **exact** full-mask probability for relation R is

`p_F,R = sum_(K,a,b) mu_F(K) nu(a,b|K) 1_R(K,a,b) product_t 1{e_t(K,a,b)=m_t}`.

This finite sum is also a directly executable indicator on each supplied
packet. It retains key rejection, repeated letters, source memory and all 25
positions. A conditional probability given R divides by `P_F(R)` when positive.
There is no single numerical mask probability from an *action prior alone*:
equal sources give zero, and deliberately related sources can give much larger
values. No natural-text independence or uniform relative-state assumption is
silently substituted for TB3, O3, Q4 or TS4.

Useful explicit source-qualified bounds, valid for every fixed key:

1. If the two post-prefix sources are independent iid uniform on A letters,
   each equality has conditional probability at most `1/A`, since both current
   banks are injective. Hence `P(full mask and R)<=A^-17` for every R and every
   listed family. These are **4.643185e-25 (A27)** and **7.743524e-26 (A30)**
   after numerical evaluation in the report; the literal exact powers govern.
   R1 is zero throughout; R5 is zero for the three fixed-action families.
   This bound is not applicable to the copied natural-source prior.
2. For an iid uniform *shared* continuation with starting support k and A
   distinct readers, at most k letters are forbidden at any step. Conjugacy
   keeps k fixed. Thus `P(shared L-run | key,delta)>=max(0,1-k/A)^L`.
   It is a lower bound, not an iid equality formula. The exact probability
   sums surviving source paths, retaining the changing subset.
3. Q4 has a four-site FIFO outside its reader bank. After each emission its
   queue is shifted and the emitted face enters the last slot. For a single
   fork `a!=b`, `U_a^-1 U_b` moves exactly three sites: `S^-1 r_a`,
   `S^-1 r_b`, and the last queue site. Therefore a uniform shared 13-run has
   probability at least `(1-3/A)^13`: .216280422 / .254186583 at A27/A30.
   A product equality immediately after four *differing ciphertext outputs*
   is impossible, because the final queues contain those four outputs.
   In particular `P_Q4(full mask and R2 at the start of its 13-run)=0`.
   No corresponding three-site bound holds for TC-m16, O3 or guarded TS4.
4. A standardized partially copied source has four independent iid letter
   pairs, four shared iid letters, four independent iid pairs, then 13 shared
   iid letters. Under Q4 its full-mask probability is at least
   `(1-1/A)^8 (1-12/A)^4 max(0,1-24/A)^13`: each fork adds at most three
   support sites. This is conservative and small; it is not the pilot's
   natural-template probability. Other listed families have the valid lower
   bound zero and upper bound one under that partially copied source.

For a hypothetical *uniform initial relative permutation*, with fixed paths,
equalities impose arrows `delta(y_t)=x_t`. A consistent partial bijection with
h distinct domain sites has `(N-h)!` completions. To impose the eight
inequalities too, inclusion-exclusion over their subsets gives the exact
integer completion count divided by `N!`; conflicting partial maps give zero.
For a fixed shared path and uniformly oriented size-k support, the corresponding
probability is `C(N-h,k)/C(N,k)`. Neither prior is the true discrepancy distribution
after selecting a saved or Eye run.

## TS4 qualification

TS4 reads through a four-letter-history frame and may swap away the previous
emitted face before reading. At a tick the exact equality equation uses the
two actual frame readers and the actual post-guard decks. Between ticks, with
pre-emission decks, `Delta_next=(U_a G_L)^-1 Delta (U_b G_R)`, where `G_L/G_R`
are the next tick's site swaps. These are state-dependent, so the plain fixed
`U_a` recurrence cannot be used unqualified. Histories coincide after four
shared letters; residual deck differences need not disappear. The census
replays these guards rather than absorbing them into a fixed-action claim.

Every displayed algebra/counting formula is checked against exhaustive tiny
decks in THEORY_CHECKS. No disagreement was found. This supplies GO for a
constructive R3 pilot; it supplies no unknown-key recovery or Eye-fit authority.
