# Bounded physical completion proof — step826 (before numerical work)

Start 2026-11-01T12:10:40Z. This is a changed-algorithm retry, not a repair of
step822, whose PILOT_TOO_SLOW / primary-only status remains binding. Synthetic
fragments only. The phase criterion and PF transport proof in step822 are retained
as mathematical premises, not as finite-validation results.

## Construction and independence

Let N>=3, 0<=s<N, and w have length L with labels 0..N-1. For L>0 place its
observations at slots s,...,s+L-1 of F=ceil((s+L)/N) frames. For L=0 use one
unconstrained frame. Allocate F physical N-slot arrays. Scan ALL observations,
recording each fixed slot and, independently for each frame, its first slot for
each assigned label in a direct label-indexed array (no hashing assumption).
Record every repeated fixed label (each later occurrence
against its first); do not fill any missing slot yet. Scan all L-1 adjacent
observed pairs too. Any repeated fixed label or observed double is an immediate
local impossibility certificate. Emit the earliest adjacent certificate if any,
otherwise the earliest repeated-label certificate. No successful prefix can
hide an inconsistent later frame: all fixed assignments have been examined
before the first placement of an unconstrained label.

If those scans pass, form each frame's sorted missing-label list and put it in
the empty slots in increasing slot order. This is a bijection between exactly
N-m empty slots and N-m missing labels, where m is the number of fixed slots.
It is a permutation agreeing with every observation, and is the lexicographically
least such permutation. No search, recursion, product or backtracking is used.
The observer performs this physical assignment construction; it does not invoke
the primary circular-cut/arc recognizer or read the primary catalogue.

Why are frame completions independent? At an internal boundary between TWO
intersected frames, the boundary is inside the contiguous observed interval.
Its left and right endpoints are observed. Therefore the two endpoint labels
are already fixed and were checked unequal. A missing slot occurs only in the
prefix of the first frame or suffix of the last (both can be in one frame).
Its assignment cannot change an internal boundary. Disconnected fragments
would invalidate this argument and are outside this theorem.

Build two external guard permutations from the identity. For the left guard,
if its last label equals the first completed-core label, interchange its last
two entries. For the right guard, if its first label equals the last completed
core label, interchange its first two entries. Both are permutations and their
joins to the core differ. A permutation has unequal first/last labels for N>=2,
so copies of either guard can extend indefinitely outward without doubles.
The one-frame case has no internal boundary to couple. The empty case uses
the identity core and these same guards, at every phase; the empty observed
slice imposes no constraint. N>=3 is the requested domain (the proof works at2).

This independently proves necessity and sufficiency of the physical oracle:
impossibility certificates contradict a permutation or no-double adjacency;
acceptance emits an actual completed chain and two guards checked slot by slot.
The validator checks inventory, original slice, phase, every boundary and guards.
The primary may use the consecutive-repeat cyclic-arc theorem and separately
construct its canonical certificate. Agreement of complete canonical bytes is
stronger than agreement of acceptance counts. Algorithmic independence is
claimed; separate human authorship is not.

## Runtime, space and instrumented bound

In a unit-cost RAM model with O(log(N+L)) bit indices, allocation, fixed scans,
missing-label scans, placement and guard construction cost O(L+FN+N) time and
O(FN+L+N) space, including an accepted witness. A rejection certificate is O(1)
words; the scan still costs O(L+FN). F*N <= L+2N for L>0 and equals N for L=0.
Hence each phase costs O(L+N) time/space including emitted witness. A serialized
witness costs O((L+N)log(N+1)) bits, plus indices. Across all N phases the
cost is O(N(L+N)) time, O(L+N) streaming workspace and O(N(L+N)) output words
if retained. Over a catalogue sum these bounds per word; JSON/report hashing,
physical checking and emission are additionally linear in emitted bytes apart
from the validator's O(N log N) frame inventory sorting. These are algorithmic
runtime bounds, not static case counts. No factorial term is hidden.

Instrumentation charges allocation slots, observation writes, adjacent checks,
label scans, slot scans, placements, core emission and guard entries. Each phase
must consume <= B=20*(L+FN+3N+F+1) charged loop operations. Every placement also
passes a preflight-complete assertion. Each inner loop is bounded by L, FN or N;
there is no dynamic candidate iterator. Non-loop constant interpreter work is
bounded by a fixed constant per charged operation; operations are explicit
algorithmic work units, not CPU instructions. The independent physical checker
and all serialization CPU are measured separately and fully charged.

For N83_TRIPLE_ONE_CUT, w=01010,s=81: F=2,FN=166. The second frame has fixed
slots0,1,2=0,1,0; sites2 and4 collide. Allocation332 + observations5 + adjacent4
=341 charged operations; zero missing-label placements, zero completions,
certificate sites[2,4], B=8460. The 81 free first-frame slots are never filled.
Any partial-prefix variant with an inconsistent later frame has the same
preflight-only bound 2FN+L+max(0,L-1), independent of the number of free prefix
slots. A wholly free first frame cannot be an intersected frame for a nonempty
contiguous fragment; the operational guard also rejects a requested fill before
preflight, including the historical hypothetical factorial-prefix path. A
prospective fault control exercises that guard without enumerating permutations.

## Transport and interpretation (unchanged mathematical scope)

For relative PF permutations P_r and entering p, frame j emits
p+t_(j-1)+P_rj, with t_0=0 and t_j=t_(j-1)+P_rj[N-1] modulo N. Induction
proves that identical ordered COMPLETE source rank frames transport by a single
translation between entering coordinates; fixed global naming conjugates it.
Symbol crops of those already identical aligned frames inherit the translation.
Any two single output frames are isomorphic, so this does not infer source
equality. The restricted rank codebook remains stricter than broad membership.

Legal ranks[0,0] and[0,1] have identical unaligned source bits[1,k+1), but their
first output frames agree and force identity naming while their second frames
differ. Thus their two-frame envelopes have no global relabelling, for every
N>=3 and explicitly N83/k413. External rank/bit framing and 413bits/83labels
are charged; there is no canonical output frame for an unaligned bit substring.

Symbolically, N83 lengths25..34 have at most one internal cut: multiplicity<=2,
all repeated spans share that cut, no doubles; reset0 requires all-distinct.
Lengths98..136 have one or two internal cuts83 apart, at most three intersected
frames, and one common phase satisfying every frame. Multiplicity<=3 alone
is insufficient. None of these statements inspects an Eye equality pattern.
No natural-source frequency, family power, recovered bits, unknown-key recovery
or gate credit follows. The98%-plus-equivalence recovery gate is unused.
