# Independent paper seal — step848/new1044/845-R1

Start 2026-11-01T19:04:46Z. Three-hour deadline22:04:46Z; scientific cutoff
21:34:46Z. Written using task, published845note, ledger/map and bootstrap only;
no845scientific source, detailed PROOFS or generated output has been opened.
Known published outcomes preclude blindness. This is algorithmic replication.

## S1

Let a range over0,...,A-1; A>=3,N>=2A+1. The entering state is (p,w),
w a finite binary word with newest bit at its head, initially empty, and p a
supplied coordinate, initially0. Define t(empty)=0, otherwise the head bit.
Output q=(p+1+a+A*t(w)) modN, then push a if a<2, remove the head if a=2
and nonempty, otherwise preserve w. The next previous coordinate is q.

The integer increment belongs to[1,2A], strictly inside[1,N-1]. Thus q!=p,
including the reset boundary, for every finite input and arbitrary stop, not
merely a pilot length. Given the entering stack, the unique recovered symbol
is ((q-p)modN)-1-A*t(w). It must be in[0,A-1]; otherwise reject the supplied
wire. Updating with that recovered symbol proves by induction exact supplied
inversion and re-encryption, including epsilon and empty pops.

For each m, all2^m binary push strings give distinct depth-m stacks. At least
2^m/N have the same p. Two different equal-depth stacks at equal p have a
first different bit at some depth from the top. Feed identical2symbols. Until
that depth their increments and coordinates coincide; when the unequal tops
are exposed, the next pop outputs differ by A moduloN, which is nonzero.
They are therefore distinguishable residual wire functions. The number of
such residuals is unbounded, so no finite-state deterministic transducer
realizes this source-to-wire function with supplied reset. This is not merely
an argument about different internal representations.

B1 overwrites its one-bit store on either push and empties it on pop. It has
at most3Nstates (empty/0/1 timesp) and the same injection/no-double proof.
The full stack and B1 agree on many inputs but not all; a nested push/pop
exposes the lost older bit. Copied source blocks imply copied wire blocks
only from identical full entering(p,w). Equalp alone, a common suffix, or a
copied paragraph without state alignment is insufficient. A reset reinstates
the entire state; no transmitted reset marker is supplied by this law.

## S2

State s starts0. At s0 fix all source symbols; at s1 exchange0and1, fixing
all others. Call this permutation pi_s and the transformed letter b.
GOOD updates s xor[a>=2]; BAD replaces s by[a=1]. Both update from originala.
For GOOD, the high-letter predicate is unchanged by pi_s. In a second
application the states therefore remain equal by induction, and the second
local permutation undoes the first. T_GOOD squared is identity on every finite
source, including epsilon. Local involutions alone do not suffice: BAD maps
100to110and110to101, so BAD is not reciprocal. This sufficient update-path
argument makes no necessity claim modulo equivalent internal states.

Both laws nevertheless have a correct separate streaming inverse: at current
s recover a=pi_s(b), then update from recovereda. BAD inverse updating fromb
is wrong. Carry transformedb as q=(p+1+b)modN; since1<=1+b<=A<N this has no
double and the unique b is((q-p)modN)-1. Source reciprocity T²=id is not a
wire involution: wire/source alphabets and the modular carrier differ.

## Costs and scope

Both charge one immediate output per source letter, known external body length,
reset and framing, supplied source names and output-coordinate names. Choosing
between two declared names costs1bit; arbitrary coordinate naming costs
log2(N!), source naming log2(A!). FULL needs unbounded storage proportional
to maximum depth; no constant-space or constant-bit-complexity claim follows
from a short program. B1 has bounded storage; S2 needs a state bit andp.
An entering stack must be supplied in full when not reset. Reversing names
conjugates outputs, reset and coordinate arithmetic; covariance is not a null.
These synthetic sources pay no natural-language likelihood, full83occupancy,
mod101behavior, arbitrary-copy transport, unknown-key inference or Eye fit.

## Independent physical algorithm plan (sealed before recipe access)

A represents FULL by immutable push nodes(bit,parent-index), with a current
node pointer; B reconstructs the entering top from each source prefix by a
backward scan balancing pops against pushes. B1 uses the latest event of type
push/pop. A supplied inverse uses a sentinel binary integer; B inverse derives
the entering top afresh from recovered prefixes. The separate consumer uses
top-first strings and candidate enumeration for supplied inverse, with its own
forward law. S2 A updates sequentially; B derives GOOD state from prefix parity
and BAD state from the preceding source symbol; C uses explicit state/output
tables. All physical wires, recovered sources, replay, second transforms and
final states are retained per row. The observer checks every row without
short-circuiting, then three full matched-pair summary passes are paid.

The report is a complete row Markdown encoding, parsed in its entirety before
a separate consumer recomputes physical expectations and all decisions. Schema
checks do not substitute for physical mutation sensitivity. A/B share recipes,
schema and renderer/parser; same author and known outcomes limit independence.
No845implementation will be used. After this paper Git seal only exact constant
source/name recipes in845PROTOCOL may be copied. General finite-transducer
classification,849and850are excluded and will not be inspected or awaited.
