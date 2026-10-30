# Stage 1a: the commit delay has two opposite source-dependent effects

Composition is (AB)(i)=A(B(i)). Emission precedes the update. At time t,
emit D_t(r_(b_t)), then D_(t+1)=D_t S T_(b_(t-d)). A blank prehistory has
T_blank=I. Time0 is the first unequal input and output, and lag ell is time ell.
K counts unequal letter pairs, including time0; equal text starts at time K.

## The unconditional early-zero assertion is REFUTED

Starting from equal decks and equal queues, no differing queued update has
committed before output d+1. Hence D^left_t=D^right_t for 0<=t<=d, and

    output equality at lag ell <= d  iff  b^left_ell=b^right_ell.

Injective readers prove this equivalence. Distinct letters cannot collide, but
identical resumed letters must collide. For an isolated K=1 fork, occupancy
is ONE at every lag1..d, rather than zero. Under the absorbed episode law,
o_ell=P(K<=ell) for ell<=d. Zero is valid only conditional on the letters
remaining unequal through that lag. K's marginal alone cannot give the other
lags without a letter/source law. This refutes the premise without an Eye read.

## Exactly d common letters suffice; the uniform state bound is sharp

At the beginning of output K+d, each pending queue consists entirely of the
common inputs K..K+d-1. From this point readers and right updates coincide.
Thus sigma=E_(K+d) D_(K+d)^-1 is unchanged for every future common continuation:
E U (D U)^-1=E D^-1. Arbitrary initial decks and queues are allowed.
The d outputs at K..K+d-1 cannot be universally included. Just before the
last old unequal queue entry commits, different U_x,U_y change the full
deck relabelling: E U_y (D U_x)^-1 != E D^-1 if U_y!=U_x. So d is the sharp
worst-case uniform deck-state settling bound. Degenerate keys/equal queues and
particular realized output words can settle sooner; the statement is not that
every observed word needs d deletions. A fixed queue-derived read permutation
also synchronizes after d and obeys the same bound.

## Passage and floor cost

A common plaintext passage of length L has a guaranteed fixed-map suffix of
length max(0,L-d). The canonical172 detector requires length>=24, at least3
repeat constraints (length minus distinct labels), and literal equality<=1/4,
then takes maximal windows. A pre-delay length L<24+d therefore loses its
length certificate. Even L>=24+d must recheck its suffix repeat constraints
and literal-equality fraction. The six floors stay 18/13/4/69/119/25; there is
no legitimate rule replacing passage/extras floors by18-d and13-d. Counts
can split, merge or acquire accidental windows, so no exact floor-count loss
can be inferred from d alone. All six floors must be detected and recounted
on the actual synthetic ciphertext. Boundary lengths24..24+d-1 and repeat
deficits are exercised by the serialized passage control before the pilot.

## 490 position-moment route with the delayed clock

Let H(i,j)=Pr(D(i)=E(j)), H0=I, and U_a=S T_a. With order0 probabilities pi:

    C(H)=sum_a pi_a H[U_a,U_a]
    B(H)=(M H M^T-sum_a pi_a^2 H[U_a,U_a])/(1-sum pi_a^2)
    M(i,j)=sum_a pi_a 1[U_a(i)=j].

R_C(H)=sum pi_a H(r_a,r_a); R_B uses unequal pi_a pi_b with the same
pi_a^2 diagonal subtraction. For lag t set n=max(0,t-d). Only n input
updates have committed: a common initial S^d cancels from equality.
With p_k=P(K=k), D_n=B^n(I) and

    J_n=sum_(k<=n) p_k C^(n-k)(B^k(I)),
    o_t=R_C(J_n)+P(n<K<=t) R_C(D_n)+P(K>t) R_B(D_n).

This is a finite exact expectation evaluated in Float64. The implementation
checks it against a separately organized fixed-K sum and exact rational toy
enumeration. NATURAL_K supplies each book's histogram, pi its normalized
order0 frequencies; books are equally weighted within language, languages
equally weighted. This is an absorbed episode surrogate, not TB3 prose and
not first-return hazard. S2 forecast=36 sum_(t=1..32)o_t.

## Retained construction and a qualified early-zero theorem

N83 has rails E={0,2,..80}, O={1,3,..81}, spare82; S(i)=i+1 mod83.
T_a swaps addresses a and a+1 mod41 on both rails. WB reads2a.
PIPE keeps d pending letters q and reads2((a+sum(q_j+1)) mod41), blanks
contributing0; both commit the oldest letter after emission. All readers
are even. Every U_old, including the blank S, sends every even rail site
to an odd site. Adjacent outputs therefore differ for EVERY old/current/
next letter and queue. There is no reader repair, last-output guard,
changed dose, optimized key, or noninvertible letter code.

For an isolated K=1 fork a!=b, the PIPE queue sums differ by a-b mod41 for
lags1..d. As 0<=a,b<A<=30, this is nonzero. Decks are still equal, current
letters are equal, and the read sites differ. Thus PIPE has exactly zero
returns for lags1..d under that stated condition. Multiple unequal inputs
can cancel the queue sum; no early-zero claim is made for K>1 or later forks.
After d common letters both queue and reader synchronize, and the state
covariance proof above applies. WB1/WB4 are delayed single-deck hosts;
PIPE2/4/6 are Context hosts because the live queue controls the reader.

All action and queue parameters are public. Only the output-label lookup D
is formally keyed, with log2(83!)=413.8993006704 mechanical tuple bits, zero
deduced bits and zero additional secret action/queue bits. The experimental
32-bit label sampler does not uniformly cover83! formal keys. Equality-based
scores are invariant under D, so label draws do not explore mechanism keys.
