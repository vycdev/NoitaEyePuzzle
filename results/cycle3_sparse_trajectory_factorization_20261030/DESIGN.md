# Step 485: one sparse support-selector trajectory factorization

Chosen and written before any task-owned packet, 2026-10-30 04:42 UTC.
Conservative UTC start: 2026-10-30 04:39:39; 14,400 s hard awake limit;
1,200 s delivery reserve. Only this factorization will be tested.

## Complete physical model and retained constraints

The reset deck is a permutation of all N named faces; readers are r_a=2a.
Emit D[r_a], then apply D_new[p]=D_old[(T_a(p)+1) mod N]. Thus the face
transport is F_a(x)=T_a^-1((x-1) mod N). Every body resets to the SAME deck.
Each complete action T_a is identity or one oriented three-cycle and satisfies
(T_a(r_b)+1) mod N != r_a for EVERY a,b. All complete action entries remain,
including actions unused by the known words. No face, site or letter is renamed.

Retain verbatim every baseline 274 exactly-one constraint: complete action
choices, map rows m[a,x,*], reset-deck rows AND columns, and all represented
noninitial trajectory rows. Retain every action-to-map implication and positive
observation unit. Replace ONLY the N^2 forward implication clauses per
represented transition. This does not include step 469's deletion, step 452's
face symmetry, or any key quotient/entropy reduction.

## Single chosen circuit

For each action, three one-hot selectors U,V,W have domain {0,...,N-1,bot}.
For identity all are bot. For a nonidentity complete action use the UNIQUE
description u=min(support), v=T(u), w=T(v), so T(u)=v,T(v)=w,T(w)=u.
Each complete action choice implies all three corresponding selector literals;
each selector row is exactly-one. Consequently selectors cannot mix actions or
orientations, even on unused actions. Baseline complete maps are still present.

For each transition from one-hot P to one-hot Q, with this action's selectors:

* For each q, add -P[q+1] OR U[q] OR V[q] OR W[q] OR Q[q].
* Add three hit bits H_U,H_V,H_W. For every role R and q, add
  (-R[q] OR -P[q+1] OR H_R) AND (-R[q] OR P[q+1] OR -H_R).
  Also add -R[bot] OR -H_R.
* For every q add (-H_U OR -W[q] OR Q[q]),
  (-H_V OR -U[q] OR Q[q]), (-H_W OR -V[q] OR Q[q]).

Indices q+1 are modulo N. This has 10N+3 trajectory clauses and 3 hit
variables per row, replacing N^2 clauses. The selectors cost 3(N+1) literals
and their sequential-counter variables per action, plus three implication
clauses per complete action choice. These fixed costs count in all results.
N4 is deliberately larger; the structural gate concerns the frozen pilots.

## Proof on COMPLETE key projections, both directions

Soundness: baseline action exactly-one selects a complete legal T. The three
positive choice implications and selector exactly-one force precisely its
U,V,W values; there are no spare selector truths. Baseline map exactly-one
plus choice implications still force m[a,x,F_a(x)] for every x. Reset row and
column exactly-one give a full deck permutation. Induct on each represented
face trajectory from its reset location. If its current position is x, put
q=x-1. Outside the selected support all three role literals at q are false,
so the default clause forces Q[q], which equals F_a(x). Inside the support
the relevant iff forces exactly its hit bit true. If q=u, the W selector
forces Q[w]; if q=v, U forces Q[u]; if q=w, V forces Q[v]. These are exactly
T^-1(q). Q exactly-one excludes other locations. Identity has all hits false
and the default shift applies everywhere. Observation units therefore force
the physical emitted face at the known reader. All actions and all initial
faces are still complete, even if unused. Subsequent unrepresented suffixes
after a face's last observation are well defined by those complete actions;
the independent physical verifier executes every update including the last.
Thus every SAT model projects to a legal complete physical key fitting all
known observations, not just a partial action or a planted key.

Completeness: for ANY legal complete physical key fitting the packet, select
its action choices and assign all reset, map and represented trajectory rows
their unique physical positions. Set U,V,W to its canonical oriented support,
or bot for identity. Set each H_R to whether the current physical location
equals selected-site+1; for bot set it false. The default clauses hold outside
support; inside support their role disjunction holds. Both hit implications,
bot clauses and exception outputs hold by F_a=T_a^-1 after shift -1. Extend
EVERY sequential exactly-one auxiliary by its prefix-OR chain (or any chain
extension satisfying the emitted CardEnc formula); these chains have exactly
the usual one-hot inputs, so an extension always exists. The baseline has the
same physical rows and map values and admits the same chain extensions; its
N^2 implications hold by F_a. Conversely the baseline induction forces these
physical rows. Therefore both encodings project to EXACTLY the same complete
physical key fibre, including nonplanted alternatives and unused entries.
The proof replaces trajectory fanout only; no exclusivity premise is dropped.

## Frozen experiment and input boundaries

Read allowlist: root AGENTS.md; notes/CYCLE3_AUXILIARY_ELIMINATION_20261030.md;
notes/CYCLE3_SYMMETRY_SMOKE_TEST_20261030.md; historical 469 DESIGN.md,
PROTOCOL.json, baseline_274.py, physical_audit.py, experiment.py, final_verify.py;
historical 452 DESIGN.md; scripts/check_artifact_budget.py and Git metadata.
No historical answer/generated packet is input. No sibling clone or ongoing
473/308/476/477-489 product is input. Writes are solely this new result tree,
the named step485 note, and notes/pending/step485_IDEAS_ROWS.md.

Before freeze exhaust all 600 N4/A2 legal keys against all 256 packets for
bodies [0,1],[1,0], including full projected fibres and 148 empty fibres, then
exercise serialization, extraction, full Boolean certificates, independent
scatter/gather replay, paired report and empty reconstruction with faults.
N5/N6 oriented noncommuting, unused action/card, repeat, reset and suffix
fixtures include supplied NONPLANTED complete keys. No performance menu.

Freeze byte-identical 274 generator, N20/A6, lengths40/48/56, original fixed
shared-eight/eight and uniform suffix source; CaDiCaL195/PySAT seed485;
one scientific worker and numerical thread; first witness; 300 s WHOLE arm
including read/build/write/load/search/extract/certificate and physical audit.
Output persistence after the boundary is separate. Four excluded pilots:
485000000 free N8, 485000001 supplied N20, 485000002/3 free N20. Alternate
order. Require all controls, >=1 free N20 physical solve per arm, changed CNFs,
and >=5% variables OR clauses saved in the summed four-pair formulas AND in
each N20 pair, or >=10% paired total time saved. N8 is a correctness/activation
control; its explicitly forecast larger circuit is included in summed counts.
Before
main forecast sixteen 300s arms, twice measured reconstruction overhead and
1,200s delivery reserve within the remaining hard limit; otherwise PILOT_STOP.
On pass seal all eight 485100000..007 packets before searches, all outputs
before answer comparison, then regenerate packets/CNFs in empty owned storage
without rerunning timing. UNKNOWN is never UNSAT. Exact planted matches never
establish uniqueness. No Eye, gate, recovered-bit, language or exclusion credit.
