# Distributional qualifications and the certification gap

This supplement was developed after the sealed conditional lane-8 prediction.
It does not amend that prediction, its input selection, or its historical seal.

## Three marginal specifications do not identify the return curve

The action law must specify a joint distribution over the complete keyed
tuple (S,T_0,...,T_(A-1),readers). Its per-letter marginals do not suffice.
For example take N4, readers0,1, and

    P=[2,3,0,1], Q=[3,2,0,1].

Both actions map the entire reader bank into {2,3}, so either is legal for
either letter. Compare two key laws. In the first, (U0,U1) is equally likely
to be (P,P) or (Q,Q). In the second it is equally likely to be (P,Q) or
(Q,P). The marginal action distribution for each letter is identical.
After fork (0,1) and a shared next 0, the first law returns with probability1;
the second with probability0. Reader and source laws are unchanged.

The one-time joint distributions of (a_ell,b_ell) do not suffice either.
RATIONAL_CHECKS.json gives two source processes for the N4 witness. The
first two shared letters are either 00/11 or 01/10, each path with mass1/2;
the third shared letter is0. At every tick the two processes have the same
letter-pair marginal, and agreement probability1. Their lag3 return
probabilities are0 and1/2. Temporal dependence changes the relative state.

For readers, quenched repeated use and correlation with action legality must
be kept. Substituting independently sampled pi_a at every use changes the
cipher. These are reasons to lift the state, not reasons to omit S0 memory.

## Full-size counterexample, even with primitive mixing

FULL_BANK_WITNESS.json constructs an N83, A30 fixed-action encoder. Readers
are0,1,4,...,31. U0 is the3-cycle(0,1,2), U1 is the swap(1,2). Each other
reader j is swapped with nonreader2, except that the first such action cycles
through j and every nonreader. Each action is a permutation and the inverse
image of its own reader is outside the entire reader bank. Thus zero
adjacent doubles holds for every possible next letter, without memory or an
online repair.

After fork(0,1), Delta swaps0 and2. The continuation is shared iid with
p0=9971/10000 and p_a=1/10000 for each other letter. It has full alphabet
support and q_ell=1 forever. The action graph has one83-site communicating
class and a positive self-loop, so its average permutation walk is
irreducible and aperiodic. Nevertheless the exact first two probabilities
are29/10000 and99700841/100000000. The rise is99410841/100000000.
This is a source/reader coupling transient, even though the chain eventually
mixes. It is a counterexample to the universal theorem, not a construction
at the specified S0 source law.

## A sharp collision relaxation is insufficient

The all-key fixed-source design problem includes arbitrary injective reader
banks, arbitrary fixed U_a (hence arbitrary S and T_a after factorization),
and their distributions. All TC m8/m16/m24 priors, TB3, affine/cyclic banks
and periodic subgroups are contained. The subset with universally inactive
no-double guards is imposed here; reader-bank coordinate conjugation may
fix readers0..A-1 without reducing that subset. Key and source are
independent. A closed-site orbit used by a subsidiary solver is an explicit
restriction, not an upper-bound certificate for the containing class.

The full objective is a ratio of expected counts. Optimizing expectations
over key laws, with the three expectation floors, is linear-fractional in
that law; an exact LP needs exact S0 expectations for its columns and an
exact separating action-design oracle. Replacing columns by saved packet
scores, or by one source path, is not that LP. Source-conditional designs
cannot certify an independently sampled key/source law.

Dropping only realizability by one fixed action key gives a larger class of
arbitrary output words with the specified prefix tree,83 labels, no adjacent
repeats, true transitive/PSD collision matrices and all three scalar floors.
RELAXATION.json proves its maximum late fraction is exactly1. The dual is
S2-L>=0. The actual word witness has all96 returns at lags17..32,
b=1071551/438 and C6=315941/146. It uses22 labels and has no doubles. Its
four-bin slope is0.2219004176945. Thus output concentration, collision-matrix
positivity and framing alone cannot yield the requested obstruction.

This is not an escape construction: REALIZE_0_83 rejects realization of
that particular word witness by ANY N83 fixed-action key on the first
supplied S0 packet, with an arbitrary initial label placement and reader
bank gauge. Rejecting one word witness does not lower the global upper bound.
The source-aware action solver addresses a different, less constrained
feasibility question directly, and records its own bounded result.

## Which exact maximum is and is not certified

The number1 is a sharp maximum for the collision relaxation and a universal
upper bound for the full class. It exceeds the supplied Eye late fraction
17/33 by16/33=0.48484848. It is NOT a certified full-class maximum at S0,
and no numerical obstruction margin is available. In particular an upper
bound above the target is not an ESCAPE verdict.

A deterministic source path makes the transfer operator a product of
permutation updates and permits exact conditional prediction. It does not
integrate the default S0 generator (nine public books, shared natural root,
fork changes, copied phrases, child edits and whole-plan rejection), nor
optimize all source-independent action laws. The saved64-packet match is
an exact mechanics check with supplied keys/source paths. Its95% bin
intervals are packet-cluster descriptive intervals; matching them cannot
validate an uncomputed ensemble forecast.

No efficacy pilot is authorized by a relaxed bound or source-specific key
fit. The requested power check and fresh paired32-packet pilot require a
certified ESCAPE first. They must remain unrun if that certificate is absent.

## Secondary optimum and source-aware cuts

PARTITION_BOUND.json strengthens the output-word relaxation certificate:
at F_late=1, the maximum late count is295 and the maximum stated smoothed
slope is0.2832223809000654. Every possible same-clock partition of nine
messages is among the21147 enumerated partitions. Early equalities and the
first mismatch are forbidden, prefix equalities are required, and every
remaining late edge has unit reward. Summing the exact per-clock maxima is
an upper certificate. A parity palette realizes the chosen partitions with
at most18 physical labels and no adjacent doubles; its b/C6 exceed both
floors. Hence the upper certificate is attained in this relaxation.

For fixed inverse letter actions V_a, let w be a plaintext segment beginning
with letter a. A within-message label return over w ending at b imposes
V_w(r_a)=r_b. Two returns over the identical w cannot end at different
letters. Their indicators therefore satisfy R1+R2<=1. This relation applies
across different bodies and physical labels, because the initial site for
either repeated card is the same keyed reader r_a. It needs no iid or
source independence assumption. CARD_WORD_FINITE.json exhausts all legal
binary keys and all length6 source words at N4/5/6, finding zero violations.
Both explicit output-word witnesses violate these cuts; the actual saved
physical control does not.

The strengthened coloring lift enforces every such endpoint-consistency
group on the first supplied S0 path (485 groups,3134 occurrences), preserves
the optimal same-clock partitions, and enforces the exact b/C6 floors. It
still attains295 late returns and F_late1. Its coloring passes an independent
complete cut check but is UNSAT in the complete N83 fixed-action model.
Thus independent word-endpoint maps are insufficient: they must also obey
composition and permutation constraints. This is a concrete missing lift,
not evidence that all other colorings or action laws are excluded.

For example, three return constraints over w, v and their concatenation wv
must compose whenever the endpoint of w is the first reader of v. Separate
endpoint variables need not impose that relation. A future separating
oracle should extract such a compact contradiction from the rejected
coloring and add it to a source-history-aware bound; that follow-up is not
started as a new task here.
