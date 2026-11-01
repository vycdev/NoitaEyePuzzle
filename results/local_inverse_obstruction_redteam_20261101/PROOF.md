# Independent derivation, step 860

Derived from the disclosed domain only, before reading 852's S2 note, proof,
code or receipts. All sources are arbitrary words over Z_A; N>A>=2. The
supplied naming rho is a permutation. Time t is one-based. At reset s=p=0.
At event t, form b=(a-s) mod A (DIFF), or b=a (DIRECT), set
p=(p+1+b) mod N, emit rho(p), then set s=a. This explicitly supplies the
carrier update implicit in the task's carrier description.

## Full-stream inverse, injection, replay and no doubles

Invert rho to obtain q_t. With q_0=0, d_t=(q_t-q_(t-1)-1) mod N.
A valid output has 0<=d_t<A. Because b lies in [0,A-1] and A<N,
d_t=b_t uniquely, immediately, with no lookahead. DIFF recovers
a_t=(a_(t-1)+d_t) mod A, starting a_0=0; DIRECT recovers a_t=d_t.
These formulas inductively reproduce every source and state and hence every
output on re-encryption. They prove injection for every finite source,
including epsilon, and the corresponding infinite streams. They require
carried source state in DIFF; "immediate" does not mean output-only local.
The carrier step 1+b is in [1,A], so never 0 modulo N. Consecutive outputs
are unequal under injective rho. Reset boundaries are not adjacent events.

## Universal obstruction when A does not divide N

Let h=ceil(N/(A-1)). Define u as h zero b-digits and v by greedily
filling h b-digits from the left, each at most A-1, with total N.
Both are legal: (h-1)(A-1)<N<=h(A-1). Append K zero b-digits
to each. Convert b to source by cumulative sum modulo A. At clock h,
both carriers are h modulo N, and thereafter their entire output tails
agree, under every supplied naming. Their source tails are respectively
0 and r=N mod A, unequal when A does not divide N.

For ANY proposed fixed finite left radius L and right radius R (including
R>0), choose K>=L+R+1 and t=h+L+1. The complete output window
[t-L,t+R] is in the shared tail, at the SAME absolute clock in two bodies
of the SAME total length. The two desired source symbols differ. Therefore
no deterministic output-only function of that window, key, clock and body
length is an all-source inverse. The same argument defeats a radius bounded
uniformly by a constant even if its actual radius varies with time/content.
Choose K larger to make t strictly interior to any desired margin.

Finite framing, knowledge of the length, EOF position or EOF marker does not
help: both bodies have identical lengths and the same entire output suffix
through EOF. Even access to all future output, not merely bounded positive
lookahead, cannot distinguish this pair after h. On infinite bodies append
zeros forever. This does NOT prohibit reading a remote prefix, using a
carried source state, receiving a source-state boundary oracle, restricting
the source language, or a bound that grows to include the reset prefix.
K=8 is a physical illustration, not the universal proof.

## Boundary and constructive consumer

When A divides N, the obstruction's source difference vanishes. In fact
DIFF has the output-only clock-supplied inverse
a_t=(rho^-1(y_t)-t) mod A, since q_t=t+sum(b) mod N and reducing
modulo A respects reduction modulo N. This establishes the boundary for
this exact carrier; no boundary-classification experiment is added.
DIRECT always has radius-one inverse d_t above (reset supplies q_0).
It satisfies the same alphabet, reset, length, naming, finite-state, rate
and no-double obligations, but changes the source-memory law. It entails
no passive-source likelihood, grammar, Eye model or recovered information.

The concrete solver consequence is conditional but decisive: an exact DIFF
solver on unrestricted sources for A not dividing N cannot replace carried
source state with independent bounded local wire windows. It must carry
source state or impose and justify extra nonlocal/interface constraints.

## Two full physical mutants, derived before launch

Write a_0=0, and let the original supplied inverse act on ACTUAL outputs.
M1 changes only DIFF to m_t=(a_t+a_(t-1)) mod A. Its actual carrier is
q_t=t+sum(m_j) mod N. The original inverse returns
hat(a_t)=sum(m_j) mod A = a_t+2*sum_(j<t)(a_j) mod A.
Original-source expected b_t remains (a_t-a_(t-1)) mod A;
the coordinate discrepancy is sum(m_j-b_j) mod N. DIRECT and epsilon
are unchanged; some nonempty DIFF rows also remain unchanged.
M2 changes only DIRECT to m_t=(a_t+1) mod A. Original inverse returns
hat(a_t)=m_t, unequal at EVERY nonempty DIRECT source event. Its carrier
discrepancy is t-A*count(j<=t:a_j=A-1) modulo N. DIFF and epsilon
are unchanged. Original inverse/replay expectations are never modified.
For identity labels, y=q. For cubic labels, y=(q^3+7) mod N; injectivity
means coordinate inequalities imply label inequalities, though numerical
coordinate differences and label differences need not be the same.
All three N are prime, with gcd(3,N-1)=1, so this cubic naming is a
permutation (checked exhaustively per row in all three independent routes).
Replaying the recovered source through the ORIGINAL rule may reproduce
the actual output even when its source is wrong; replay alone is insufficient.

All claims rest on the algebra above and complete finite physical consumers,
not scalar/parser accounting alone. No historical qualification is regraded.
