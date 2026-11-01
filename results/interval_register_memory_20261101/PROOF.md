# Register memory and carried rewards — step824, paper first

Start: 2026-11-01 12:10:32 UTC. Synthetic only. This proof precedes all
catalogue outcomes. N>=3, b=N-1, digit 0<=d<b, register 0<=p<N.
T_d(p)=d if d<p, and d+1 otherwise. Arithmetic is reset per source body;
the physical label register is carried. A row is a whole digit/source word
and incoming register, not an independent-digit draw.

## 1. Exact dependence theorem

T_d has image {d,d+1}. On that pair T_d exchanges the two points. For e!=d,
T_e is constant on that pair: it gives e when e<d, and e+1 when e>d.
These three facts follow directly from the two inequalities in the definition.
Consequently an empty string gives the identity, and a nonempty string has a
nonconstant final-register map IF AND ONLY IF it is a constant string d^m.
For d^m, the low incoming class p<=d begins with d+1 and the high class p>d
begins with d. The two paths alternate, remaining different at every step.
For even m the final low/high values are d/d+1; for odd m they are d+1/d.
Both classes are nonempty for every legal digit. The first different adjacent
digit, at position r+1 after the maximal initial run d^r, collapses the paths;
every later symbol and state then agrees. This is a proof for all lengths/N,
not an inference from the bounded catalogues.

For two incoming registers in the same initial threshold class all labels
agree. For opposite classes, precisely the first r labels differ. Each path
alternates d and d+1 there. Their full count vectors are identical when r is
even, and differ by one unit transferred between d and d+1 when r is odd.
Writing e_j for a unit row vector, and using incoming N-1 as reference,

 g_p(D) = g_{N-1}(D) + 1{p<=d} 1{r odd}(e_{d+1}-e_d).

Thus Hamming distance is r<=m, count L1 distance <=2*1{r odd}<=2,
count Linfinity distance <=1, and normalized count L1 distance <=2/m.
For a prefix of length t replace r by min(r,t); the alternating imbalance
is at most one. Empty digit strings have zero rewards and identity state.
Empty SOURCE words below are different: their EOF code is nonempty.

State forgetting gives suffix ciphertext synchronization for the SAME digit
string. It neither erases earlier ciphertext nor identifies/erases plaintext.
It gives no transport theorem for arbitrary copied source blocks: arithmetic
histories can give different digits and lengths (the preserved step818 witness).
Even synchronized bodies need not have uniform label rewards. For example
N=3, digits 0,1 synchronize to2, while incoming2 emits0,2 and incoming0 emits1,2.

## 2. Strict carried-law reduction, with whole-body correlations intact

Let D be an arbitrary incoming-independent nonempty random digit string.
Define c_d^o=P(D=d^m, m odd), c_d^e=P(D=d^m, m even),
beta_d=c_d^e-c_d^o, h_d=P(first digit d AND maximal initial run odd),
v_t=P(D nonconstant AND synchronized final state t), H=E[g_{N-1}(D)].
No digits in one body are factorized. With L=E[|D|],

 K[p,:]=v + sum_d c_d^o e_{T_d(p)} + c_d^e e_{T_d^2(p)},
 G[p,:]=H + sum_{d>=p} h_d(e_{d+1}-e_d).

This replaces an entire incoming-indexed infinite word sum by O(N) scalar
state/reward statistics (v,c^o,c^e,h,H). H still requires full reward
aggregation; h needs only initial-run parity, not later digits. One useful
ray expression is h_d=sum_{k>=0}(A_{d,2k+1}-A_{d,2k+2}), where
A_{d,r}=P(|D|>=r and its first r digits are all d). These are nested whole-code
prefix events, not iid digit probabilities. This expression alone is not an
evaluation algorithm; the bounded initialization theorem below is independent
of evaluating H or these rays.

Adjacent contrasts diagonalize the kernel:
 (e_d-e_{d+1})K=beta_d(e_d-e_{d+1}),
 (e_d-e_{d+1})G=h_d(e_{d+1}-e_d).
For initial p<q, expected count differences over B independent bodies equal

 sum_{d=p}^{q-1} h_d S_B(beta_d)(e_{d+1}-e_d),
 S_B(x)=sum_{i=0}^{B-1}x^i (=(1-x^B)/(1-x) if x!=1).

These identities hold also for UNNORMALIZED finite source restrictions, using
their substochastic K and weighted G; they do not condition on truncation.

## 3. Canonical stopped source yields a uniform initialization bound

Fix native b=82, q=a+1<=41. P(w)=q^(-|w|-1), source symbols0..a-1,
EOF=a. Put h=base-q integer (w,EOF), Q=q^(|w|+1). The canonical code is the
least m, then least k, such that Q*k>=h*b^m and Q*(k+1)<=(h+1)*b^m.
Exactly m digits are retained, including leading zeros. Endpoint equality
is legal; the upper real point is excluded. EOF flush is included.

Stopped source intervals are pairwise disjoint. Their contained code cylinders
therefore form a prefix-free set, with one code per word. For each fixed d,
all strings d^m are prefix-comparable. AT MOST ONE source word can have a
constant code on digit d. Its mass is <=1/q. Hence

 c_d=c_d^o+c_d^e<=1/q, |beta_d|<=1/q<1, sum_d h_d<=1.

This uses the actual canonical source, not a uniform-digit surrogate. For any
two initial registers, any mixture of initial registers, or a stationary start,
the difference in cumulative expected rewards over B bodies has L1 norm at
most 2q/(q-1) and Linfinity norm at most q/(q-1). Dividing by the common
expected total length B*L gives L1 <=2q/((q-1)B*L), also <=2q/((q-1)B).
This is a certified finite-initialization REWARD bound, independent of source
length enumeration. It applies symbolically to a27/a30 with q28/q31.

Since adjacent differences span the zero-sum row space, K has eigenvalues
1 and beta_0,...,beta_81, and a unique stationary distribution pi. There is
no assertion of a well-conditioned eigenbasis in another norm. In total
variation, a common-body coupling gives
 TV(delta_p K^B,delta_q K^B)<=sum_{d=p}^{q-1} c_d^B<=q^(1-B), B>=1.
The coupling survives only if all B bodies have constant codes on the SAME
threshold digit separating the original registers. Empty source words do
not break the argument because their codes are nonempty.

Writing k=K[N-1,:], F_pi(j)=sum_{t<=j}pi_t, stationarity gives the exact
finite formula F_pi(j)=sum_{t<=j}k_t/(1-beta_j), j=0..N-2. Therefore
 pi G=H+sum_d h_d F_pi(d)(e_{d+1}-e_d).
Uniform stationary state or rewards are NOT automatic. Uniform state would
require sum_{t<=j}k_t=(j+1)(1-beta_j)/N at every cut. Uniform rewards
additionally require the displayed H/h equations to equal L/N coordinatewise.
Native H,h,v remain unevaluated here: native aggregate, stationary reward
flatness and physical histogram concentration remain UNKNOWN/NOT_RUN as in823.
Mixing of this register and bounded expected initialization bias do not prove
physical histogram concentration. The stopped source is not a natural-text law.

## 4. Optional exact finite expression for the constant-code statistics

For 1<=d<=80 let x=d/81. Repeated exact base-q expansion uses remainders
0..80: r_0=d, s_t=floor(q*r_{t-1}/81), r_t=q*r_{t-1}-81*s_t.
Stop at the first s_t=a (EOF), or at a repeated remainder, including0.
There are at most81 steps. If EOF occurs, its preceding source digits specify
one candidate word; otherwise there is no constant code for d. A constant
code cylinder contains x strictly in its interior, so x must be interior to
that word's stopped interval. If x lies on an endpoint, no candidate can pass.
Compute the candidate's canonical code symbolically and retain its mass
q^-t ONLY IF it is d^m, assigning its parity. This is an exact finite
expression, not a native numerical computation in this task. Digit0 is
impossible because every stopped interval has positive lower endpoint.
Digit81 is impossible: any such cylinder lies in the empty-word EOF interval;
the latter has a legal one-digit cylinder with leftmost digit <81 when q<=41,
so its canonical code is not81, and other source intervals cannot contain it.
The endpoint case follows because all rightmost cylinders meet1 and all
nonempty stopped words lie below the empty-word EOF interval.

## 5. Infinite-law tails and finite validation scope

For complete source lengths0..D, retained mass Z=1-R with
R=(a/q)^(D+1). Cylinder existence b^m>=2Q and q<=41 imply
1<=m<=|w|+1. Omitted expected reward length is at most
T=R*(D+2+a). Each K entry, c/h/v mass gains at most R; each G/H entry
gains at most T; L lies in [L_D+R,L_D+T]. Beta lies in
[beta_D-R,beta_D+R] intersect [-1/q,1/q]. These are bounds on the infinite
law, and all finite sums remain unnormalized. h's omitted total is <=R,
so all omitted incoming-dependent G contrasts have L1 <=2R, sharper than2T.
The general initialization bounds above need no truncation at all.

Complete universal tests N3/4/5, digits lengths0..5, every p:8470 rows.
Complete stopped tests N83, a2 lengths0..5 and a3 lengths0..3, every p:
8549 rows (63+40 source words, each83 registers). Eight frozen native digit
recipes add664 rows per catalogue. These small-a corroborations do not
determine a27/a30. No native word enumeration, Monte Carlo, Eye access,
family points, recovered bits or unknown-key recovery credit. The98% plus
proven-equivalence recovery gate is unchanged and unused.
