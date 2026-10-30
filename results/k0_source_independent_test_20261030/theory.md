# Step379: finite support, conditioning, and candidate contract

Only synthetic calculations precede the Stage2 freeze. Definitions: step295
LF4 and K0, step304 LF3, step271 TB3, with the TC4/8/16 complete actions.
D maps sites to faces. Read before updating D <- D U_a. K0 reads D(R_a).
LFh reads R_((sum of previous h-1 inputs - a) mod A), with absent/zero history.
The previous-face exclusion swaps with the first nonreader temporarily and is
discarded before the persistent update. TB3 is the fixed-reader TC16 law.
Every complete action obeys U_a(R_b) != R_a for all b, so K0/TB3 guards are
inactive. The LF guard need not be inactive. Histories alone do not ensure
settling (343/356); previous-face compatibility is also needed.

## Exact finite-support question and its limits

The toy is the dimension-scaled **positive support** of TC4 and TC8, not their
recipe-weighted probability measure. The crossing probability is positive in
both directions. Thus every ordered transposition is possible. At N5 and N6,
every even permutation has transposition distance at most4. Repeated swaps
pad any even factor to exactly4 or8. All U_a must consequently have the same
parity, that of S. Conversely any universally legal tuple of that common
parity has S=U_0, T_0=id, T_a=S^-1 U_a even and distance<=4, and is attainable.
The TC shuffle support includes every S: pair the F-domain sites whose images
are in N with the N-domain sites whose images are in F; swap their images to
obtain a within-reservoir permutation. The independent cross-match sampler
has positive probability of exactly those pairs. For A3 an unused U_2 of the
same parity and satisfying its legal-bank condition completes a binary-input
witness. These facts concern the full probabilistic support, not likely keys.

Normalize the initial deck and readers to identity and 0..A-1 by face and
site renaming. Preserve the LF distinguished spare A. Nonreader conjugation
fixing the readers and spare reduces equivalent U_0 choices. Enumerate every
remaining legal U_0/U_1 pair and every binary word through length10; record
each output's restricted-growth equality kernel. Exhaustively enumerate all
no-adjacent-equality kernels with at most N classes separately. A witness for
each length10 kernel proves every shorter word too by extending it without
adjacent equality. The independent scatter replay checks every saved witness.
The N6/A3 proof may use the binary subalphabet: it is sufficient to establish
surjectivity without traversing the larger unused-word/key space.

The single-N-cycle comparison is a deliberately smaller support: S parity
is then fixed to N-1. It is not substituted for the two-reservoir factory.
Surjectivity in these finite cells means no additional exact invariant on
single no-double words of length<=10 **in those cells**. It does not prove
surjectivity at N83, at1027 characters, or for nine shared-reset messages.

In fact no fixed finite-key A-input model with A<N-1 is surjective at every
length: its number of outputs is at most |K| A^L versus N(N-1)^(L-1) targets.
For sufficiently large L the latter is larger. Conversely a short-toy result
cannot prove any universal source-free-test impossibility. The single actual
packet requires its own support/conditioning analysis; that is not key fitting
and is not established by these toys.

## Three proposed structural pivots: precise obstructions

S1: first return lag after a fork on an asserted common plaintext suffix.
Let E= sigma D at its start. Common right updates keep sigma constant. But
the return event is D_t(R_(a_t)) in Fix(sigma); the visited face and its path
depend on the whole common word. Conditioning only on the fork actions fixes
sigma, not that visitation process. A uniform-key law is not a uniform fresh
site draw on each clock. Reusing an action changes the law. LF4/LF3 add reader
history and possible guards; TB3 changes the action prior but retains this
obstruction. The exact toy comparison will keep one fork and the identical
key universe, changing only the continuation word.

S2: the number of nontrivial closed cycles revealed by arrows c_t -> d_t
over that suffix. The full sigma cycle type is preserved, but the observable
partial injection only reveals cycles whose faces were visited. Source words
change the sampled domain. Completing the partial map arbitrarily does not
identify a latent cycle type. Conjugation of site differences changes neither
this issue nor the need for equal plaintext. Across arbitrary separate
passages maps may differ; across three *aligned observed* streams triangle
composition is tautological wherever all arrows are present. LF4/LF3/TB3 have
the same observation-versus-latent distinction, even if their latent priors
or conditional preservation guarantees differ.

S3: count of distinct fixed faces revealed by returns. The full relative
permutation has a source-independent cycle type conditional on supplied fork
states/actions. The observed count is only a visitation-dependent lower bound
on its fixed points. Even knowing the full latent fixed-point count would
not supply a return-lag distribution without a source law. LF4/LF3 can also
change the effective output relation through incompatible guards; TB3 still
has fixed sigma on a genuinely common suffix. Exact toy counterexamples
separate the observable count from the latent invariant.

An isomorph detector selecting only conflict-free windows makes a subsequent
zero-conflict test identically pass. By362 this is no new information from
ciphertext alone. The supplied shared-opening tree only asserts equal inputs
before the fork, where all deterministic reset encoders agree already. It
does not assert a common post-fork word. No Eye passage symbols or inferred
plaintext equalities will be invented to repair this missing premise.

## Three genuine ciphertext pivots, and why their power is doubtful

Let x,y,z be the first three DISTINCT faces in body0 (the framing ensures
two; a missing third is a predeclared abstention). A uniform global face
labelling is independent of sites/actions/source in the ideal TC key prior.
Conditioning on ANY complete anonymous ciphertext kernel makes distinct
labels a uniform ordered injection from 0..82. This is an exact conditional
symmetry argument, independent of source frequencies and order. Implemented
PRNG draws are reproducible approximations to that ideal prior, as in the
pinned factories; they are not claimed mathematically independent bits.

T1=x: exactly discrete Uniform{0,...,82}.
T2=1[x<y]: Bernoulli(1/2).
T3=Lehmer rank of the relative ordering of (x,y,z): Uniform{0,...,5}.
All are computed from ciphertext alone, with no supplied key, source, hidden
state, or fitted quantity. A law allowing fewer than three faces would require
conditioning on availability for T3; all pilot missing values must be reported.

The same global label symmetry holds for LF4, LF3 and TB3, including their
previous-face registers. Their predictions for T1/T2/T3 are IDENTICAL. Thus
any rejection region of true K0 size<=.05 has contrast rejection<=.05 too,
conditional on availability. These are real source-free pivots, but cannot
give .80 power. The requested fresh pilot will measure this and expose the
fragility of judging exact pivotality with just8 evaluation groups per cell.
S1/S2/S3 have no valid source-free distribution argument and are not eligible
for selection; their exact toy distributions are a separate theory audit.

No stop on these candidates establishes that *every* possible source-free
K0 statistic is unpowered at Eye size. Finite-support/equality-conditioned
tests remain logically open. No readable text, cipher recovery or gate credit
can be obtained from a label-order pivot.
