# Strong independent streams: proof and exact access boundary

Written before experiments, 2026-11-01, step847. Synthetic mathematics only.

For i in {0,1}, let Sigma_i have A_i>=1 letters, every finite word being legal.
A deterministic transducer has a reset, a state determined solely by its own
local input history h, and an immediate output f_i(h,a) in one common N-label
alphabet. For each reachable h, a -> f_i(h,a) is injective. Its next state also
depends solely on (h,a). No other stream, global predecessor, clock, arrival
time, schedule or interleaving is an argument, including through hidden reset
selection. Every pair of finite local histories is jointly preparable, and
every finite interleaving of the two streams is legal, including arbitrary
same-stream runs. Require distinct adjacent emitted labels for every word pair
and legal schedule. This is the STRONG interface, stronger than the statement
that two resulting subsequences happen to admit independent inverses.

**Disjointness theorem.** Write R_i={f_i(h,a): h reachable, a in Sigma_i}.
If z belongs to both ranges, choose witnessing h_0,a_0,h_1,a_1. Prepare both
histories together (product reachability). Schedule 0:a_0 immediately followed
by 1:a_1 (arbitrary switching). The first operation leaves the other stream's
local history and output rule unchanged (schedule blindness and own-state
updates). Both outputs are z, contradicting the no-double requirement. Thus
R_0 and R_1 are disjoint. The preparation itself cannot evade the proof: if it
already produced a double, the universal premise has already failed.

**Local price.** Choose any one first operation of stream i, with output z.
At its resulting reachable history, a further same-stream operation is legal
for every a. Its A_i distinct possible labels must all differ from z. All are
in R_i, and z is also in R_i. Therefore |R_i|>=A_i+1, hence
N>=A_0+A_1+2. Arbitrary nonempty operation and local injectivity are used here;
a stream restricted to one operation would not support this argument. No
finite-state, stationary or uniform-occupancy assumption is needed.

**Sharp constructive witness.** Choose disjoint ordered palettes C_i of size
M_i>=A_i+1. Local coordinate r_i starts at a supplied reset. On letter
a in {0,...,A_i-1}, update r_i <- (r_i+1+a) mod M_i and emit C_i[r_i].
There are A_i distinct next coordinates; none is the previous coordinate since
1<=1+a<=A_i<M_i. Two consecutive global events in different streams use
disjoint palettes. Two consecutive events in the same stream are consecutive
local events, so cannot repeat. This proves the global property under every
schedule. Taking M_i=A_i+1 attains the bound exactly.

Given only the supplied local reset, palette and emitted local subsequence,
invert each coordinate j by a=(j-r_i-1) mod M_i, accepting only a<A_i, then set
r_i=j. A foreign-palette label or unused increment is a semantic rejection,
never an exception or a reason to drop that event. Re-encryption is exact for
accepted words. The schedule is needed to assign global events to the supplied
stream, although disjoint *known* palettes also reveal this assignment directly.

**External predecessor.** A predecessor is framing, not an extra emitted event.
With reset coordinates (0,0), choose predecessor C_0[0]. If the first stream
is 0 its first output differs from that predecessor; if it is 1 disjointness
suffices. Empty schedules have no first comparison; a one-stream schedule is
covered whichever stream it uses. More generally use C_0[r_0] at an entering
state. Keeping predecessor fixed while changing its relevant reset can break
the first comparison; whole-rule relabelling transports it too.

**Copied labelled blocks.** A block specifies the voice at EACH event and each
voice's within-stream input sequence. From entering states r and s, its two
output words differ by the bijection T(C_i[j])=C_i[j+s_i-r_i mod M_i]. Induction
on local events proves this, since addition commutes with each local increment.
Consequently every pair of positions has the same equality/inequality in both
copies (equality-partition covariance). A different schedule is not the same
labelled block, even if the two local input lists are unchanged. One can still
match individual (voice,local-index) occurrences under different schedules,
but that is not a claim about the global position-indexed equality partition.

**Latency and source arrivals.** An emitted symbol is decoded at its own global
event, with zero additional output events of decoding delay. Between successive
opportunities to advance one stream, an arbitrary schedule can contain K events
of the other for every K, or starve it forever. Thus there is no finite uniform
bound in global output events on service/inter-emission delay under arbitrary
interleavings. A supplied schedule discloses the delay; it does not bound it.
Waiting in physical time for a source letter to arrive is a separate issue and
is not inferred from an event schedule. For the prospectively fixed repeated
period (01)^41 followed by 1, length83, voice0 events are at 1,3,...,81 and then
84: maximum event-index difference3 (two intervening events). Voice1 events
are at 2,4,...,82,83,85,...: maximum difference2 (one intervening event). These
are cyclic-period service bounds, not an assumed alternation. A finite body
has no guarantee of a future event after its end.

**Costs and nonclaims.** At N83 the fixed 41/42 palettes allow each local A=27
or30, with unused choices at each step. They do not establish full occupancy or
flatness. Known naming, palettes, resets and source names are supplied inputs,
not recovered bits. If selected, their descriptions must be paid once: e.g.
arbitrary output naming log2(N!), source naming log2(A_0! A_1!), labelled
palette selection log2(binomial(N,M_0)) when it partitions N labels, and resets
log2(M_0 M_1). These parametrizations can overlap; do not double-count a naming
gauge. A length-L supplied arbitrary binary schedule costs up to L literal bits
(or log2 binomial(L,n_0) with counts supplied), plus its length/framing. A fixed
periodic schedule has zero FITTED selection bits but still requires the rule,
phase, timing convention and body boundary. Free naming/schedule is a reporting
fault. Fixed palette voice leakage is exactly the already-proved fixed-route
class projection of step698 (including41/42); no new statistic is credited.

Strict alternation evades the local Ai+1 proof: identical one-label local
encoders on disjoint singleton palettes, A_i=1, alternate with no global
doubles using N=2. They fail on legal same-stream runs of the STRONG interface.
For overlapping ranges without the universal guarantee, the two legal local
toggle encoders C_0=C_1=[0,1], A_i=1, reset0 each emit1 on their first input0.
Their independently chosen empty histories followed by schedule01 give11.
This is a witness for necessity of disjointness under the stated premises,
not an exclusion of every overlapping or coordinated family.

Independent immediate subsequence inversion alone does not assert a
schedule-blind encoder. For example each of two unary streams can output a
global toggle of the previous wire label; each subsequence trivially recovers
its unary input, and global no-doubles holds on N=2, but emission uses global
feedback and cannot obey the strong bound. Larger nontrivial coordinated
encoders, restricted schedules, constrained sources and non-immediate/buffered
interfaces remain outside the theorem. No Eye fit, source likelihood, passive
identifiability, family exclusion, recovered bits or owner-gate claim follows.
