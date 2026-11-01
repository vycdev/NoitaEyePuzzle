# Independent observable-erasure red-team — step815

Start 2026-11-01 09:47:25 UTC; hard awake deadline 12:47:25 UTC;
delivery reserve starts 12:17:25 UTC. Mac does not sleep; UTC elapsed is charged.
Stage limits: specification45min, controls/pilot30min, main55min. Finish early.
Owned paths: this directory, notes/OBSERVABLE_ERASURE_REDTEAM_20261101.md,
and lane1 documentary IDEAS/README/map/pending integration. No agents.
Published811 outcomes are known. This is independent implementation, NOT outcome blindness.
No816/817 dependency. No Eye input, private fixture or historical answer access.

## Quantified theorem and independent proof

Let M=(S,A,O,T,E) be a deterministic, synchronous, complete Mealy machine.
All finite words A* are legal at every state; S is finite. On a, emit E(s,a),
then enter T_a(s). Define F_s(epsilon)=epsilon and
F_s(av)=E(s,a) F_{T_a(s)}(v). Define s~t iff for EVERY v in A*, F_s(v)=F_t(v).
Taking v=a gives E(s,a)=E(t,a); taking every av and cancelling that equal
first output gives T_a(s)~T_a(t). Thus ~ is a transition congruence.
If each T_a is a bijection S->S, the induced map [s]->[T_a(s)] is well-defined
and surjective: choose a preimage of any representative of any target class.
The quotient is finite, so surjectivity implies injectivity. Every word induces
a composition of bijections. Therefore, for ALL s,t,w, T_w(s)~T_w(t) implies
s~t. This concerns all future words, not agreement through any fixed depth.
Equal physical states are sufficient for equivalence, never necessary.

For a designated reset, R={T_u(reset):u in A*} is forward closed. Restricting
an injective T_a to finite R is still injective R->R and hence onto. The same
proof applies on R. An arbitrary observed/sample subset need not be closed;
one cannot call a lost successor a merger or use unreachable states as evidence
about the reset transduction. We retain both full-state and reset-reachable rows.

If a finite complete bijective hidden realization has the SAME reset input/output
function on A*, histories u,v lift to reachable hidden states. Their residual
behaviors equal the target's residuals after u,v, including after any common w.
A reachable distinct-residual merger in the target would therefore violate the
hidden realization's quotient injectivity. No one-to-one physical-state projection
is assumed. Omitted hidden registers, delays or context must be included before
checking bijectivity; a bijective deck alone is insufficient.

Assumption challenges, kept separate:
* Finiteness: on S=integers, A={a}, T(n)=n+1, E(n,a)=1 iff n=0, the global
  transition is bijective, but states0,1 are distinct residuals and successors1,2
  are equivalent. The quotient is infinite. A finite quotient with a globally
  surjective action would still suffice; infinite ancilla is not automatically
  a counterexample to every stronger variant. Infinite reachable subsets need
  not be onto either.
* Complete common alphabet: grammar/state-dependent admissibility invalidates
  the fixed universal quotient argument. Grammar-relative equivalence is indexed
  by grammar state, not silently substituted for ~. We explicitly test epsilon.
* Timing: fixed emit-before-update is frozen; an implementation using emission
  from a successor must change the emitter consistently. Buffer/delay registers
  belong in S. Inconsistent timing is an implementation fault, not a theorem refutation.
* Reachability: full and reachable tables are both reported; no inaccessible
  witness certifies erasure from reset. Reachability uses every common input.
* Overwritten context: the joint transition, including context, must be bijective.
  An invertible deck plus a constant-assigned register fails this hypothesis.

## Complete frozen domain (identity labels only)

Named tables are generated exactly by the following finite specifications and
serialized before the outcome run. RL(m0,m1): states bottom followed by (a,j),
a=0,1 and 0<=j<m_a. Reset bottom. On a choose k=j+1 mod m_a when previous
letter=a, otherwise0; emit offset[a]+k and enter(a,k). PC: states every pair
of next phases (i,j), reset(0,0), emit offset[a]+phase[a] then increment only a.
Cells in order (2,2),(2,3),(3,2),(3,3). Inputs0,1; offset=(0,m0).

P and ER: all6 physical states(q,p), q=0..2,p=0..1, reset(0,0), inputs0..2.
Emit 2*(3*p+a)+int(a=0 and q=2). P then toggles p and applies q permutation
(1 2) for a=0,1 and (0 1) for a=2. ER toggles p and assigns q=0.
Full six-state and closed reset-reachable domains are separately audited.
Grammar ALT has states0,1,dead=2, start0, accepting{0,1};
delta(0,0)=1, delta(1,1)=0, all other entries go dead, dead loops.
It accepts precisely finite prefixes of0101..., INCLUDING epsilon. Universal
grammar has one accepting state looping on every input. Both grammar origins
are evaluated internally; reported relative pairs start at grammar0.

Stress: every2-state binary-input/binary-output table: each of4 transition
entries and each of4 emission entries independently takes0 or1. Exactly
2^4*2^4=256 machines, reset0, full-state pairs included even when unreachable.
Exactly(2!)^2*2^4=64 have permutation transitions.64 machines have only reset0
reachable (both transitions out of0 fixed0);192 have2 reachable states.
No larger catalogue. Stress is corroboration, not an enumeration proof.

Analytic domain:266 machines,573 physical state instances,505 reachable state
instances. Universal full ordered pairs=315+72+1024=1411; reachable=315+40+832
=1187. ALT adds72 full and40 reachable ordered pairs. Total reported rows2710.
Both diagonal and reverse-order pairs retained. Each has shortest lexicographic
distinguishing word or exact equivalence; and shortest nonempty merger word
or exact none (only initially inequivalent pairs can count as mergers).
Relative mergers use the remaining grammar language at the post-word state.
We also retain congruence/induced-map checks on the universal reachable quotient.

A2/N4: independently check reset histories00/10, distinguishing0, merging1;
bottom is minimized with all states. P/ER: histories00/02, universal probe00,
ALT all-length equality, empty word, forbidden00. Shortest reset histories
must reproduce every reachable state. Full supplied tables are finite recipes,
not inferred unknown keys.

## Independent routes, physical audit and causal references

A constructs tables from state-action loops and uses partition refinement for
universal residuals; product-language BFS certifies relative residuals. B builds
tables using separate state arithmetic and uses accepted pair-language BFS for
ALL residuals, with no calls to A's partition algorithm or primary outputs.
Both emit complete JSON objects, decisions and rendered Markdown. B runs in
newly empty storage and seals file hashes BEFORE comparison/opening primary.
A separate consumer reconstructs B expectations, parses the report, verifies
domain counts, all certificates (shortestness included), supplied-key round trips,
source/reset structure, and complete object equality. No capped row is exact.

Named all-state traces: all words lengths0..5, plus stress lengths0..3. Direct
run-length/occurrence-count and permutation arithmetic check tables independently.
Known-key decoders on all reset words lengths0..5 recover input and validate
phase/h. Stress tables need not be input-invertible and get no decoder claim.
RL/PC source bodies 01+f+0011+z for(f,z)=(00,0101),(11,1010),(01,0011),
shared reset/opening01, protected[4,8). Same source/key/reset in both arms;
block equality kernels must agree (four distinct symbols). P/ER same reset,
bodies h+0101+z for h=00,02 and z=01,00, opening0, protected[2,6): exact
block outputs agree.16 cross-arm comparisons,32 packets. Arbitrary output
renaming is not a discriminating null. Decode/re-encode every named packet.

## Prospective full-path controls and pilot

Exercise actual tables->reachability->residual/product->certificates->JSON->
decision->Markdown->parser->separate consumer before pilot. Each mutation keeps
its legal companion and is required to change/reject its intended local property.
Frozen recipes: (1) horizon0 equivalence substituted for universal residuals;
(2) unreachable ER q2 called reachable; (3) P phase register omitted by a q-only
observer equating states(0,0)/(0,1); (4) ER transition falsely flagged permutation; (5) quotient class
omitted; (6) emitter evaluated at successor; (7) ALT accepts forbidden00;
(8) empty grammar declared ALT (vacuity); (9) RL merger1 replaced by probe0;
(10) case missing; (11) capped status declared exact; (12) rendered count changed;
(13) rendered decision tampered; (14) protected block metadata shifted;
(15) source changed with old trace; (16) reset changed with old trace.
Legal positive companions: equivalent distinct physical states remain equivalent;
reachable redundant physical-state duplication preserves reset transduction and
is NO_CHANGE, never new erasure. Explicit input/state tables with unreachable
witness, delayed distinction and overwritten context are predeclared in code.
There are16 required isolated rejection recipes and2 NO_CHANGE companions.

Pilot traverses the EXACT266-machine/2710-pair domain through report/parser/
validator by both routes, plus two false equivalence/merger mutations in frozen
RL2,2 rows through the final report. Both must be rejected. Time cold launches,
all prior work, full main and empty rebuild, with factor2 and delivery allowance.
Budget gate: prior conservative charge +2*(pilot complete two-route CPU)+60CPU
delivery <600 and >=30min awake reserve. Empty B storage required in pilot too.
Failure stops full work as FAILED_CONTROL or INSTRUMENT_WEAK/PILOT_TOO_SLOW.
Repairs before pilot require failure preservation, code/protocol amendment and
new Git seal; failed production stops the scientific claim, never silently regrades.

## Runtime, order and delivery

Unchanged absolute results/marathon43_20261101/boot754.py, owner Python-I-S-B,
non-login pipes, entry marker/faulthandler/disabled alarms and task-local temp/cache
overrides inside entry. One serial scientific child plus supervisor; one-thread
libraries. Supervisor owns handles, forwards interruption, collects each child
before replacement; no process lookup. Rehearse this before science.90wall without
entry and <1CPU is STARTUP_STALL, at most2 collected relaunches. Preserve failures.
Measured launch CPU is supervisor+collected-child user/system; add conservative
60CPU for editing/Git/tool tails/delivery, report both. Stop before total600CPU.

Before outcomes commit protocol, complete recipes/tables, both routes, consumer
and runtime. Record actual Git hash/time in a subsequent checkpoint. Before main
check clock and save checkpoint. Only after sealed A/B main outputs permit exact
historical WITNESSES.json, SCIENCE_FINAL.json, observer811.py, checker811.py.
Compare overlap without rerunning historical code or reading ignored data.
Record any discrepancy with smallest explicit witness and exact assumption.

Success REPLICATION_COMPLETE; scoped historical assumption correction may also
be SCOPED_CORRECTION. Other labels COUNTEREXAMPLE, PROOF_PARTIAL, INPUT_LIMITED,
FAILED_CONTROL, CONTROL_ORDER_MISSED, INSTRUMENT_WEAK/PILOT_TOO_SLOW are explicit.
No empirical odds follow from unavailable interventions on ciphertext. Finite
proof/toys exclude neither nonbijective context, infinite ancilla nor restricted
source languages. Owner98%+proven-equivalence gate unchanged; no recovery credit.
Rank>=5 unbuilt follow-ups, start none. Fold ready pending rows verbatim, preserving
813's missing Git checkpoint and814 closed subline/882 NOT_READY. Normal5-sentence
daily summary, README/existing map history, map/tests/artifact budget, commit/push.
