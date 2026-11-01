# Paper contracts before outcomes

## S1 — active cyclic-coordinate tomography

Let N be prime, 3<=A<N, steps d_a distinct in{1,...,N-1}, and rho a
bijection Z_N -> labels. Reset q=0; on a emit rho(q+d_a), then set q+=d_a.
Inverse: invert rho, difference adjacent q (using supplied rho(0) at reset),
look up unique d_a. No double is possible since d_a!=0. Common source prefixes
from the same reset copy literally. Arbitrary entering coordinates differ by a
translation conjugated by rho, so copied blocks have one fixed label map.
One label/letter, no delay; O(N+A) supplied storage. These are all-source
proofs, not distributions or Eye claims.

Active learning: query 0^(N-1) once, knowing reset label rho(0). Because d_0
is nonzero and N prime, sequence rho(j*d_0), j=0..N-1, is a full atlas.
Define h(rho(j*d_0))=j. Singleton query a at reset yields e_a=h(rho(d_a));
e_0=1. Hence e_a=d_a/d_0. Decode a by h(y_t)-h(y_(t-1))=e_a; reconstruct
y by the inverse atlas. This learns an equivalent normalized description,
not original absolute coordinates. Query source cost N-1+A-1, A resets and
supplied reset label; at most A active query bodies. Prime is necessary for
this particular all-nonzero-anchor guarantee; no composite-N result claimed.

Counterfeit SWAP: use identical rho/reset/steps; only at q=d_0 exchange d_1
and d_2. Every next-letter map is still injective, every increment nonzero,
and supplied inverse/replay still work. The anchor uses only source0 and all
singleton queries start q0, so the entire calibration transcript is identical.
At source01 the second output differs (d_1!=d_2); learned ADD inverse returns2
for that event. Thus calibration alone cannot certify additive model membership;
one specified challenge rejects this counterfeit. Matched intervention preserves
ALL supplied structures: exact sources/reset/length/key/naming and full
calibration including common prefixes. No longer isomorph-block premise is
used. It is an active falsification witness, not a natural-language null.

Literal domains: N5/A3,N83/A27,N83/A30; names rho(q)=q and
rho(q)=(q^3+7)modN (bijective because gcd(3,N-1)=1); both ADD/SWAP;
d_a=1+((11*a+3)mod(N-1)), distinct because gcd(11,N-1)=1.
Each configuration has A calibration rows: anchor 0^(N-1) and singletons1..A-1.
Tiny tests ALL ternary words length0..2 (13). Each native tests EXACTLY
[],[0],[1],[2],[A-1],[0,1],[0,2],[1,0],[0,1,2],[A-1,0,1],[0,0,1],[0,1,0,2].
Totals: 388 source rows,1168 source events,12 configurations,12 empty bodies.
No native search or claim about arbitrary83/A27/30 key/source populations.
Full M1: ADD constructor interchanges steps1/2 everywhere (SWAP unchanged).
Full M2: SWAP constructor applies its exchange at q0 instead of q=d0 (ADD
unchanged). Expected original law/source inverse and entire domain remain;
both have physical/source-law errors plus unaffected and empty rows.

## S2 — supplied prefix inversion does not imply local substring inversion

Let N>A>=2, A not divide N. State(s,p) resets(0,0), s in Z_A,p in Z_N.
DIFF: b=(a-s)modA; emit rho(p+1+b modN); set(s,p)=(a,p+1+b modN).
DIRECT: b=a, same carrier, s=a retained as harmless recorded state.
At each supplied state both are injections and all increments1..A are nonzero.
Physical inverse first obtains b=(p_new-p_old-1)modN, rejects b>=A;
DIFF recovers a=(b+s)modA then s=a, DIRECT recovers a=b.
Both supplied reset inverses and re-encryption work for EVERY finite source.
They have finite A*N states and rate1 with immediate output.

For ANY K choose h=ceil(N/(A-1)). Let u be h zero b-digits; let v be h
b-digits each<=A-1 summing N, greedily filling from the left. Convert b-digits
to source by cumulative sum moduloA. Append K further zero b-digits to each.
At equal time h the two physical coordinates are both h modN, but source
states are0 and r=N modA!=0. Throughout their next K events their wires are
identical, while plaintexts are constantly0 and r. Thus for ANY bounded left
and right wire window choose K larger than its diameter and take an interior
event: same clock, same known key, same visible wire window, different source.
No bounded two-sided output-only sliding-window source inverse exists across
all reset-generated finite bodies. Boundaries and arbitrarily long reset
prefix decoding are additional access, not part of that local inverse.

The all-window theorem uses arbitrarily large K; the native K=8 fixtures alone
prove only their literal collisions. A not divide N is used by this witness;
no obstruction asserted when A divides N. DIRECT recovers a from two adjacent
physical coordinates, so separates reset-prefix inversion from local inversion
without changing sources, names, resets, lengths, finite state or no-double law.
In DIRECT witness tails, the per-event increments are1 and1+r, so the whole
K-label tails cannot agree for K>=2. This is a constructive contrast, not a
statistical or natural-source likelihood. Common reset prefixes copy literally;
DIFF does not promise a fixed label map for all blocks at arbitrary entering
source states. Exact local plaintext constraints are therefore an unpaid solver
assumption for this finite-state family; carry A candidate source states instead.
No claim that this family is compatible with all known Eye copied passages.

Literal cells/names as S1, laws DIFF/DIRECT. Tiny ALL words length0..2 plus
u/v witness sources with K8; native ONLY [],[0],[1],[2],[A-1],[0,1],[1,0],
[0,1,2,2,1,0], plus u/v at K8. 140 rows,468 source events,12 empty bodies.
Full M1: DIFF physical b=(a+s)modA, DIRECT unchanged.
Full M2: DIRECT physical b=(a+1)modA, DIFF unchanged.
They preserve all rows/empty bodies and always nonzero carrier increments;
C must nevertheless detect actual law and source-inverse failures.
