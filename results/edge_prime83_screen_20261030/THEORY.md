# Prime-83 scope, frozen laws and proofs — step704

EN order is `ABCDEFGHIJKLMNOPQRSTUVWXYZ ` (A=27); FI is
`ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ` (A=30). L is an injective static labeling
of Z/83; its actual inherited seeded distribution is preserved. Each of the
nine bodies resets q=h=0. At input a emit L[q+a], then simultaneously assign
q←q+a+f(h)+1 and h←a, with all q arithmetic mod83. SUM has f(h)=h;
FOLD has f(h)=2h mod(2A−7), modulus47/53. No guard or live deck update.
Inverse: x=L⁻¹(c), a=x−q mod83; reject a≥A, then perform the same update.
Injective labeling and A<83 prove unique legal per-step inversion.

For any reachable (q,h), next letters a,b give output-coordinate difference
f(h)+1+b. SUM ranges1..53 (EN) and1..59 (FI); FOLD ranges1..73
(EN: max f=46) and1..82 (FI: max f=52). All are strictly between0 and83.
This proves no adjacent doubles for every legal word, including reset's first
edge. It does not rely on a random/natural source. Reset emits only A labels;
that finite transient is not a persistent support lock.

Put g(a)=a+f(a), r=q+f(h). Then r′=r+g(a)+1, h′=a; output is
L[r−f(h)+a]. This exposes N genuine *register-state* blocks r=constant, each
of size A, but does not make a static output partition. It is not step475
SUM83, whose keyed distinct steps emit after advance and whose output has
no previous-letter chart. No novelty or family exclusion is claimed.

Reachability: zeros reach every (q,0), since a zero advances by1. Appending a
reaches every (q,a). Thus all NA states and NA² input-labeled edges are real.
At fixed time t≥2(N−1), words (1,0)^k 0^(t−2k), k=0..N−1, end with h=0
and q=t+k g(1). For our declared prime toys and N83, gcd(g(1),N)=1.
Hence **each such exact time** can emit every label (append a=0). This is
stronger than saturation at each residue t mod p, p≤12, and explicitly
rules out a persistent proper time-conditioned output support. It permits
early restricted reset support.

Any static output block system preserved bijectively by every legal uniform
transition must, in particular, be preserved by C:x↦x+1: choose reachable
h=0 and next letter b=0, with q arbitrary. In a partition preserved by C,
if u~v then u+k~v+k for every k. At prime N, u≠v forces the whole set into
one class. Thus no nontrivial proper static-output blocks exist for the
quantified law. This uses reachable register states, not cyclic primitivity
alone. It does **not** assert that the NA-state machine is primitive (it is
not), or that arbitrary time/cipher machines are excluded. Pair-generated
partition closures and fixed-time full-support witnesses are independently
checked at N5/N7/N11/N83. Composite685 statements remain unchanged.

For two starting states, the first shared input emits with difference
δ0=q₂−q₁. Thereafter h is identical and q difference becomes the constant
δ1=δ0+f(h₂)−f(h₁). Thus all future outputs, after burning exactly one
input, obey the single permutation σ=L C^δ1 L⁻¹, for **every** common
continuation. Equal internal states require δ1=0; a fixed nonidentity output
permutation is not equality. Settling1 is sharp when f is nonconstant:
reset (0,0) and reachable (0,1) (prefix 0^(N−2),1) on common suffix
0^(N+1) send the same left label at times0,N to different right labels.
The FOLD A4 toy has f=0 and settling0, explicitly retained.

At a distinct isolated fork a/b after any common prefix, lag1 coordinate
difference is a−b; from lag2 onward it is g(a)−g(b), invariant for every
common suffix. SUM g=2a is injective at83. FOLD EN g=3a for0≤a≤23 and
3a−47 for24≤a≤26: the former are0 mod3, the latter1 mod3, all in0..69.
FI g=3a for0≤a≤26 and3a−53 for27≤a≤29: residues0/1 mod3, all in0..78.
Thus all N83 distinct isolated forks have **infinite onset**, proved rather
than inherited. Non-isolated multi-letter differences can cancel; no bound
on natural S2/13-runs follows. FOLD N11/A5 has g=[0,3,3,3,6], giving legal
lag2 state-merging forks; this counterexample to a universal-toy infinity
claim does not change the N83 law. All declared toy laws are no-double legal:
SUM (N,A)=(5,2),(7,3),(11,5); FOLD=(5,4),(7,4),(11,5). Exhaustive finite
word/state checks quantify these precise alphabets, not all possible keys.

For honest equal-input passages with at least one shared input burned, maps
are restrictions of σδ=L C^δ L⁻¹. Their extensions compose by addition,
σδ σϵ=σδ+ϵ, commute, and agree on genuine coordinate triangles. Every
such partial composition also agrees whenever both sides are defined.
Therefore genuine covariance alone supplies **zero noncommuting arrows**;
the floor119 would have to arise from incidental canonical isomorphs or
passages outside that common-source premise. Canonical discovery tests
bijection/equality patterns, not plaintext identity, so its whole output is
not proved translation-only. There is no justified universal N83 obstruction
to the measured five floors. Eligibility here is absence of the specified
mathematical lock, not preservation of structural floors. No model/family
weights, selected arm, significance gate or recovery credit changes.
