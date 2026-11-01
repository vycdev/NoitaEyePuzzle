# Stopped canonical interval law — step823, paper-first

Start 2026-11-01 11:22:45 UTC. Synthetic sources only. Read-only context:
step818 explanatory note and PROOF, step816 corrected explanatory note,
818-U6/context search, research-map context and unchanged boot754. No historical
scientific implementation or catalogue is imported. No821/822 dependency.

Fix b=82, q=a+1. A word w over 0,...,a-1, length n, has probability
q^(-n-1). Its interval is obtained by appending EOF=a as a q-adic digit;
if the resulting integer is h, I=[h/Q,(h+1)/Q), Q=q^(n+1).
Choose the least m and then least k with Q*k >= h*b^m and
Q*(k+1) <= (h+1)*b^m. Exactly m base82 digits, including leading zeros,
are emitted. Endpoint equality is legal; the upper real point is excluded.
All words have m>=1, including empty. Previous label starts at82; digit d
maps to d if d<p, otherwise d+1; update p. Arithmetic resets per body.

## Four measures, plus a common fifth confusion

1. F_j=P(first label=j), or first DIGIT separately. Fixed reset implies
   F_82=0. It does not imply a missing82 in later positions.
2. G_j=E[count_j] per independent reset body; sum G_j=E[M]=L.
3. rho_j=G_j/L, the length-biased expected label proportion. Compare with
   1/83 for label flatness (1/82 for digit flatness).
4. Carried-register many-body expected counts: see kernel below. This is
   neither an independent reset body nor necessarily its stationary version.
5. H_j=E[count_j/M], sampling a body first then a position. Generally H!=rho.
   Both are reported; no truncation is renormalized into the infinite law.

## Infinite stopped law and rigorous omission bounds

Put r=a/q. P(N=n)=a^n/q^(n+1)=(1-r)r^n, so all words sum to1,
E[N]=a. The omitted probability after complete lengths0..D is
R=r^(D+1). The cylinder existence argument b^m>=2Q gives finite m
and the known logarithmic bound. For every alphabet used here q<=41,
82^(n+1)>=2*q^(n+1), hence the sharper integer bound 1<=M<=n+1.
Therefore the omitted expected length is at most
T=R*(D+2+a). This follows by summing (n+1)(1-r)r^n for n>D,
or geometric memorylessness; it includes ALL EOF flush digits.

For finite unnormalized totals C_j, S=sum C_j, A_j=finite first masses,
B_j=finite E[count_j/M], exact infinite intervals are:
  F_j in [A_j,A_j+R]; H_j in [B_j,B_j+R];
  G_j in [C_j,C_j+T]; L in [S+R,S+T];
  rho_j in [C_j/(S+T),(C_j+T)/(S+T)].
The last upper bound uses an omitted count x<=omitted length y<=T;
(C_j+y)/(S+y) is increasing since C_j<=S. The lower uses x>=0.
These are enclosing intervals, not sharp equalities. Exact uniformity is
refuted if 1/83 is outside any certified rho interval; overlap is UNKNOWN.
R and T are analytic infinite bounds, not estimates or a depth-as-equality.

## Useful aggregate counterexample, independent of numerical enumeration

For a=2, empty has mass1/3 and code[55]; so G_55>=1/3. L<=E[N+1]=3.
Thus rho_55>=1/9>1/83. For a=3, empty has mass1/4 and code[62]; L<=4,
so rho_62>=1/16>1/83. A universal exact reset aggregate-flatness law for
this construction is FALSE. These bounds do not settle a=27 or30.

For a=27 and30, empty has code[80] and mass1/28 or1/31. Each mass exceeds
1/82, proving first-DIGIT nonuniformity. Initial p=82 means first label=d,
and label82 has zero first mass. Empty-word bias alone says nothing decisive
about native length-biased totals. Continuous uniform points, random initial
registers and global-name averaging change the measure and are not substitutes.

## Polynomial first-output certificate, native a=27,30

For a continuing source prefix v of length t, its half-open interval J_v
has width q^-t and all possible stopped descendants have total mass q^-t.
If J_v is wholly contained in one base82 cell, all descendants' terminal
cylinders lie there. A terminal canonical cylinder cannot be coarser than
that first cell (m>=1). Thus all these codes have that first digit, and the
whole prefix probability can be assigned immediately. Otherwise inspect its
q children: its EOF child is classified by the exact canonical encoder;
its a continuing children are either assigned or retained. At depth K the
unassigned continuing prefixes have total mass U; each first mass is in
[assigned_d,assigned_d+U], and sum assigned+U=1 exactly.

Each unassigned prefix has at least one grid boundary d/82 strictly in its
interior. Disjoint prefixes have disjoint interiors, so at any depth at most
81 survive. At K, U<=81/q^K. This is a first-output theorem only: a cell
assignment cannot recover later count rewards, because its descendants have
different lengths/digits/register paths. The native finite bounds will use
K=5, target U<=1/100000; no greater depth after outcomes.

Native aggregate evaluation is prospectively NOT_RUN: the first-cell tree
does not aggregate later rewards, and we have no proved factor2 forecast for
a certified full-output reward tree under100000 states and600CPU seconds.
No computational-hardness claim is made. Native reset aggregate and carried
physical histogram flatness remain UNKNOWN. Symbolic L bounds and first-output
certificates remain valid native statements.

## Carried register: justified expectation formula, no flatness assertion

Let D(w) be the body digit string. For incoming p, deterministically map it
to labels, final register f_p(w), and reward g_p,j(w). Every new word is an
independent draw from the stopped source; arithmetic resets independently of p.
Consequently D(w) is independent of incoming p, though its emitted labels are
not. Define K[p,t]=sum_w P(w)1{f_p(w)=t}, G[p,j]=sum_w P(w)g_p,j(w).
K is stochastic and rewards are integrable since E[M]<=q in our domains.
For B bodies starting mu=delta82, expected counts are
sum_{i=0}^{B-1} mu K^i G; expected total length is B*L.
Any stationary pi exists for this finite stochastic matrix, and pi G/L is
its expected length-biased reward vector. We do NOT prove uniform stationary
pi, uniform rewards, irreducibility, mixing, concentration, almost-sure
histogram flatness, or numerical native K. Fixed initial bias and stationarity
are different. Relabelling the entire protocol is covariance, not physical
randomization. The iid-uniform-DIGIT off-diagonal Markov chain belongs to a
different law and supplies no stopped canonical source theorem.

## Preserved limits

No density/future-code-maximality lemma is used. The known copied-block0 vs1
length failure is retained without rerun. No mod101 explanation is supplied.
No actual input, natural source, fitted null, family odds, recovered bits,
unknown-key decoder/gate or recovery credit. Owner98%+equivalence gate unused.
