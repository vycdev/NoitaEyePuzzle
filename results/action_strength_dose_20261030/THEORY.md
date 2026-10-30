# Action-strength dose: predictions frozen before groups

Pull convention: emit D(r) then D <- D U_a, U_a=S T_a. N83,
X={0,2,...,80}, Y=other42 sites, S=+1. For every k, T preserves X,Y,
so X intersect S(T(X)) is empty. Blank commits also obey this bank condition.
Therefore every reachable rail-reader transition has no double, for every
plaintext, key and queue; this is a theorem, not a sampled rate claim.

## Moved support and the return law (490 extended to a FIFO)

Fix unequal fork letters a,b at time0 and common iid letters c1,c2,... with
law pi independent of the key. V=U_a^-1 U_b=T_a^-1 T_b. Its moved set is
contained in supp(T_a) union supp(T_b), so s_k<=min(4k,83). Its exact size
is #{i:T_a(i)!=T_b(i)}. The selected prefixes have jX=round(20k/41),
jY=k-jX pairs. For independent uniformly sampled partial matchings on a
rail of size m with j pairs, a site is fixed by V iff both matchings fix it,
or both give it the same partner. Consequently

 E[s_k] = sum over (m,j)=(41,jX),(42,jY) of [4j-4j^2/(m-1)].

This expectation is over keys; nested pair orders correlate doses and are
independent across letters. The full41 action matches611 SND exactly.
The distribution of moved sites is not determined by their number.

Let w_d(i) be Pr(2*((c0+sum_{h=1}^d(ch+1)) mod41)=i), where all d+1
letters are independent with law pi. Let M_ij=sum_c pi_c 1{U_c(i)=j},
and v(i)=1{V(i)=i}. For the isolated fork, aligned returns are exactly zero
at lags1,...,d: the decks agree and the sum reader differs by nonzero a-b
mod41. At lag d+1 the fork action commits, the queues agree, and Delta=V.
At subsequent lags the committed common letters are independent of the
current d-letter reader window. Thus for EVERY k and ell>d,

 o_(ell,k,d) = w_d^T M^(ell-d-1) v.

For d0 this is490's law. It applies to uniform or specified nonuniform iid
pi, averaged over fork pairs if required; it is not a prose prediction.
Full-state recurrence Delta'=U_x^-1 Delta U_y with both queues retained
handles general dependent sources. The queue settles after d common inputs;
thereafter E=sigma D stays covariant under all common actions/readers.

504's conveyor condition asks whether transported reader demand stays in
supp(V) early and reaches Fix(V) later. Moved support alone does not ensure
this geometry. Late common return mass L greater than total early mass e
is sufficient for a rise; L>=1.5e is sufficient for a1.5 rise. Neither is
necessary. No all-word conveyor or monotonic dose theorem is asserted here.

## Direction and crossing predictions

At fixed d, increasing k is predicted to lower S2, occupancy1-4 and
occupancy5-8 on the frozen TB3 source, with possible local reversals.
The queue is predicted to reduce early occupancy preferentially; this does
not guarantee the late occupancy floor or five structural floors.
For iid transport IF mixing occurs, the limit is |Fix(V)|/83. A deliberately
crude stationary36-pair proxy is1152*(1-E[s_k]/83); it enters45-95 only at
k32 on the declared grid and drops below45 by41, identically for each d.
This is a proxy, not a numerical prose forecast: the prediction CANNOT SAY
the natural-source crossing k for d0,2,3. Both differing-letter identities
and their temporal dependence matter, and the queue changes finite-lag demand.
Wrong directional predictions are retained as results, not tuned.

## Controls expected before execution

Every rail action passes the robust bank condition, full packets have zero
doubles, nested prefixes agree exactly, full41 reproduces SND and G8
reproduces K0 ciphertext byte for byte on the authenticated611 fixture.
Independent inverse-location encoding and decoding agree for every tested
packet. After d common letters covariance is exact for k2,8,41/d0,2,3.
Both independent detectors agree on each family original and its protected
block null. Wrong rail allocation fails the rail-membership validator;
unshifted queue and update-before-emission fail independent codec agreement.
The real serialized finalizer/renderer covers every verdict, including a
zero-corner tie that must NOT be NULL_REACHES. Summaries are sealed before
placing the fixed published card thresholds in reports.
