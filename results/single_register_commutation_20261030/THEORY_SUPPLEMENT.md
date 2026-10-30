# Stage-2 closeout supplement: scope, smallest group, and explicit hidden bit

The sealed Stage-1 sheet is preserved. The primary census found no disagreement.
This supplement makes two scope distinctions explicit before its own finite
verification; it does not change the no-escape prerequisite decision.

## Four states with the smallest abstract group

The Stage-1 four-state D4 example is minimal with two readers and the stated
coverage. If three readers and six labels are allowed, FOUR states can instead
generate S3, the smallest nonabelian group. This is not a global S3 action on
four states. Let h be any transposition in S3, let H={e,h}, and let P be the
union of H and one other right H-coset. There are four states p in P; either
input swaps p<->ph. Let Y be the six elements of S3, acted on by left
multiplication. Select an ordered transversal R of the three left H-orbits
{r,hr}; its three elements are the readers. Output lambda(p,x)=p r_x.
The next bank is p h R, disjoint from p R. Every state eventually emits
all six labels. The maps are left multiplications by qp^-1 for p,q in P.
Since |P|=4>|S3|/2, PP^-1=S3: every group map occurs, but it does not act on
the whole four-state domain. All transitions remain two disjoint swaps.

Thus the broad generated-map minimum is four states and group S3 of order6
(three readers/six labels). The two-reader/four-output minimum is four states
and D4 of order8. For a faithful GLOBAL group action, or for a strongly
connected all-pair machine, the minimum is still six states with S3. These
are different quantifiers. None permits common-suffix merging. The two
four-state mechanisms have four public-rule initial-state keys: exactly2 bits.

## The hidden bit at prime output size

A particularly simple version of the analytic D_p scaling uses the current
last output as an actual state coordinate. For odd prime p and A<p,
s=(u,v) with u=+1 or-1, v in Z_p. Fix distinct nonzero beta_x and alpha_x in
{+1,-1}; emit y=v+u beta_x, then set s'=(u alpha_x,y). Hence v is literally
the latest output; the only unobserved state is ONE orientation bit. Each
state's output bank is injective and every output increment is nonzero,
so arbitrary repeated plaintext also has no output doubles. Take
(alpha_0,beta_0)=(+1,1), (alpha_1,beta_1)=(-1,2), and any additional distinct
nonzero beta values. The first update is a generator translation, the second
a reflection; they generate D_p. Left multiplication on affine maps gives
the full nonabelian output covariance and all-state reachability. The state
domain has 2p elements, is free under D_p, and updates are permutations.

For p=83,A=27 or30 this is166 states and log2(166) public-mechanics initial-
state key bits; a known current label leaves exactly two states. It realizes
the lower bound from Stage1. It is an affine permutation state rather than a
full83! deck. No output lookup or source parameter is secret in this count;
no key bits were deduced from any ciphertext. This is a mathematical
construction, not an N83 source/power experiment. The Stage1 pre-update-read
illustration remains valid but this version makes 'given the last output'
literal without requiring the last input to identify the frame.

## What the no-escape theorem does and does not exclude

The unconditional statement, without coverage, is exactly: if a guaranteed
sigma-related pair merges on a common suffix, sigma fixes every label in
that merged state's future. Literal merging is allowed. With complete future
coverage the old sigma must be identity; after minimizing output-equivalent
states no distinct-state merge is possible under universal pair survival.

Nonabelian maps on NEVER USED labels can be appended even to a two-symbol
alternator, and redundant behavioral aliases can merge. Such a raw finite
machine meets a syntactic conjunction but supplies no observable escape.
Its minimal no-double merge witness has three states: banks [0],[1],[1],
next states [1],[0],[0]. States1 and2 are identical in all future outputs and
merge after one tick. Adding three unused labels admits an arbitrary S3 on
those unused labels. The observable output alphabet is just {0,1}; after
minimization the machine is a two-state cyclic alternator. This is why
coverage and behavioral minimization are stated, not silently assumed.

Likewise the phrase 'all measured noncommutations are chance' is only valid
when the declared abelian symmetry exhausts the GUARANTEED maps being tested
and those are genuine source copies with compatible starts. Finding an
abelian subgroup alone is insufficient. Finite passage detection cannot
separate these cases without supplied plaintext/state or an independent
guarantee. This task gives no probability for its accidental-map complement.

The authorized T3 alternative ('incompatible except through merged literal
states') is proved. There is no nonliteral all-pair synchronising escape to
admit to Stage3, so neither N83 source namespaces nor Stage4 rate verdicts
are consumed. Calling either four-state example synchronising would be false.
