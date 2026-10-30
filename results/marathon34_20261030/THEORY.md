# Immediate settling and a support cost (step685)

Scope: a finite, guard-free deck D, injective fixed readers r_a, emission before
right update D<-D U_a, every common continuation allowed. This includes no
queue or reader state. Settling s=0 follows exactly: if E=sigma D, then
E U_w=sigma D U_w, so the same output relabelling holds immediately at every
later letter, even across unequal prefix lengths.

For a fixed isolated fork a!=b, V=U_a^-1 U_b. Define
Q_L = union { U_w(r_c): c in alphabet, 0<=|w|<L }, with composition in the
physical update order. There are no returns at lags1..L for ANY common word
iff Q_L is contained in supp(V). Proof: at lag j+1 the output equality is
U_a U_w(r_c)=U_b U_w(r_c), exactly V fixing U_w(r_c). Union over all words.
Thus |supp(V)|>=|Q_L|>=A. If U_a=S T_a and each T_a is a product of at most k
transpositions, supp(T_a^-1 T_b) has size<=4k, hence k>=ceil(|Q_L|/4).
More generally k_a+k_b>=ceil(|Q_L|/2). This is a necessary cost, not a
sufficient design rule and not an S2 or natural-language prediction. It is
strictly scoped to fixed-reader right actions. The earlier490 floor follows
from the first reader set; the union over all short common words makes the
finite-horizon cost explicit. No theorem weight is assigned.

PORTAL41 supplies a proposed non-rail witness s=0,onset4 at N83. T_a rotates
two41-site chambers by a+1 and fixes82; S=(40,41,81,82). Every fork a!=b has
moved set0..81. A common reader starts0..29, needs one step to enter chamber1
at41, cannot reach exit81 on the next step (increments1..30), and can reach
81 and then82 on step3. Thus lags1..3 are suppressed; lag4 can return. This
has full82-site relative support, respecting the cost bound. It uses no
action delay, moving reader, parity schedule or output guard. Its action group
is transitive on83, hence has no nontrivial blocks because83 is prime. Toy
onsets can differ and are declared separately rather than extrapolated.

LATIN_SAFE has V=C^(b-a), a derangement for all distinct a,b at primeN7/83;
at N8/9 a nonzero cyclic shift still has no fixed sites. Thus onset=infinity,
s=0, under every isolated fork. The no-double perfect matching is part of the
key construction, not a guard. This is an instance of490's known derangement
principle, not a new general refutation. It suppresses later isolated returns
too, a possible cost to be measured on unchanged natural fork durations.

EDGE_SUM is non-deck: q+=a+h+1,h=a, emit L[q+a]. Two initial register states
after one shared input have the same h and a fixed q difference, so s<=1;
s=0 is generally false because the first input also changes that difference.
After isolated a/b, lag1 difference=a-b and from lag2 difference=2(a-b),
nonzero mod83, so onset=infinity. No doubles: q'+b-(q+a)=h+1+b in1..59.
EDGE_FOLD replaces h by f(h); lag2 difference is g(a)-g(b),g=a+f(a).
Its claim requires injectivity of g moduloN; the code enumerates it separately
for EN27/FI30 and reports any failure without changing the rule.

No universal positive bound on natural S2, corner frequency, distinct observed
labels or E follows: source fork lengths/pairs and reader occupancy remain
essential. No source law or target input is fitted here.
