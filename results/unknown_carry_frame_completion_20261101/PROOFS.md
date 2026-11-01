# Prospective theorem, step831 (13:49:38Z start, 2026-11-01)

PF has C=(N-1)(N-1)!, k=floor(log2 C), T=2^k retained admissible
lexicographic permutations, first relative coordinate nonzero. N83 has k413.
Supplied: N, ordered F complete frames, common physical coordinate naming, crop
start/length (hence phase and frame coverage), and optional outer coordinates.
Even an empty crop has the declared F frames; its positions remain distinct.
We count pairs (initial coordinate, ordered retained rank tuple), NOT distinct
visible crops, full wires, unnamed partitions, or a quotient of any of these.

Invert naming on each observed slot. For frame j and p,q in Z/N, let
A_j(p,q) be the number of retained permutations whose translated observed slots
match and whose final coordinate is q. This is precisely step828's local
restricted counter with entering p and final anchor q. Contradictory slots,
repeated coordinates, first relative zero, or minimum admissible rank>=T give
zero; the latter includes the minimum-rank certificate. Empty crops impose only
that endpoint, and are not assigned count one. Optional outer anchors restrict
p_0 and p_F; contradictory ranges give zero.

Let v_0(p)=1 if the initial anchor is absent or equals p, else 0. Recurrence
v_(j+1)(q)=sum_p v_j(p) A_j(p,q). Final count is sum of v_F over the allowed
final coordinates. Every (p_0,r_0,...,r_(F-1)) determines exactly one carry path
and contributes once. Conversely a carry path and a choice in each of its local
sets determines one such tuple. The products for distinct paths are disjoint.
Never multiply independent marginal counts. Free initial coordinates add their
counts; they need not give disjoint visible wires. For an empty crop the free
count is N*T^F, whereas one fixed initial and free final gives T^F.

A constructive witness chooses the smallest feasible initial p, then at each
frame the smallest local minimum rank among edges with a positive suffix count.
The corresponding q is unique for that permutation. Recursion constructs the
lexicographically smallest (initial,ranks) tuple on one consistent path. Zeros
carry all forward reachable sets and excluded final states; every absent edge
has the step828 local zero certificate (or immediate endpoint/crop conflict).
The certificate checker regenerates these edges and verifies the cut. A zero
is exact exhaustion of N-state DP, never a cap or heuristic non-discovery.

Global A uses forward count tables and a separate backward Boolean witness
pass. Global B uses memoized suffix counts and independent chronological witness
selection. They share only the explicit step828 local API/schema: A imports
model828, B imports oracle828. The tiny oracle instead enumerates literal
permutations, every retained rank tuple and every initial state, emits physical
wires, groups crops, and records anchor multiplicities. It calls neither local
counter nor either global DP. Shared recipes/serialization and one author are
not independent human review.

Complexity: let B=ceil(log2(N!+1)), H=F*B+ceil(log2 N)+1. Reading crop is O(L),
constructing frame constraints O(FN+L). At most F*N^2 distinct local requests;
cache key is (N,local start,physical-coordinate crop,p,q), with empty start
canonicalized to0. Each uncached call is charged, including failures/controls.
Step828 local A costs O(N^2 B^2) bit operations, B O(N^3 + N^2 B^2), factorials
included. Conservative total local cost O(F*N^4*B^2+F*N^5), DP O(F*N^2*H^2),
rank/unrank/re-encryption O(F*N^2*B^2+L). Space including cached witnesses is
O(F*N^3*(B+log N)+F*N*H); count output O(H), witness O(F*N log N+F*B),
zero reachable sets O(FN log N). All local certificates can additionally be
emitted in O(F*N^3*(B+log N)) bits. Full catalogue bytes are separately charged.
No N! or 2^413 native enumeration occurs.

Empty-frame translation covariance A(p,q)=m[(q-p) mod N], m[d]=A(0,d).
Compute N local endpoint multiplicities once, not N^2 per frame. Two identical
empty kernels reuse these N cache entries. A full observed frame has only its
literal last q: other endpoints are immediate conflicts. Thus the four N83
recipes require at most 83+2*83=249 local calls per catalogue (<2000).
Free empty two-frame count 83*T^2 is an independent closed identity, following
from exactly T choices at each frame. Fixed0/final1 is sum_d m[d]m[1-d].
Full-wire free-initial count is independently the sum over83 initial coordinates
of two full-permutation inversion-rank legality indicators. Repeated-slot
mutation is zero by physical inventory. These support the native claims without
native enumeration. A failed native arithmetic check yields
TINY_COMPLETE_NATIVE_UNVALIDATED, never an unqualified completion claim.

Exact prospective group counts: N3 retained codebook is all4 admissible
permutations. For two frames, length0..6 groups are7,18,30,36,48,48,24:
within-frame ordered distinct slots and cross-boundary first!=previous give
these products (e.g. length4:12+24+12). Total211. For three frames lengths
0,1,2,3,9 give10,27,48,66,96, total247 (full wires6*4^2).
N4 two frames lengths0,1,2 give9,32,84, total125: every ordered distinct
pair occurs in these cropped positions under some retained tuple. For fixed
p a single-frame prefix pair can always be extended except perhaps the last
first=3 branches, and union over p supplies every pair; suffix/interior follow
by inspecting the two excluded final admissible ranks. No names are quotiented.
Each group has independently optional initial/final anchors:16,16,25 queries.
Thus3376+3952+3125=10453 per catalogue; four global catalogues41812<=59092.
The oracle executes48+192+1024=1264 rank-tuple/initial emissions/catalogue;
N3 full permutations6 and N4 full permutations24 are scanned per shape, total36.

Inclusive physical-query upper bound BEFORE builds: four catalogues each charge
10453 global queries +10453 oracle count lookups +8 fixture global queries
+1191 local tiny cache entries +128 possible fixture local entries +249 native
local entries +4 native global queries =22586; four=90344. The1191 bound is
9*31+16*57, where31/57 count all injection crops through N3 length3 / N4 length2,
including empty starts (cache normalization only reduces this). Fixture bound
8*16 covers even uncached N4 endpoint matrices per recipe. Controls reserve
2000 physical queries, report-mutation rows reserve2000, native
independent checks reserve400 (83 indicators and identities per catalogue),
prechecks reserve100: total94844<100000. Cache hits are counted as operations,
not new local counter invocations; explicit keys and coverage are emitted.
Rank tuples, permutation scans, witness arithmetic, bytes and CPU are separately
reported, not silently relabelled as queries. An exceeded exact precheck stops
INPUT_OR_BUDGET_LIMITED before scientific outcomes, never shrinks the domain.

No probability follows from counts without a motivated source/key prior.
Naming, phase, frame coverage, reset, source provenance and copied-frame
obligations remain supplied/charged. No arbitrary copied-bit transport,
Eye-family inference, actual bits or recovery-gate credit follows. Preserve822
PILOT_TOO_SLOW,826 BROAD and828's corrected37887 accounting.
