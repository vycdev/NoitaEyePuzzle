# Exact PF restricted completion (prospective, step828)

Definition copied from marathon44's PF definition, not any answer table: for
N>=3, lexicographically order permutations of 0,...,N-1 whose FIRST relative
coordinate is nonzero. C=(N-1)(N-1)!, k=floor(log2 C), T=2^k. Retain ranks
0<=r<T. Add supplied entering coordinate p modulo N, then apply supplied global
coordinate naming. Carry the actual final coordinate. At N83 k=413.

Normalize each literal crop slot by inverse naming and subtraction of p mod N.
Merge the optional final physical label into slot N-1. Malformed ranges, a
conflicting repeated slot, duplicate fixed coordinates, or fixed first value0
give exact zero. The crop start is supplied; no phase is fitted.

## Minimum rank: feasibility and one witness

Reserve all values fixed at future slots. Traverse left to right: obey a fixed
slot; at a free slot choose the smallest unused value not reserved in the
future, additionally excluding0 at slot0. If there is no such value, broad
completion is impossible. Otherwise this is the lexicographically smallest
completion m. Indeed each choice leaves exactly the fixed suffix plus a
bijection of all remaining free slots and values; the sole extra first-slot
restriction has already been enforced. Any completion's first different value
is larger. Consequently restricted feasibility is exactly rank(m)<T. On zero,
either a local conflict or m with rank(m)>=T is an exact certificate. This test
does NOT by itself supply the supported count. A witness is m, and an encoder
unrank/rank round trip followed by naming and addition reproduces every fixed
physical slot and anchor.

## Exact count without enumerating ranks or permutations

Let b be the admissible permutation of rank T-1. Every admitted permutation is
either b itself or has a unique first difference at i with a<b_i. Its prefix is
b[0:i]. For each i while that prefix can satisfy the constraints, let q_i count
values a<b_i that (1) are unused, (2) satisfy a fixed slot i if present, (3) do
not occupy a fixed future value, and (4) are nonzero if i=0. Let f_i be the
number of free slots strictly after i. Each such branch has exactly f_i!
completions, by a bijection between remaining free values and slots. Thus

    supported = sum_i q_i f_i! + 1{b satisfies every fixed slot}.

The branches are disjoint and exhaustive. An impossible equality prefix ends
the sum, not an unknown/cap. This applies also when T=C. The broad count is f!
if slot0 is fixed legally; otherwise it is (f-d)(f-1)!, where f is the total
number of free slots and d=1 if0 is among the free values, else0. If there is no
valid first choice it is zero. This distinguishes broad inventory support from
the actual PF codebook; a complete admissible permutation of rank T is broad
valid but has supported count zero whenever T<C.

## Independent native counter

In the FULL permutation lexicographic order, admissible ranks are shifted by
A=(N-1)!. An independent implementation uses exclusive bound Q=A+T. Each
prefix has a full-lex interval [base,base+(N-i)!). For each legal next value it
either excludes an interval starting at/above Q, counts its fixed-slot suffix
by a direct factorial when the interval ends at/below Q, or continues down the
unique interval straddling Q. The first value is explicitly constrained !=0.
At most one branch per depth recurses; no native permutation enumeration occurs.
Independent rank uses inversion counts in the full permutation order minus A;
independent unrank uses the full factoradic representation of r+A. Literal tiny
enumeration iterates ALL N! permutations, filters first!=0, and retains the
first T. It includes unused ranks and never calls either rank counter.

## Complexity including integers and output

Let B=ceil(log2(N!+1))=Theta(N log N). With naive arrays, minimum completion and
rank/unrank use O(N^2) word operations. The primary sum scans <=N candidates at
<=N depths: O(N^2) word operations plus O(N) multiplications of B-bit integers
by O(log N)-bit integers for factorials, O(N) B-bit additions and O(N) B-bit
products for q_i*f_i! (the latter multipliers have O(log N) bits). Rank/unrank
add O(N) divisions by precomputed factorials. Conservatively, with schoolbook
integer arithmetic ALL these operations cost O(N^2 B^2) bit operations. Storing
factorials costs O(NB) bits, plus O(N log N) for arrays and O(B) accumulator bits.
The independent interval implementation uses O(N^3) word operations because it
rechecks fixed suffixes per branch, O(N^2 B^2) conservative big-integer bit work,
and O(NB+N^2 log N) bits for its recursion/arrays. These are polynomial bounds,
not unit-cost claims about 413-bit ranks. JSON decimal count/rank size is O(B),
one physical witness costs O(N log N) bits. Listing all completions would cost
at least supported*N labels and is neither required nor performed. The counter
returns one integer, never a list of retained ranks.

## Several frames ONLY with supplied contexts

For F ordered intersected frames, each entering coordinate p_j and one common
naming are supplied. Before multiplying counts, merge physical names[p_(j+1)]
as an anchor into frame j, including frames with no observed endpoint. A
conflicting supplied anchor/crop is exact zero. Count each resulting constrained
frame. Their product is exact, because after these explicit carry equalities
the remaining choices are independent; combine their minimum witnesses and
verify every physical carry and boundary inequality. The final external anchor
is likewise merged. A mismatched naming or missing entering coordinate is an
input error. Product bit length can grow to FB and its multiplication cost is
charged separately (schoolbook O(F^2 B^2) is a safe sequential bound).
This theorem never invents missing entering states from independent edge
completions. Supplied phase/context/naming remain unknown-model costs.

All claims concern synthetic finite support. They imply no natural-source
probability, source equality from one all-distinct frame, Eye prediction, fitted
phase, recovered bit or recovery-gate credit. 413bits/83labels and external
framing stay charged; step822 PILOT_TOO_SLOW and step826 BROAD remain distinct.
