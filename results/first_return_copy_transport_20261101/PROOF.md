# Copy transport: frozen proof, step 832

Start 2026-11-01T13:49:36Z. Synthetic coordinates only.

Let X be a finite set of size N, with complete deterministic permutation
actions F_a. Processing a letter first applies F_a and then emits the new
coordinate, named by a bijection lambda:X->L. The entering coordinate is virtual,
not emitted. Every finite word over the supplied menu is permitted here.

Three quantifiers must be separated. (I) Fix a global state correspondence h
between two machines F,G and ONE output bijection rho, independent of word,
time and current state. Transport from x to h(x), for every x and word, is
equivalent to h F_a=G_a h for every a and rho=lambda_G h lambda_F^-1.
Necessity of the first equation follows by observing both the one-letter and
two-letter words and using surjectivity of an action; sufficiency is induction.
Full bijective coordinate outputs identify h; with incomplete/noninjective
outputs only observable quotients may be constrained. Within one machine h
lies in C=intersection_a Centralizer(F_a). This does NOT mean one fixed rho
can send every x simultaneously to every possible y: that literal claim is
impossible with injective outputs and N>1. A global correspondence must be fixed.

(II) For a FIXED pair s,t, allow rho_{s,t}, still independent of the common
word. If an anchor A is a full N-cycle, such a rho exists for ALL words iff
there is h in C with h(s)=t. To prove necessity, nonempty anchor powers reach
every coordinate, including s via A^N. At the corresponding emitted positions
rho therefore defines h on ALL of X. Compare an arbitrary nonempty reaching
prefix u with ua: h F_a=F_a h at its endpoint. In particular A^N forces
h(s)=t. The converse is induction. More generally use nonempty full reachability
and the same endpoint consistency; absent these hypotheses, a pair-specific
all-word statement need not imply a global centralizer. Restricted source
languages need their own extension/reachability proof.

(III) For ONE finite pair of traces, an individually fitted bijection exists
iff their canonical equality partitions agree. A consistent bijection between
the used labels extends to the unused labels because the full alphabets have
the same finite size. This need not work for another word. All words of length
one have equal partitions, regardless of universal covariance failure.

Fix a cycle origin and write A(i)=i+1 mod N. Any h commuting with A is A^d:
h(A^i 0)=A^i h(0), so h is determined by h(0). Thus inspect exactly N candidate
rotations, not a permutation group search. Define D={d: A^d commutes with all
menu actions}. D is a subgroup of Z/N; pair transport iff t-s belongs to D.
If N is prime and d!=0, gcd(d,N)=1; Bezout gives an integer m with dm=1 mod N.
Commuting with A^d then entails commuting with A=(A^d)^m. Hence if ANY menu
action B is not an anchor shift, D={0}. If every action is a shift, D=Z/N.
For composite N a nonshift can commute with a proper nonzero rotation:
N=4, B=(0 1)(2 3) commutes with A^2, yet is not A^k. Retain the subgroup
exceptions; no S_N or A_N generation claim is made.

Constructive witness, for any N and a particular B,d with [B,A^d]!=1:
let s<t, d=t-s mod N and choose the LEAST q in 0..N-1 such that
B(A^q t) != A^d B(A^q s). Use w=1^(N+q) b. Its first N EMITTED positions
are A s,...,A^N s and their translates by A^d; they include every label and
force the only fitted relabelling to be A^d. All extra anchor outputs obey it.
The final B output violates it, so the equality partitions differ. Its previous
matching anchor index is j=(B(A^q s)-s-1) mod N in zero-based indexing; the
other trace does NOT match at j. Length N+q+1<=2N. If no q exists, A^d
commutes with both generators and ALL common words in {1,b} transport instead.
This is a proof for arbitrary length, independently of finite validation.

For the native rule S=0..82, p=101, raw addition by nonzero b is a full p-cycle;
delete hidden points to obtain F_b, a full N-cycle. F_1=A. F_14(0)=14,
but F_14(69)=10 (69->83->97->10), whereas A^14(69)=0. Thus B=F_14 is a
nonshift and N=83 is prime. Every distinct pair has the constructed witness
using ONLY literal steps 1 and 14, both in the unchanged 27/30 menus. A full
anchor prefix by itself transports, and ordinary copied text can accidentally
transport. No frequency, natural-language, ciphertext-only or Eye test follows.

Local decoder collisions in tiny {1,b} menus do not invalidate their transport
test but forbid treating those menus as automatically legal text alphabets.
Naming conjugates all maps and the centralizer, preserving equality partitions;
arbitrary legal bijections cost the existing 413.90 naming bits natively.
No naming/action/key bits have been recovered. No flatness/mod101-sum explanation,
alpha refinement, source-language erasure or interval-law inference is supplied.
Historical 827's frozen 2*sum(1..17)+66*18 scalar error remains untouched:
the expression is 1494, not 1188. Exact alpha stays UNKNOWN, 42..52.
