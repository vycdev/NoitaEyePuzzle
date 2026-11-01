# State, phase and checkable partial certificates

## Exact native semantics and quantifiers

The scientific RNG is the INPUTS797-pinned core.cjs, SHA256
0dc92d14014a7af9fca18ddb41d4eef5f3030c155eea834ed1d31cc915173880.
It hashes the UTF8 bytes of JSON.stringify([271000000,...tags]) with SHA256
and reads bytes0..3 little-endian unsigned. The eight-swap tags are
['core8',trial]. A trial is a JavaScript JSON value; our hash controls use
only finite safe integers. Different trial strings need not produce distinct
states. There is no stated uniform-trial domain or hash balance theorem.

Let B=2^32,c=0x6D2B79F5=1831565813. A below(n) call first applies ToInt32
with s|=0, computes s+c as an exact binary64 integer (magnitude below2^33),
and |0 reduces moduloB, represented signed. All subsequent bitwise operands
are ToInt32; >>> shifts unsigned with the shift count modulo32. Math.imul
returns the signed low32 bits of the exact integer product. Thus, treating
every intermediate as its unsigned bit pattern, the exact output is

    s <- s+c modB
    t <- ((s xor (s>>15))*(s or1)) modB
    v <- (t + ((t xor(t>>7))*(t or61) modB)) modB
    z <- v xor t
    u <- z xor(z>>14).

The addition before the second xor is exact as a binary64 sum of signed
32-bit operands and is then reduced by the xor. Output is u>>>0.
below(n)=floor((u/B)*n), evaluated in that order in binary64. For n<=83
the product is exact; the branch uses below(1e9)/1e9<.015673386. Its exact
native word cutoff is h=67316681: cross iff u<h, with the two neighboring
actual JavaScript evaluations rechecked. It is not an exact decimal coin.

Restricted788 uses W=WF.concat(WN), preserving orbit/filter/prefix order.
x=W[below(|W|)]; choose the same/opposite ordered pool according to cross;
delete x preserving order, then y=ys[below(|ys|)]. Both disjoint pools must
have at least2 distinct legal sites. Each of8 swaps consumes exactly3 words,
even if it does not touch a distinguished card. T starts at identity each
attempt, but the RNG does not reset. Swaps exchange entries. U[p]=S[T[p]],
and letter a accepts iff T^-1(S^-1(read[a])) is outside the read bank.
Attempt increment is tested against100000 before generating the next tape:
there are exactly100000 possible24-word tapes, then failure without a draw.
Acceptance carries the state after the accepted tape to the next letter.

For any w with c odd, addition has periodB=2^w: kc=0 modB iff B divides k.
For native proposals d=24c=43957579512 modB=1007906552.
gcd(d,B)=8, not1; every proposal orbit has L=B/8=536870912 states, with
8 residue classes modulo8. Since d/8=3c is odd, j -> r+8*((3c*j) modL)
is a bijection from a phase circle j in Z/L into class r. One proposal
advances j by1. Accepted-letter starts stay in that same residue class.
Neither long period nor stride implies independent outputs/proposals.

For fixed frame/pools let A_a be the exact accepting proposal-start phases.
For C attempts the failure set is intersection_(k=0..C-1) (A_a^c-k).
First hit k has domain H_(a,k)=(A_a-k) intersect
intersection_(i<k)(A_a^c-i). Its transfer is j -> j+k+1 modL.
These domains are disjoint. Correlated letter success is the domain of the
composition of these partial maps, not a product of masses. The same j can
reach the same next phase from many initial states; original-input weights
must be retained. A uniform initial internal state assigns each(r,j) mass1/B.
A deterministic trial/hash prior instead pushes its own specified weights
through exactly this map. Neither prior's bound implies the other's bound.

## Certificate contract and complexity

Per class/letter provide canonical disjoint half-open intervals labeled A,
R or ?. Their union must be [0,L), without gaps/overlap/duplicates. A means
proved accepting (lower set), R proved rejecting (complement of upper set),
? is unmeasured. Inclusion obligations are A_lower subset A_exact subset
A_upper. The certificate includes frame, width, increment, stride, cap,
phase convention, whole-domain coverage, and a prefix interval tree whose
leaves partition each class. Invalid pools have no phase-set certificate.
Each leaf's constant label is certified by a sound overapproximation of the
24-word circuit and the physical tracked-card endpoints, or by independent
complete finite replay. A hash alone or a solver verdict is not a proof.

The implemented abstract word interpreter uses unsigned interval hulls.
Addition/product are reduced moduloB; if the integer image spans a modular
boundary use [0,B-1]. Xor/or use the common-prefix bit enclosure, shift uses
endpoint shifts. Correlations are discarded only to widen possible value
SETS, with no probability or iid substitution. Bucket-index intervals and
all possible ordered pairs give a physical endpoint superset after8 swaps.
All-outside proves A; all-inside proves R; mixed gives ?. Phase-to-state
affine modular hull is sound and may be very wide. A bounded split tree
therefore proves a useful result when large leaves classify, but can also
honestly certify only [0,1]. Splitting native leaves into individual state
tests is prohibited here. This method is not an opaque2^32-test proposal.

Given m phase intervals, first-hit certification requires only finding the
next non-R interval on the circle. On A, the map is j->j+1. Within an R run
ending at b, starts with b-j<C jump to b+1 if b is A, or become unknown if b
is ?. Starts with b-j>=C fail. An all-R class fails everywhere, even for a
cap longer than its orbit. A ? start is unknown. Thus a maximal rejection
run adds at most one cap boundary and handles wrapping without iterating C.
The implementation's simple next-event lookup costs at most m^2 comparisons
and O(m) emitted pieces. It certifies exact known transfers, leaves ambiguous
transfers unknown, and NEVER substitutes the first hit of lower/upper sets
as a monotone bound on multi-letter success (that substitution is unsound).

Composition retains intervals in the ORIGINAL input phase with current map
either j+offset or a constant. Intersect them with exact certified transfer
preimages, splitting modular wraps. Unknown is terminal; known failures are
terminal. Certified successes are a lower bound,1 minus certified failures
an upper bound; all other input weight stays unknown. For exact A/R labels
there is no unknown and the result is exact, including cap exhaustion.
For p current pieces and m next pieces the deliberately simple consumer
uses <=2pm intersections and emits <=2pm pieces per letter, plus canonical
merging. It is independent of cap magnitude. Cells, primitive abstract word
calls, interval comparisons and original-state coverage are explicitly counted.
Input size/cap growth and weak abstraction are real limits, not zero results.

## Reduced analogue, explicitly distinct

For w4..12 use B=2^w,c=5 and

    s <- s+5 modB
    t <- ((s xor(s>>max(1,w//2)))*(s or1)) modB
    z <- (t+((t xor(t>>max(1,w//3)))*(t or3))) modB xor t
    u <- z xor(z>>max(1,w//2)).

Use exact integer floor(u*n/B); branch below(100)/100<.20. The same list
order, physical8 swaps,24-call stride, first-hit cap and carried state apply.
All8 classes remain; L=2^(w-3); cap=min(5,L). This is an expressly different
source-free model and supplies no native success rate or entropy inference.
Its full-state literal physical replay is independent of the abstract/set
implementation. Reduced finite counts use exact integers and original-state
domain weights. Uniform native input has at most32 input bits, which are
neither added to frame entropy nor called recovered key entropy.
