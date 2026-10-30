# Exact D_p source-path identity and the scope of a collision bound

Write h_a=(e_a,b_a), acting as z -> e_a z+b_a (mod p), e_a in {+1,-1}.
Multiplication is (e,b)(f,c)=(ef,b+ec). Emit g(r_a), then update g <- g h_a.
Readers are injective. Universal no doubles is r_a not in h_a(reader bank).
The closed relative chain d=g_i^-1 g_j=(s,t) has the exact transition

    s' = e_a s e_b,
    t' = e_a (t - b_a + s b_b) mod p.

The reward before that update is 1[r_a=s r_b+t]. For each paired source
path X,Y, put d_0=identity at its first unequal input and apply the transition
to every earlier input pair. For any source probability law P (including
correlated natural prose and the actual fork/motif generator), the exact
expectation is

    E S2 = sum_(36 message pairs) sum_(l=1..32)
           sum_(paired prefixes w of length l+1) P(w)
             1[r_(w.left[l])=d_l(w)(r_(w.right[l]))].

Equivalently use the 2p-state deterministic matrices T_ab(d,d') and diagonal
reward vectors R_ab(d); retain source history/state in the weights. This is
a finite linear functional of full paired-word cylinder probabilities. It is
not a function of one bigram/collision scalar. The formula predicts unchanged
S2 under any common initial group element and output-label permutation.
The experiment computes this functional on a separate, finite empirical
calibration source law, then tests its frozen mean on fresh source groups.
Its sampling prediction is not claimed to be an exact mean over all RNG seeds.

## Collision term, reflection term and lower bound

Let w_l(a,b) be the probability of fork letters a!=b followed by equal paired
letters through lag l (including the rewarded letter). The guaranteed
identity-return contribution is

    B(P,h) = sum_(pairs,l,a!=b) w_l(a,b) 1[h_a=h_b].
    E S2 >= B(P,h) >= 0.

The first-fork natural collision mass is C=sum q_ab 1[h_a=h_b]. B is its
source-survival-weighted refinement; later unequal inputs require the full
chain. At a common rewarded letter, identity gives reward1, a nonidentity
rotation gives0, and a reflection (s=-1,t) gives reward1 exactly when the
reader is its unique fixed point t/2. At unequal rewarded letters, rotations
and reflections can both give accidental reader matches. Thus neither
collision mass nor the rotation/reflection split alone specifies S2.
THEORY_CHECKS includes two legal assignments with the same letterwise split
and collision partition but different S2 on exactly the same source paths.

## No positive source-independent trade-off from update noncommutation

If R is the number of nonidentity rotation-labelled letters, F is the number
of reflection-labelled letters, and m_b counts each reflection, the exact
unordered noncommuting update-pair count is

    N_update = R F + (F^2 - sum_b m_b^2)/2.

Rotation pairs commute; a nonidentity rotation and reflection never commute
at odd p; reflection pairs commute iff their offsets coincide. For A=27 or30,
take r_a=a and h_a=(-1,A+2a mod83). These are distinct legal reflections:
h_a^-1(r_a)=A+a lies outside [0,A-1]. Any two generate D83 (their product is a
nonzero rotation), so this is an exact-update-generated transitive register.
It has zero collisions and N_update=351 or435, exceeding119. Fork0 versus1
and follow with any common suffix. Its relative state is forever a nonidentity
rotation under conjugation, so every subsequent same-letter reward is0 and
S2=0. This disproves any positive bound from update-pair count alone. It does
not prove that this source is natural prose or that the nine pinned books
achieve zero. For their fixed natural law the displayed B bound remains valid.

The published floor119 counts failures of composition of DETECTED PARTIAL
PASSAGE MAPS, over shared supported labels; it is not N_update. Triangle25
likewise measures timed overlap support, not group order or an update count.
Consequently neither the counterexample nor a finite frontier search proves
that the documented six floors can or cannot coexist with S2 in[45,95].
D83_EXCLUDED would require a different, global proof; this task supplies none.
The fresh pilot/main directly measure those floors with an independent counter.

## Predeclared finite checks

Before execution PROTOCOL lists p=5,7,11,13 and A=2,3,12 spread legal tuples
per cell, all ordered length-three word pairs, all starting d and next letters,
all group products/inverses, the lower bound and noncommutation formula.
Expected result: exact canonical integer agreement on every comparison.
