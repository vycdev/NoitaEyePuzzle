# Exact persistent-deck return law (written before synthetic draws)

There is no exact probability determined by support size s and FIFO length k
alone. The positions of the support, common actions, reader path, source law,
and previous-output exclusion matter. In particular (1-s/83)^13 is not a law
of LF4. This task uses the exact conditional law below and labels the simpler
support calculations as reference laws, rather than fitting them to the Eye.

Write E=D Delta, with decks mapping positions to distinct faces. Following
inputs a,b, Delta'=U_a^-1 Delta U_b. Under common input it is conjugation;
support is constant and a nonidentity difference cannot merge. For common
word a_1..a_r let V_0=I, V_t=U_a1...U_at. With aligned registers, raw readers
are q_t=R[(sum c_j h_j + c_current a_t) mod A], with every coefficient a unit
mod A. K0 has q_t=R[a_t]. The initial-coordinate reader is x_t=V_(t-1)q_t.
Without the exclusion, agreement for all r ticks is exactly
supp(Delta_0) intersect {x_1,..,x_r}=empty. Therefore, for any declared common
word law mu, P_r=sum_w mu(w) product_t 1[Delta_0(x_t)=x_t]. FIFO memory
enters through q_t and mu, not by causing the deck to merge.

Exact exclusion correction: at an aligned tick let v=D^-1(last), e be the
first nonreader, and q in R (Latin frames permute R and fix e). Left underlying
site is l=e if q=v else q; right underlying site is j=Delta(e) if Delta(q)=v
else Delta(q). Agreement iff l=j. For last absent use v=-1. This predicate
also applies at unequal last faces using their separate left coordinates
v_L=D^-1(last_L), v_R=D^-1(last_R): l=e if q_L=v_L else q_L;
j=Delta(e) if Delta(q_R)=v_R else Delta(q_R). Guarded coincidences need not
be literal fixed-point reads. A transposition (v,e), for example, can create
one. Both output letters, separate histories and last faces must be retained.

Here is an exact full-mask probability, including such boundary effects.
State X=(D,E,h_L,h_R,last_L,last_R,source_state). For each tick and desired
output equality z, define the substochastic matrix
 M_t^z[X,Y]=sum_(a,b) nu_t(a,b|X) 1[T_(a,b)(X)=Y]
                         1[(emit_L(X,a)=emit_R(X,b))=z].
Then P(mask)=pi M_1^=...M_24^= M_25^!=...M_28^!=
 M_29^=...M_32^= M_33^!=...M_36^!= M_37^=...M_49^= 1.
This is an exact finite sum, also for the frozen natural source with its source
state included; it is not a tractable scalar function of s. For equal-input
runs nu is diagonal. Our explicit toy diagnostic uses iid uniform common
letters on equal blocks and uniform unequal ordered pairs on the two four-tick
blocks. If all 49 inputs agree from identical states the mask probability is
exactly zero. The input pattern is a conditioning assumption, not an inference
from the output mask. The finite-memory injective-tuple theorem cannot replace
these emission predicates.

For reference only: if transported reads are iid uniform on N sites and
independent of a fixed difference, P_r=(1-s/N)^r. If the support is uniform
among s-subsets independent of a path visiting m distinct sites, its exact
avoidance probability is C(N-m,s)/C(N,s), zero if s>N-m. Averaging this over
the reader law's m gives the corresponding exact support-placement law.
These calculations omit active exclusion and must not be multiplied across
mask blocks unless their conditional independence is separately established.
The exact matrix product above supplies the full mask law without it.

TCm actions are S T_a, with T_a a product of m transpositions. One unequal
tick increases support by at most 4m: Delta'=U_a^-1 Delta U_a (U_a^-1 U_b).
Starting equal, four unequal ticks thus give s<=min(N,16m); common ticks do
not change it. TC8/TC16 offer no useful small-support guarantee, but have no
universal positive lower bound: repeated actions/cancellations can keep it
small. A TC1 prefix variant has s<=16 after four unequal ticks (<=32 after
eight), so it is the one predeclared small-support escape arm. Its single
transposition is the first of each frozen TC8 letter tape; S and all other key
material are unchanged. It retains a persistent deck and uses temporary
exclusion to preserve an injective no-double reader. This is a coupled prefix
prior, not an independently sampled TC1 law.

Consequently there is no family-wide OBSTRUCTION from support alone. Small
nonzero support can avoid every reader on an arbitrarily long common word.
ESCAPE here means an exact possible persistent-state return mechanism, not a
claim that the TC8/TC16 source prior makes the full mask likely. Exact reference
thresholds, exhaustive toy counts, and the family-map support census are separate
receipts. Published Eye numbers are comparison endpoints only.
