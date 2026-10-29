# Step 362: exact count contract and an obstruction in the requested null control

Written before the exhaustive experiment. Synthetic symbols only.

## Physical models

Permutations act on sites and compose right to left. D maps sites to named
faces. For each input a, U_a=S composed T_a and the persistent gather is
D'=D U_a. Exact-m counts **distinct permutations**, with
d(T)=N-cycles(T)<=m and d(T)=m modulo 2. Recipes of m transpositions have
nonuniform multiplicities and are a different key measure.

TC reads D(R_a). The universal legal-bank condition is
U_a(R_b)!=R_a for every a,b. Therefore the emitted face leaves the entire
reader bank after updating, and TC's previous-face guard is always inactive.
LF4 uses reader R_((sum(h)-a) mod A), where h is the last at most three inputs.
Before this read, if previous output p is at a reader, swap its site with the
first nonreader temporarily; discard that swap before applying U_a. Reset
D,h,p for each body. The previous output is part of the state. Synchronizing h
does not prove guard compatibility or fixed-relabelling survival. We do not
use the settling claim refuted by step343.

The toy support follows step344's uniform single-cycle/independent-bank cell:
S is a single N-cycle, R is any ordered injection with R disjoint S(R),
and all actions satisfy the universal condition. Both readers use the same
physical key set. This precise toy support is not claimed to equal every
historical two-class TC sampler.

## Exact constraints, with offsets and overlaps

A passage edge e=(b,i,d,j,L) imposes
p[b,i+t]=p[d,j+t] for all 0<=t<L. Take the transitive closure across all edges;
do not multiply overlapping constraints as independent probabilities.

Its observed isomorph condition is
c[b,i+s]=c[b,i+t] iff c[d,j+s]=c[d,j+t] for every s,t<L.
Equivalently, the observed arrows extend to an injection. If a specified
sigma_e is supplied, also require c[d,j+t]=sigma_e(c[b,i+t]) for every t.
For a partial injection on r distinct domain labels, the number of full
permutation extensions is (N-r)!. These are relabelling completions, NOT
independent key constraints. Different passage edges may have different maps.

For fixed c these arrow/kernel tests are constants, independent of the key.
If one fails, C_EI(c) is empty. Otherwise C_EI(c)=C_E(c), where C_E comprises
keys that physically decode ALL ciphertext and satisfy the plaintext equalities.
Checking only paired-state covariance is insufficient to count C_E: it is a
conditional forward property, whereas this count has unknown prefixes and text.

An exact, directly checkable predicate is therefore:
1. validate the physical key;
2. inverse-decode each body, rejecting a face absent from the effective bank;
3. test the decoded passage equalities;
4. test the constant observed arrow/kernel constraints.
The Latin reader is a bijection in a, so each legal key has at most one decode.

## Exact closed finite sum, including card labelling

Let theta=(R,S,(T_a)) exclude D, and z_theta(p) be encryption from the identity
deck, with the physical LF4 guard when appropriate. Face equivariance holds
because both the persistent deck and the previous face are transformed.
Let Q be the GLOBAL equality kernel over all bodies, and r the number of named
faces in c. For either reader, exactly

    |C_E(c)| = (N-r)! sum_theta sum_p [E(p)] [Q(z_theta(p))=Q(c)].

This is a closed finite count, not a promise of scalable evaluation. It sums
unknown plaintexts without a source probability. A kernel-compatible p fixes
D on exactly r initial faces, leaving (N-r)! completions. A fixed key cannot
contribute two texts because its decoder is injective. The key-dependent
trajectories and LF4 guard prevent general factorization into passage lengths.

The computational prediction evaluates the same sum by branching on inputs,
maintaining the partial initial-face-to-cipher-face injection and propagating
the physical site chart. A leaf contributes (N-r)!. An independent oracle
enumerates EVERY D and legal theta, inverse-decodes c, and tests equalities.
Neither counter sees planted plaintext when counting.

For key cardinality alone write M= sum_(d<=m,d=m mod2) [N N-d], unsigned
Stirling numbers of the first kind. Put R0={0,...,A-1} and fix q outside R0.
Let f_out=#{T in exact-m support: q notin T(R0)}. With the independent-bank
condition every S^-1(R_a) lies outside R0, so legal actions factor per letter.
For 1<=A<=N/2, the number of single cycles with no R0->R0 edge is

    w0=A!(N-A)!/A * binom(N-A-1,A-1).

Proof: cyclically alternate A ordered singleton reader blocks and A nonempty
outside runs; count outside compositions and divide by A block rotations.
Thus exactly |K|=N! (N)_A w0 f_out^A. For N5/A2/m1,
M=10, f_out=8, w0=12, so |K|=1,843,200 for either reader.
The oracle enumerates D, ordered R, every S permutation (filtering to a cycle
and independent bank), and each legal action tuple, without this formula.

## Why the specified block-null expectation cannot hold

The task defines C using both plaintext equality AND observed isomorphs.
A non-isomorph block null breaks the kernel test, independently of the key.
Therefore |C_EI(c_null)|=0 and B(c_null)=+infinity. A planted example has a
legal witness, so B(c_plant) is finite. The requested null having a **smaller**
reduction is impossible under this count. Changing to E-only does not restore
any general ordering: a reset full-body equality, for example, forces the
ciphertexts to be identical; a changed block again has zero consistent keys.
Dropping failed assertions ONLY for nulls would change the conditioning event.

We will test the stipulated direction last, preserving the successful counter
checks before this expected task-control mismatch. If confirmed, stop at
THEORY_MISMATCH as directed. It is a mismatch in the requested null expectation,
not a claimed contradiction of the deck model or a counter implementation bug.

## Additional interpretation cautions, proved without an Eye measurement

Observing that c is an isomorph supplies zero ADDITIONAL key bits after c is
already given. Assuming its plaintext windows are equal can supply bits, and
must be stated separately. B_total=log2|K|-log2|C_E| includes all ciphertext
decodability constraints; B_added=log2|C0|-log2|C_E| isolates the added equalities.

For the conjugacy-closed support above, coordinate renaming g acts freely:
D -> D g^-1, R -> g R, S -> g S g^-1, T_a -> g T_a g^-1.
Every named ciphertext and its complete decoded plaintext are unchanged.
Freeness follows from D g^-1=D only for g=identity. Hence any nonempty C is a
union of N! coordinate orbits, and residual raw-key bits are at least log2 N!.
At N83 this is about 414 bits. Raw B>=log2|K| can never hold for a nonempty
fibre; exact original-coordinate-key identification is impossible. This gauge
does not imply plaintext ambiguity. Counting a gauge as language information
that must be supplied would be incorrect: no language prior removes it.

Finally, uniform support log-count is not Shannon entropy under the nonuniform
historical factor sampler, and neither is plaintext mutual information. Steps
197/270 use summed prior weights and a source model. Their N7 recovery result
does not calibrate raw residual-key-count bits per Eye character.
