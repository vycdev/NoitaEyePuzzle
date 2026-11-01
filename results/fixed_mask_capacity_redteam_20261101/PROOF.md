# Independent fixed public mask capacity proof — step846, take1042/844-U1

Written before opening any844 scientific implementation, detailed proof or output.
The disclosed task and published844 report are known. One author; no blindness or
different-human independence is claimed. Start2026-11-01T18:13:12Z; deadline21:13:12Z;
science cutoff20:43:12Z. This is a new replication, not repair under844's seal.

Let Q be a named finite set of N labels, F a fixed public subset, C=Q minus F,
M=|C|, and p a supplied member of C. A>=1 input letters are unrestricted. At
every reachable history with a next input, an encoder is deterministic, causal,
immediate (one label per letter), locally injective, and emits a member of C
different from the preceding label, including p at the first step. At that
history its A branches inject into C minus {previous}, of cardinality M-1.
Thus A<=M-1. Hidden state, history length and nonuniform branch choices do not
increase that codomain. The argument uses neither full-label coverage nor an
assumption about the distribution of source letters. A fixed positive stopping
length still has all A branches at each nonterminal live history.

Conversely supply any cyclic listing c[0],...,c[M-1] of C. If the current
coordinate is i, letter a in {0,...,A-1} advances by a+1 places and emits the
new label. When A<=M-1 these are distinct nonzero residues. Therefore outputs
are allowed, adjacent outputs differ, and every local map is injective. The
inverse finds the positive cyclic displacement d from the preceding label to
the received label; it accepts iff the label lies in C and 1<=d<=A, then returns
a=d-1. Stepwise induction gives the original source and the same states and
wire on re-encoding. Rejection is detection of some invalid wires, not unknown
error correction: for A>=2 two legal messages differing only in the last input
give legal wires differing in one label, so a substitution can change one to
the other. A1 at fixed length is a degenerate single-message domain.

For an arbitrary copied block b, write s_j=sum_{t<=j}(b_t+1) modulo M. Starting
at i or k gives coordinates i+s_j and k+s_j. Translation by k-i maps every
output of the first occurrence to the second. Extend this permutation to Q
by fixing F. Hence arbitrary position-pair equalities are both preserved and
reflected, including nonadjacent pairs, repeated/all-distinct inputs, singleton
and empty blocks. This is covariance, not literal equality under different
states. The same reset/rule gives identical shared openings. A legal renaming
transports Q,F,each entry of the order,p and every emitted label together.

M0 has no legal p: retain NO_RESET tags, no purported epsilon encoder. With
legal p, epsilon maps uniquely to epsilon and needs no transition; it gives
no positive capacity certificate. M1 can represent epsilon but no nonempty
operation for A>=1. A1 is feasible exactly when M>=2. Impossible A>M-1 tags
retain the pigeonhole certificate; no encoding is executed for them. A0 is
outside this source contract; a genuinely empty collection is a separate
administrative control, with zero rows, rather than a capacity claim.

For A>=2 and any chosen allowed target, at most one input at any history hits
that target. Choosing a different input indefinitely constructs an avoiding
source; no stochastic/passive conclusion follows. For A1 our cyclic encoder
visits every allowed label in M outputs; other legal rules can alternate two
labels and omit a third when M>=3, while M2 forces alternation. Finite stopping,
especially epsilon, does not ensure coverage. Nonempty F makes coverage of all
N labels impossible regardless of source. None of this identifies a source,
mask, key or grammar from observed Eye messages.

Costs must specify what was supplied. A prospectively fixed public F has no
selection entropy; a hidden size-f mask instead has binom(N,f) choices. A
supplied linear order has M! possible descriptions if instead selected secretly;
global output names N!, source names A!, and reset M are separate hypothetical
choice counts. They are not automatically additive key entropy: joint naming
gauges must first be specified. Our public increasing order and minC native
reset are conventions. State stores one of M coordinates, needing ceil(log2M)
bits (zero at M1); local capacity is log2(M-1) when positive. External start,
body length, reset and interpretation of source/output names are supplied
framing. Their prospective descriptions are not an in-band delimiter or a
free wire-only framing protocol. A changing mask requires a newly supplied
schedule, timing and state/cost proof; it is not part of this result.

Independent counts, two routes. For each N3,4,5, enumerate every F, every
A1..N-1, and every p in C, or one NO_RESET tag if C is empty. Feasible words
have lengths0..3. Grouping by M gives
sum_M binom(N,M)*M*sum_{A=1..M-1}(1+A+A^2+A^3).
Alternatively choose the reset first and then k other allowed labels:
N*sum_A sum_{k=A..N-1} binom(N-1,k)*(1+A+A^2+A^3).
These give81,512,2550, total3143. Tags count
(N-1)*(N*2^(N-1)+1):26,99,324, total449. Feasible tags also count
N*(N-1)*2^(N-2):12,48,160, total220; NO_RESET2+3+4=9.
Native ONLY N83,A27/30, identity order, reset minC: empty F and prefix
size N-A-1 are feasible, prefix size N-A impossible. Two copies of
(1+27+27^2)+(1+30+30^2)=3376 traces,6 tags,4 feasible. Thus6519 traces,
455 tags,224 feasible/222 impossible/9 NO_RESET,224 epsilon traces/catalogue.
There is no extra multiplier for entering states already enumerated as p.

This proof and the first-law code are sealed before reading the historical
input-recipe declaration. Full protocol, actual observer/report/parser/consumer,
faults and resource schedule will receive a second pre-outcome seal. No worker
has run at this point. Both native fixture contexts must survive every identity
fault; duplicate rows remain evidence, never silently deduplicated.
