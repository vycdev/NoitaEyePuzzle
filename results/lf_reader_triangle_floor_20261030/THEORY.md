# Exact triangle composition and the LF4 premise

This statement is fixed after the Stage1 replay and before the toy enumeration.
It explains the counter's definition; it does not claim a new reader theorem.

Let C_i(t) denote an arbitrary finite output sequence. An exact passage edge
e=(i,j,I,d,f) has interval I in body i, integer offset d, and a partial
bijection f such that f(C_i(t))=C_j(t+d) for every t in I. No encoder or
plaintext assumptions enter this definition.

For AB, BC and AC edges, put d=d_AB, e=d_AC. Suppose
d_BC=e-d and define J=I_AB intersect I_AC intersect (I_BC-d).
Then for every x occurring in C_A(J),

    f_AC(x) = f_BC(f_AB(x)).

Proof: choose t in J with C_A(t)=x. Exactness gives
f_AB(x)=C_B(t+d), then f_BC(f_AB(x))=C_C(t+e).
The AC edge gives f_AC(x)=C_C(t+e). Thus the values agree. The partial
bijections also show that all three aligned overlaps have the same number
of distinct labels. Inverting or rotating the three edges preserves that
number. Consequently the canonical counter's six orientations have zero
conflicts, and its maximum agreement count is exactly the largest number
of distinct labels in any such J. An empty catalogue yields zero support.
This holds for EVERY sequence and EVERY reader, including LF4, K0 and nulls.

For arbitrary partial maps the necessary and sufficient failure condition is
the existence of x in dom(f_AC) intersect dom(f_AB) intersect
f_AB^{-1}(dom(f_BC)) with unequal targets. Such an x cannot be in C_A(J)
under the hypotheses above. It can occur outside that realized support,
across disjoint passage intervals, or when offsets do not close. Independently
chosen full-permutation extensions can also disagree on unseen labels.
None of those is a failure of the sixth-floor counter. A claimed failure ON
J is a certificate/implementation error, rather than a cipher phenomenon.

Example outside the hypotheses: take the no-double bodies A=(0,1,0),
B=(1,2,1), C=(0,2,3). AB uses A[0]=0 -> B[0]=1, BC uses B[2]=1 ->
C[1]=2, and AC uses A[2]=0 -> C[2]=3. The three valid singleton passages
give 0->1->2 but 0->3; offsets do not close and their common overlap is
empty. The toy receipt also seeks an actual legal physical example with
closing offsets but disjoint supports. No off-overlap arrow is counted as
an overlap conflict.

For LF4's conditional 198-style statement, a complete state is (D,h,last),
where D maps sites to faces. For a full face permutation sigma define
H_sigma(D,h,last)=(sigma composed with D,h,sigma(last)), preserving the
absent sentinel. Equal h chooses equal Latin reader sites. If last is in
the reader bank its physical location and the spare location are the same
under H_sigma, so the temporary exclusion acts at equal coordinates. Outputs
are sigma-related; the common positional right update D <- D U_a and the
identical history update preserve H_sigma. Induction proves covariance for
every common continuation from these related complete states. If three
states are H_rhoA(x), H_rhoB(x), H_rhoC(x), their full maps
sigma_ij=rho_j composed with rho_i^{-1} compose everywhere.

Equal last-three-input histories alone do not imply this premise: an
incompatible previous face can choose different temporary exclusions. The
existing 343/356 counterexamples remain intact. No uniform settling or
arbitrary-history survival claim is made. Losing a pairwise isomorph can
remove a triangle or shorten its overlap; it cannot produce inconsistent
arrows on the overlap of three exact, geometrically closing passages.

A sufficient zero-conflict condition is therefore simply exact edges,
closing offsets, and evaluation on the realized common overlap. All legal
reader outputs already satisfy it. It gives no lower bound of 25 distinct
labels, no positive triangle frequency, and no E8 or S2 bound. It cannot
justify a repair variant. Under the frozen anatomy stop rule, Stages3/4
are not authorized in this run once the conflict-tag gate fails.
