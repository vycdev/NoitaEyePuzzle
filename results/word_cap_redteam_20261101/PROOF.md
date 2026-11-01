# Independent proof written before producer code inspection

Let Q be reachable states, W a fixed unit set of cardinality A, C a label set
of cardinality N, e:Q x W -> C the deterministic emission and t:Q x W -> Q
the transition. Assume Q and W are nonempty, every w is legal in every q,
e(q,.) is injective, and every finite input from the reset has no adjacent
equal emitted labels. Choose a reachable q and w, put c=e(q,w), q'=t(q,w).
For every v in W, universal support makes the next input v legal, so
e(q',v) != c. Hence an injection W -> C\{c} exists and A<=N-1. It is enough
to require these conditions at reachable post-emission states. Empty/no-step
machines do not establish the cap.

Sharpness: states p in C, units 0..N-2, e(p,j) the jth element of sorted
C\{p}, and t(p,j)=e(p,j). This is deterministic, injective, universally
supported and never repeats a label. It has A=N-1.

Without injectivity, any A units may all emit (p+1) mod N and transition to
that label. Without universal support, N nominal units labelled C may emit
their own names, with only W(p)=C\{p} legal after p. The nominal union has
size N; each conditional support has size N-1. Grammar restrictions therefore
do not establish a global vocabulary cap. Variable-length emission or side
information also changes the premises.

For a permutation S, |S(R)|=|R|=A. If R and S(R) are disjoint then 2A<=N.
This is a frame-specific independent-bank condition, not a consequence of
the first theorem for all machines. For the N-cycle, independent A-subsets
number N/(N-A) * binomial(N-A,A) when 2A<=N (including A=0), else zero.

For closed F with |F|=A+1 and R=F\{h}, a permutation U_r of F satisfies
r notin U_r(R) iff U_r(h)=r. A pull action d'(x)=d(U_r(x)) after emitting
c=d(r) then gives d'(h)=c. The other A cards are all readable, so every
no-double continuation over these F cards is admitted and uniquely decoded.
At reset d(h) cannot be the first label. The one-symbol sequence [d(h)] is
already a counterexample to an unconditioned universal claim. No claim about
labels outside F follows. This concerns legal keys, not the illegal H82 law.

If U=S o T and U(h)=r, then T(h)=S^-1(r). At a reader r=S(h), T(h)=h.
A mandatory transposition containing h cannot do this: (h,h) is not a
transposition. Under a moving-hole cycle S this reader necessarily occurs.
CIH789, a NEW theoretical law, chooses T=id for S^-1(r)=h and otherwise
T=(h,S^-1(r)). This certifies U(h)=r but changes the mandatory-swap law;
no cipher cohort or word-source identifiability claim is authorized here.
