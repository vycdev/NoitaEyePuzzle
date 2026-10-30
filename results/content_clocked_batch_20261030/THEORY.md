# Content-clocked batches: frozen theory, step701

This mechanism choice is post hoc for the published 24=,4!=,4=,4!=,13= mask.
It is a synthetic experiment, with no claim about the Eye plaintext.

## Exact class and signatures, before statistics

N=83; alphabet a=0..A-1 (A=27 EN,30 FI), a static bijection L on all83
labels; persistent q in Z83, previous plaintext h, pending sum z in Zm.
Start (q,h,z)=(0,0,0). Emit L[(q+h+a) mod83]. Accumulate v=(z+a) modm.
UP closes iff a>=h; DOWN closes iff a<=h. On close q<-q+A+v,z<-0;
otherwise q<-q+A,z<-v. Always h<-a. There is no clock tick counter,
alternating bank, deck update, previous-output guard, or pair identifier.
Fine m=24; coarse m=2. Toy rule m=min(requested,N-2A+1), A=2.

The output bank for fixed state is injective. Any two successive addresses
have difference A+g+b-h in [1,2A+m-2], where g is0 or the closed aggregate.
At N83/A30/m24 its upper endpoint is82; every permitted size has upper
endpoint N-1. Thus doubles are impossible for EVERY word/state/key,
including close boundaries. Decoding finds the unique current bank entry.
No guard is used, so582's extra guard-equivariance conditions do not arise.
A guard substitution would require its state and exceptional moves to respect
the same fixed output relabelling, or an independently proved finite settling
bound; proving the unguarded chart alone would then be insufficient.

Fixed-label projection: after synchronization every guaranteed map is
L C^d L^-1, an abelian cyclic group. This is a genuine letter-independent
signature (commuting guaranteed maps), not a bank/parity/letter-class
partition. It does not force finite detected partial maps to commute.
The advance set contains A (reachable nonclose or zero aggregate) and/or
other nonzero steps; constant0 repeats advance A. At prime83, gcd(A,83)=1,
so every label is reachable, and its translation group is transitive with
no nontrivial invariant block. No fixed t mod p bank follows: constant0
runs alone attain every label at each residue p<=12 at83. Prime toys are
binding; composite7/11 are not used (7/11 are prime); N8/N9 report-only.
Formal naming bits log2(83!)=413.899301; public mechanical bits0; deduced
bits0. Sampled L inherits the pinned seeded key prior, at most32 seed bits.
q,h,z are determined state, not additional free key choices.

## Synchronization theorem and B

For arbitrary starting h,z,q, after one common input h agrees. At the first
common adjacent nondecrease (UP) or nonincrease (DOWN), both pending sums
are cleared, so h,z agree. Every subsequent shared input makes the same
close decision and aggregate in both paths; q differences remain constant.
Their outputs therefore obey ONE fixed full-label permutation L C^d L^-1
on EVERY later letter and EVERY continuation. Different prefix lengths and
initial frame phases are included. UP input A-1 (DOWN0) is a universal
trigger even on the first shared input. If it does not occur first, at most
A-1 strictly decreasing (increasing) letters fit before a common close.
Consequently B=A is an unconditional bound. The conditional bound is the
index of the first universal-first or shared-edge trigger. B is a bound,
not a claim that all pairs require A. s is the maximum settling delay of
this state representation; measured reachable-state values are reported.

Under an explicitly iid letter law p, the probability that an L-letter
passage lacks the UP synchronization certificate is the elementary symmetric
polynomial e_L(p0,...,p[A-2]); DOWN excludes p0 instead. It is zero for L>=A.
Under uniform letters this is choose(A-1,L)/A^L for L<A. This is an exact
certificate-failure probability and an upper bound on actual failure:
identical starting memories or modular collisions can synchronize earlier.
For the pinned correlated TB3 source this iid formula is an explanatory
analogue only; empirical source rates are measured separately without
changing the source. Equal plaintext passages of length25 can have up to
A-25 residual bound, whereas lengths>=30 always synchronize both alphabets.
No raw Eye passage is inspected or inferred.

## Cost of rejoin and constructive fork

A close forgets pending history, but each old pending difference can alter
q before forgetting; phase agreement alone does NOT imply literal rejoin.
For aligned equal starting states, let G(w) be the sum modulo83 of all
closed-frame residues over a fork. If final h and z agree, zero persistent
difference is EXACTLY G(u)=G(v) mod83 (base advances cancel at equal length).
With no internal close and a common final trigger, equal modular sums give
zero persistent difference. Distinct letters may select the same successor
while emitting different outputs: this is496's update-collision escape,
not contraction of distinct states under a common input.

For iid fork words with shared admissible framing geometry F, let p_g be
the conditional probability of aggregate g and D the number of possible
aggregate values. Independent draws close equally with probability sum p_g^2,
at least1/D; uniform values give1/D. If every fork position is required
unequal, use the joint restricted sum of word probabilities, not sum p_g^2
unconditioned. Exact finite analogue counts below use those restrictions.
Fine aggregates can yield more distinct persistent differences and fewer
literal rejoins; coarse aggregates can concentrate returns across many pairs.
After a complete rejoin, ALL later common letters return, so a newly admitted
rejoining fork adds up to the available common-suffix length to S2. This
explains a tendency toward larger S2 under coarse aggregation, but not a
monotonic theorem: changed frame increments also change accidental equalities,
and the source supplies different fork words/lengths. S2 is measured.

UP witness: shared9^24; left [8,4,0,9], right [7,3,2,9]; shared9^4;
repeat the same fork; shared9^13. During each fork both frames stay open for
three descending inputs and close on9. Sums both21, all four consecutive
h+a addresses differ; after the close h,z,q are equal. Thus the exact mask
holds for EVERY static label key with no modification. DOWN reflects each
letter a to A-1-a, preserving equal sums and unequal address differences.
The plaintext form needs descending/ascending aggregate-equal triples with
one shared terminating trigger, then a shared4-letter passage and another
such fork. It is not guessed for the Eyes.

685's fixed-reader immediate-right-action support bound has hypotheses that
this h,z content machine does not satisfy. It cannot be applied to these
transitions to infer a swap cost or S2 bound. Its conceptual warning remains:
we account explicitly for every position touched by the output h+a register
and for the actual restricted collision probabilities. Both685 and662 are
unreviewed inputs, not accepted conclusions.
