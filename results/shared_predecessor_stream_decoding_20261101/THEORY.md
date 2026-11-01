# Shared predecessor, static independent inverses

Written before any scientific execution. Conservative start 2026-11-01T19:04:45Z;
three-hour deadline 22:04:45Z; science cutoff 21:34:45Z. One author, known
mathematical/historical outcomes, no human independence or blinding.

## Exact interface and sharp price

Let Q={0,...,N-1}, N>=1, and let voice i have Ai>=1 unrestricted letters.
For EACH voice separately, the fixed nonempty, pairwise disjoint bins Ci,a
partition Q. The two voices' partitions need not be disjoint from one another.
Di(c)=a iff c is in Ci,a is a static, supplied inverse. On each labelled event
(i,a), the encoder receives the actual global predecessor p in Q and immediately
emits Ei(a,p) in Ci,a minus {p}. It then stores THAT ACTUAL emitted label as p.
Require a legal choice for EVERY p in Q and EVERY letter, not just reachable
predecessors. No output event is inserted or dropped. The decoder receives its
own subsequence, voice and key, but receives neither p nor the other outputs.

Necessity: for any singleton bin {c}, predecessor p=c leaves no choice. Thus
every bin must have at least two labels. Summing within either voice gives
N>=2Ai, hence N>=2max(A0,A1). Conversely, any two such partitions admit a
selector: choose a non-p member of the requested bin. In particular the residue
bins below have size floor(N/Ai) or ceil(N/Ai), at least two exactly when
N>=2Ai. This proves sufficiency and sharpness WITHIN THIS INTERFACE.

Ai=1 is allowed: its sole bin is Q, and N>=2 suffices. N=1 with any positive
alphabet is impossible; N=0, Ai=0, Ai>N, nonpartitions and singleton bins are
invalid parameters, not successful empty experiments. Epsilon has an empty
output, two empty inverses and no adjacent output pairs, but does not make an
otherwise impossible universal interface feasible. A finite legal body can stop
after any event. No infinite continuation or service guarantee is required.

This is not a lower bound for arbitrary coordinated encoders, not a proof of
minimal feedback bits, and not dominance over step847 at unequal alphabets.
For A0=A1=2, N4 shares the ENTIRE output palette and beats the strong own-history
bound N6, while each static inverse has two letters. At (2,3), both prices are6;
for sufficiently unequal alphabets this static-bin price can be larger.

## Fixed selector, inversion, replay and coverage

Ci,a={a+kAi: k>=0, a+kAi<N}, in increasing order. If p is in this bin, emit
its cyclic successor; otherwise emit a (the bin minimum). All bins have size>=2,
so the output differs from p. Updating p to the actual output proves by induction
no predecessor-first or adjacent double under every finite source/schedule.
There is one output per source letter. Each voice independently applies c mod Ai
to every own output, immediately, with zero additional-event decoding delay.
Given those two decoded lists and the supplied schedule, consume the next entry
of the indicated list and run the encoder from supplied p. Induction recovers
the exact merged wire and state; exact list lengths and schedule exhaustion are
part of the contract. A voice may starve arbitrarily; this is no service bound.

Repeat any requested letter m+1 times, m=|Ci,a|. From outside the bin the first
output is its minimum followed by a full cycle; from inside it a full cycle
starts at the successor. Thus every member is visited from EVERY predecessor.
Concatenating these repetitions for a=0,...,Ai-1 visits all N labels, for either
voice alone, without choosing source after outcomes. Reachability/occupancy is
not frequency flatness: an arbitrary source may request one letter forever.

## Copies, interventions and historical scope

A shared full reset and identical labelled source prefixes give literal output
prefixes, by deterministic induction. A general entering-state output bijection
is NOT promised. Exact counterexample N4,A0=A1=2, voice0 source [0,1,0]:
entering p0 gives [2,1,0], entering p2 gives [0,1,0]. The former has three
distinct labels and the latter repeats its first label. No bijection transports
one position-indexed block to the other. This selector is not repaired here.

Other-voice source intervention at N4, reset0: labelled sources
[(0,0),(1,0),(0,0)] and [(0,0),(1,1),(0,0)] emit [2,0,2] and [2,1,0].
Voice0 has the identical own input history [0,0], yet its last output changes.
This violates step847's own-history-only encoder premise, not its theorem.
The matched feedback intervention instead keeps source, schedule, reset and bins
identical and uses each voice's own last output as selector feedback. For the
first source it emits [2,2,0], including a double. This is an intervention, not
a passive-family or natural-source null. Empty/unchanged companions are retained.

Even for ONE voice the selector is not a fixed per-letter occurrence cycle:
N4, input [0,1,0] emits [2,1,0], whereas [0,1,1,0] emits [2,1,3,0]; and inserting
an outside-bin event can restart a bin at its minimum. More directly N6,A2,
input [0,1,0] from p1 emits [0,1,0], repeating label0 on consecutive occurrences
of letter0, impossible for a fixed full cycle on its three-member bin. It does
not remember each pool's last emission: an outside event replaces the global
predecessor. In that same example the letter0 projected outputs repeat0, so
even per-pool recency1 fails. Narrow fixed-cycle and per-pool-recency exclusions
therefore cannot simply be imported. General stationary homophony is the parent
family, with a separate static map per supplied voice; fixed-route disjoint-voice
palette leakage is absent here, but no new Eye census or passive test is made.

Renaming labels by a bijection transports reset, bins, their ORDER, inverse and
the entire selector together. A transported minimum means the transported first
coordinate, not the numerically smallest renamed label. The wire is renamed
pointwise. This is covariance, not a null or fresh evidence.

## Paid contract

Access to the actual global p and its update is encoder-side coordination. A
literal p register has N states, representable in ceil(log2 N) bits, but this
does not establish a minimal feedback-information lower bound. Feedback transport
and initialization must be available before each emission. Voice, event order,
arbitrary schedule (up to L literal bits or a declared conditional code), reset,
length/stop and body boundaries are supplied framing, not free inferred data.
The subsequence decoder also needs its voice and static naming/bin description.
Unknown label permutations, bin partitions/orders and plaintext names require
descriptions; no key bits, likelihoods, family weights or recovery credit follow.
No natural flatness, mod101 behavior, copied-block covariance, hidden schedule
inference, or Eye explanation is established. Owner98%+proven-equivalence gate
is unchanged and unused.
