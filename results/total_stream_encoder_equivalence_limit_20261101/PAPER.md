# Total immediate stream encoders: the boundary of equality certification

Step853 / new1055 / refined unstarted1051 / 845-N4. Start2026-11-01T20:02:58Z.
This is an elementary effective reduction, with no novelty claim for undecidability.

Let A>=2 and N>A. The source alphabet is {0,...,A-1}, wire labels are
Z/NZ, and p resets to0. A machine description is a finite deterministic table
delta:Q x {0,1} -> {0,1} x {L,R} x (Q union {H}), with a designated
initial control in Q union {H}. Its two-sided tape is initially all0, head0.
H is not an instruction: it sets a permanent halt latch. Initial control H
means the latch is already true at reset. Both entries of every state are
part of the finite description, including unreachable entries.

On EACH source event, if the latch is false execute exactly one table
transition: read, write, move one cell, enter the next control, and set the
latch if the new control is H. If the latch is true do no machine work.
Now set b=a if the latch is false, and b=swap01(a) if true (extras fixed).
Emit c=(p+1+b) mod N and THEN update p=c. The transition which enters H
therefore already changes that event's source substitution. Termination of
the source body requires no extra machine transition or terminal emission.
Epsilon emits epsilon and leaves exactly the full reset state.

Compare E_M with the FIXED identity-source carrier C, c=p+1+a mod N,
with the same reset, framing, alphabet and labels. This baseline does not
simulate M. The supplied inverse advances its own blank-reset copy of M once
per received label, computes b=(c-p-1) mod N, rejects b>=A as outside the
valid image, and recovers a by the same identity or swap01 permutation.
It then sets p=c. On every valid received word this is immediate and total.
Machine evolution is source-independent, so forward and inverse have the
same tape/head/control/latch before each substitution. Induction proves
unique source recovery, exact state replay and re-encryption, also at epsilon
and on the halting event. Neither procedure waits for M to halt.

At EVERY finite stopping point the output length equals source length.
The modular increment is in1..A, strictly below N: c differs from entering p,
so all consecutive labels differ (also the first label differs from reset0).
This proves universal no-doubles, not a sampled frequency assertion.
The program and inverse are effectively finitely described by M,A,N and these
fixed routines. Each event takes at most one abstract tape transition plus
fixed carrier arithmetic. Persistent tape/head/control/latch/p are all paid
state; visited tape can grow without bound. Unit-cost tape access and modular
arithmetic are ABSTRACT operations, not an OS scheduling, bounded RAM,
constant-bit-cost or real-time latency theorem. Naming the transition routine
does not make its persistent tape finite or free.

If M never halts, all substitutions are identity and E_M(x)=C(x) for every
finite source x. If M first enters H on transition t>=1, x=0^t separates:
first t-1 labels agree and at event t the increment is2 rather than1, so the
labels differ modulo N. If initially halted, x=0 separates at event1.
Thus E_M=C as ENTIRE reset source-to-wire functions iff M never halts.
This is a statement about functions, not equality of descriptions or tapes.

Suppose a total equality decider existed on this promised class, even taking
the supplied inverse with the encoder. Effectively map any blank-tape binary
finite-table machine M to (E_M,C,their inverses); the decider's NO answer
decides halting and YES decides nonhalting. Blank-tape halting for this model
is undecidable: a finite input can be hardwired into a finite initialization
routine; ordinary finite-alphabet tape symbols/control can be coded by fixed
binary blocks with finite-control scans, including stationary moves replaced
by a right/left pair. A universal machine can interpret such descriptions;
a purported halting decider yields the usual diagonal program that loops
exactly when that decider says its own encoded program halts. Hence no such
total decider exists. This effective reduction is the proof; no finite trace
is offered as a proof of general nonhalting.

Inequality is semidecidable here by enumerating finite sources; equality is
not generally finitely certifiable by an ever-longer no-difference prefix.
A known finite horizon is decidable by exhaustive simulation. Explicitly
finite complete-state transducers still admit finite product reachability
certificates (including step850). Checking a supplied finite certificate is
unaffected. This proves no security, practical search hardness, exclusion of
finite83-card laws, Eye fit, language likelihood or recovery proposal.

## Finite demonstration, proved before outcomes

The64one-state tables are all six binary choices w0,d0,h0,w1,d1,h1,
where w in{0,1}, d in{L,R}, and h chooses same state or H. Retain both entries.
If h0=H (32tables), transition1 halts. Otherwise the blank0 instruction
repeats forever: it moves always in direction d0 into a fresh blank cell,
leaving writes strictly behind it. It never reads1 and never reaches the
other instruction, regardless of that instruction. Exactly32nonhalt.
This is an independent induction on head position, not a wire-equality test.

Four literal additional tables, each entry written as (write,move,next):

* H2: q0:0->(0,R,q1),1->(0,R,q1); q1:0->(0,R,H),1->(0,R,H).
* H4: q0:0/1->(0,R,q1); q1:0/1->(0,R,q2);
  q2:0/1->(0,R,q3); q3:0/1->(0,R,H).
* PERIOD2: q0:0/1->(0,R,q1); q1:0/1->(0,L,q0).
* DRIFT2: q0:0/1->(1,R,q1); q1:0/1->(1,R,q0).

All reset at q0. H2/H4 first halt at2/4 by their control chains. PERIOD2
returns after two steps to the identical all-zero tape/head0/q0; DRIFT2
alternates controls, writes1behind it and moves right onto fresh zeros
forever. Both are nonhalting by these independent invariants.

Tiny A2,N3 uses all15binary words of length0..3, epsilon first, shortlex.
64*15=960rows plus4*15=60rows. Four fixtures at each of A27,A30,N83
use ONLY epsilon,0,1,2,100,012210:48rows. Total1068base rows.
No added witness, native table search, full83occupancy or natural text.
Native H4 first diverges at event4 of012210 (source symbol2 there is fixed!):
CORRECTION BEFORE OUTCOMES: 012210 has event4=2, so first *observable*
divergence is event5=1. Event4 latch timing is still observed in full states.
To retain the exact mandated words AND a wire divergence at event4, the
lawful timing control uses the literally declared word0000 at A2,N3,H4.
It is a control outside the1068row base, with both carriers/inverses/replays
and full accounting. No base-domain alteration or postpilot rescue is allowed.

Source/label renaming transports reset, tables, blank/head/control/latch,p,
input and arithmetic by conjugacy. Common source prefixes from identical
FULL entering state give literal wire prefixes by determinism. Copying a
paragraph with only p known does not. Length/framing/reset are external,
source/label/state names and the finite table are supplied, not inferred.
Unbounded tape is paid storage. No free memory, flatness, arbitrary copy
transport or mod101 conclusion is licensed.

Follow-ups ranked, all unstarted: (1) a concrete finite-model consumer needing
this boundary, otherwise rest; (2) bounded-work-tape equality certificate;
(3) explicitly supplied finite observable quotient verification;
(4) source-restricted equality with a finite interface;
(5) terminal-output variants with paid framing;
(6) bit-cost accounting for a specified concrete implementation.
No infinite-program census, busy-beaver computation or solver is proposed.
