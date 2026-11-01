# Marathon43 prospective protocol — step811

Start08:30:26Z, November1,2026; deadline11:30:26Z; final30minutes reserved.
One serial worker, one-thread libraries; all finite science, controls, pilot,
production and independent replay together <=600 inclusive CPU seconds.
No empirical Eye values, raw data, reconstructions, source corpus or fitted keys.
These are deterministic constructed comparisons, not statistical tests.

## Novelty review and four new reasoning perspectives

The perspectives below are analytical roles, not additional agents. Cost is
estimated implementation minutes; p is subjective mechanism plausibility, not
an Eye posterior. Rank score=60p/cost. NEW means a substantive scoped addition
relative to the ledger/map review, not priority over all cryptographic literature.
Nearest records: 781 source factories, 788 arc/support comparisons, 808 missing
recipes, IM7-N01 cyclic homophones, IM11-LD20 forgetting, IM16 covariance,
IM18-SR12 finite-context substitution, IM19-CY4 synchronization, 356 exact LF4
pair graphs, 737-Q5 settling certifier, 791 observable quotient. None is rerun.

|ID / perspective|Idea, nearest earlier test and new ingredient|Law/source assumptions|Falsifier|new?|cost,p,score|
|---|---|---|---|---|---|
|M43-01 streaming-code designer|Run-local homophones (RL): restart a letter's cyclic pool on each change of letter. Nearest IM7-N01, which keeps occurrence counters across changes. Actual history erasure changes the transduction.|Disjoint pools of size>=2; universal input alphabet; known pool key.|A legal adjacent double, decoding ambiguity or failure of a declared merge.|NEW|15,.65,2.60|
|M43-02 streaming-code designer|Forbidden-symbol arithmetic interval coder with exact terminal interval, rather than fixed-rate reader charts. Nearest IM18-SR12; the new ingredient is variable-rate interval refinement and an explicit finite end marker.|Rational source probabilities, constrained 83-symbol output, variable output length allowed.|Two finite sources share a terminal code or the terminal rule forces a repeated label.|NEW|50,.25,.30|
|M43-03 streaming-code designer|Prefix-free residue bridge: a one/two-symbol escape code carrying a cross-boundary residue, rather than an always-one-symbol deck. Nearest fixed-polygram map branch.|Explicit prefix code, carry and source termination rule; no length-preservation claim.|A prefix collision or an unavoidable adjacent double at a bridge.|NEW|40,.30,.45|
|M43-04 reversible-computation engineer|Observable residual right-cancellation: minimize the entire Mealy transducer before testing whether a common word merges distinguishable states. Nearest near-class full-state nonmerger and791; new is quantification over observational equivalence, including hidden-state projection.|Finite full machine; every input word legal; every per-letter transition bijective.|A finite permutation machine with two distinguishable residuals that merge.|NEW|20,.90,2.70|
|M43-05 reversible-computation engineer|History-tape cost of a reversible implementation of RL: count distinguishable erased histories and lower-bound retained ancilla at fixed horizon. Nearest IM11 forgetting; new is reversible storage lower bound, not a new dial.|Exact all-history simulation with recoverable prior computational state; finite horizon.|A claimed reversible simulator has fewer joint states than the injected histories.|NEW|35,.65,1.114|
|M43-06 reversible-computation engineer|A source-restricted reversible alias: noncommuting 3-state permutations hide distinct residuals forever on (01)* but a legal universal probe separates them. Nearest356 guard settling; new is language-relative observational equivalence versus universal equivalence.|Specified grammar; invertible hidden actions; output includes letter and alternating phase.|A forbidden distinguishing probe is accidentally admitted, or an allowed word separates the claimed alias.|NEW|20,.85,2.55|
|M43-07 synchronization theorist|Shortest reset-word spectrum for CY4. Nearest IM19-CY4 and737-Q5.|Same already-proposed DFA, arbitrary common words.|A purported synchronizing word fails one state.|extension|20,.60,1.80|
|M43-08 synchronization theorist|Run-boundary versus occurrence clocks on repeated run blocks. Nearest IM7-N01 and M43-01.|Disjoint homophone pools and one-run-per-letter protected blocks.|The protected block lacks a consistent bijection.|extension|10,.65,3.90|
|M43-09 synchronization theorist|Single-deletion decoder synchronization graph for a run-local code, explicitly distinguishing loss of framing from state erasure. Nearest IM11/IM18 finite-context forgetting; new disturbance is a missing output, not a changed input.|Known key, one deletion, declared decoder hypotheses.|A claimed finite resynchronization bound has a reachable unequal cycle.|NEW|35,.45,.771|
|M43-10 experimental falsifier|Adaptive distinguishing probe sets with certificate of pair coverage. Nearest791 all-length quotient; new output is an intervention tree and its uncovered residual pairs.|Finite known transducer and universal allowed probes.|Two claimed covered residuals produce the same probe responses.|NEW|30,.70,1.40|
|M43-11 experimental falsifier|Hidden-clock phase as a false forgetting diagnosis. Nearest IM16-ST and old parity audits.|Same finite phase machine, omitted phase measurement.|A claimed merger remains after phase is included.|extension|15,.65,2.60|
|M43-12 experimental falsifier|Common-block product-machine preservation checker. Nearest IM16 commuting squares/356 pair graph.|Known complete transitions and supplied blocks.|A claimed protected block yields incompatible equality patterns.|extension|25,.80,1.92|

Twelve proposals, eight scoped NEW, four extensions. No replacement candidate is
selected by numerical outcomes. Only S1 (01+04) and S2 (06) are selected; all
other proposals remain unbuilt. Existing covariance/pair graphs are antecedents,
not claimed new algorithms or fresh coverage. No source factory, action-menu
optimization, RNG/support census, fixed-G witness or lore menu is repeated.

## S1: observable merging versus persistent occurrence counters

Alphabet A={0,1}. Four pool-size cells (2,2),(2,3),(3,2),(3,3).
For each cell take identity labelling and two seeded permutations, drawn once
by random.Random(81143001), in this cell order. The legal general key domain is
any ordered disjoint label pools, each size>=2, and a reset state; the tested
domain uses the declared canonical reset. Pools exhaust the N=sum(m) labels.
Keys are supplied, never inferred. Names do not decide either screen.

RL reset is bottom. With previous state (b,j), current input a selects phase
k=(j+1) mod m[a] if a=b, else k=0. Emit pool[a][k], THEN store(a,k).
Thus output is computed from pre-state before replacement. On empty input the
state stays bottom. The separate physical checker counts the current run from
the complete prefix instead of executing the transition rule. Decoder maps each
label to its unique pool letter and independently validates the phase history.

PC reset is the all-zero vector of NEXT phases. On a emit pool[a][q[a]], THEN
increment q[a] modulo m[a]; other entries stay fixed. All per-letter full-state
transitions are permutations. Decoder is again pool membership plus validation.
Both laws prohibit doubles: different letters have disjoint pools; consecutive
equal letters move one step in a cycle of length>=2. Both are causal, exact
known-key decoders with a common reset on every body and identical outputs on
identical prefixes. Global bijective output renaming is an exact equivariance.
PC has fixed inter-state output relabelling for every common continuation
(independent rotations of pools). RL need not have one before a run boundary;
after a shared change of letter the full RL state is equal. These covariance
facts are explanatory scope, not a third selected screen.

For every tested key and both models retain every state, transition, shortest
reset history, trace on every word of lengths0..5 (63 words), full residual
partition, and every one-letter quotient merger. Primary partition refinement
and independent pair reachability quantify over ALL finite words of the finite
table; the length5 traces are an extra mechanical audit, not that proof.
Expected total49 states/key-position sum, 147 labelled state instances and
9261 traces; 945 ordered residual-state pairs across all cells/names, 1890
one-letter pair transitions. No cap and no discarded cases.

Matched structure: each key/law encodes three reset bodies:
01 + f + 0011 + z, with (f,z)=(00,0101),(11,1010),(01,0011).
All bodies length12, opening01 and protected block [4,8)=0011. RL versus PC
changes only the causal retention of old counters; source, labels/key prior,
lengths, opening reset and protected coordinates are identical. A protected
block has one run of each letter, of length2<=every pool size, hence four
distinct labels in either law at every entry state. Its equality pattern and
each pairwise block isomorph are preserved. This tests a causal difference;
renaming alone is NOT the null. No frequency/count statistic is conditioned.

Decision: CONSTRUCTIVE_SCREEN_COMPLETE iff all mechanics/partitions/merger
certificates/structure and serialization checks agree, RL has a merger of
distinct observable residuals in every cell, PC has none, and independent replay
matches complete objects. A mismatch is FAILED_CONTROL; missing/cap/count loss
is INCOMPLETE, never a zero. Inference: the supplied RL transduction cannot be
realized all-length by ANY finite machine with bijective letter transitions.
It is not an Eye exclusion and says nothing about restricted input languages.

At83 labels RL permits A27 with25 pools of3 and2 of4, or A30 with23
pools of3 and7 of2. A sufficiently long run of each letter visits every label.
Flatness is not automatic: it depends on letter/run frequencies and pool
occupancy; artificially choosing complete pool cycles could make it flat but is
not a natural-text explanation. Arbitrary label names provide no mechanism for
the known modular101 summaries. Shared headers follow a common reset, but the
stationary pool-to-letter mapping inherits the old general homophonic
obstructions if their premises apply. RL is a structural proposal, not a full
Eye model. S2 uses disjoint phase banks and only8 of its12 allocated labels;
it explains neither full83-label occupancy nor modular summaries or natural
flatness. No toy property is promoted to an Eye mechanism.

Proof obligation: equivalence of states means equal output words on all finite
future inputs. If each T_a is a finite permutation of order r, s~t implies
T_a(s)~T_a(t). Conversely T_a(s)~T_a(t) implies s~t: repeated a r-1 times
gives equality of successor residuals back at s,t, and closure under transitions
gives the equivalence (equivalently the induced map on finite equivalence classes
is surjective, hence injective). Therefore quotient maps are permutations.
This uses finite complete state and unrestricted input; infinite history tapes,
partial source languages, state-dependent admissibility and changing keys are
explicit exceptions. More directly for the reverse implication, use
surjectivity of the quotient; closure alone does not cancel outputs of a prefix.

## S2: a reversible source-language alias

Alphabet={0,1,2}, hidden q=0,1,2 and phase p=0,1. Key is a permutation of12
labels; three test keys identity plus two random.Random(81143002) permutations.
Reset(0,0). Before updating emit key[2*(3*p+a)+h(q,a)], where h=1 exactly
when a=0 and q=2, and0 otherwise. Then toggle p and apply T0=T1=(1 2),
T2=(0 1) to q. Every full-state transition is bijective and the current letter
is decoded from floor(key_inverse[y]/2) mod3; supplied output phase and h are
validated. Phase banks are disjoint, proving no doubles for universal input.
Output/update order is essential. This is a small separating construction,
not a proposed83-label model.

Reference ER uses the identical emitter/phase/keys/reset but replaces q by0
after each symbol. Both models are evaluated at all6 states, all36 ordered
pairs, all words lengths0..5 (364 words), and exact universal residuals. Also
decide all pairs on the prefix-closed language of infinite010101..., by a
finite product with the two-state grammar. Expected13104 traces total,216
ordered state-pair/language instances per universal or restricted mode.
Key names are diagnostic covariance controls, not the informative comparison.

Specific histories00 versus02 start at reset and reach(q,p)=(0,0),(1,0).
With suffix0101 their outputs agree exactly in both models. Declared bodies
are 00+0101+z and02+0101+z, z in {01,00}, length8, shared opening0 and
protected [2,6)=0101. Reference ER and reversible P encode the same bodies.
On the protected block, q0 stays0 and q1 alternates1,2, with h=0 at every
emission; after the first0 ER is q0. Thus every protected block is the exact
same two-label alternating word in both arms (not arbitrary shuffling).
The common probe00 distinguishes P's q0/q1 but is outside the restricted
grammar. This changes source admissibility only in an explicit intervention;
it is NOT a population null or a statistical power claim. Causal reference
change P->ER retains the source packet and blocks.

Decision: constructive completion requires exact mechanics, both-language
certificates and preserved blocks for all keys, and confirms P's q0/q1 are
universally distinct but restricted-equivalent. ER's q0/q1 are universally
equivalent. Inference: passive copied blocks or equality on a restricted source
do not certify observable erasure or exclude a reversible mechanism.

## Controls, order, pilot and independent replay (fixed before execution)

Build observer A and separately expressed physical checker B, plus a separate
serialized consumer. For each screen rehearse actual encoder->complete trace
->source/block metadata->residual detector->JSON->decision->Markdown table
->parser->independent validator before pilot. Full report decisions include
complete, FAILED_CONTROL, INCOMPLETE (count/cap/missing), NULL_NOT_READY and
INSTRUMENT_WEAK. Every label path has a real-data companion; administrative
missing/cap cases are deliberately degraded constructed data, not new mechanisms.

Fixed fault recipes with legal companions: emit-after-update; wrong composition
(S2 toggle/output or wrong q permutation); failed body reset; same-letter phase
not advanced (adjacent double); inverse label map changed; protected block start
shifted; missing case; count reduced; cap presented as exact; omitted causal
reference; and protected trace altered while copying old metadata. Sensitivity
credit requires that each fault actually violates its intended local semantic
predicate; retain redundant/non-applicable cases without claiming detection.
Also corrupt residual partition, merger certificate, JSON decision, rendered
count, parsed label and actual source word; validator must reject all. Controls
are run through actual report paths, not a handcrafted numeric-only consumer.
Preflight freezes and tests these before pilot; late controls for a newly found
required component would force CONTROL_ORDER_MISSED, even if repaired.

Pilot repeats the EXACT complete planned tiny domains through the finalizer,
without enlargement or new settings. Deterministic all-pair certificates replace
statistical power; no >=.80 population power is asserted. Freeze complete code
and protocol hashes before controls; preserve any failed attempts. Budget
forecast includes cold bootstrap/controller/child, full production plus separate
empty-storage replay, factor2 safety margin and30minute delivery. If pilot
fails or factor2 science forecast exceeds600 inclusive CPU or awake reserve,
stop affected production as INSTRUMENT_WEAK/PILOT_TOO_SLOW.

Production runs only after passing controls/pilot; independent replay in a new
empty directory constructs every transition/trace/partition/packet/decision and
rendered file by B without reading A output, then compares every complete file
byte, reporting all byte counts. Named finite tables are not an all-length
theorem outside the specified machines. No established card/fingerprint is
computed; no card substitution, family points, recovered bits or gate credit.

## Read boundary and delivery

Inputs: AGENTS.md; notes/IDEAS.md; data/research-map.json; README.md; the exact
781/788/808 notes named in the task; runtime808.py, boot754.py, finalize808.py;
scripts/check_artifact_budget.py, scripts/build_research_map.py and their named
web/test resources. Delivery may read pending/*_IDEAS_ROWS.md mechanically and
the809 handoff already in IDEAS. No other task scientific results are inputs.
Own only this directory/note and lane1 shared documentary files. No edits to
AGENTS or other task notes/results/pending content except owner-required pending
fold/deletion. Record808/809 ready handoffs without rerunning or waiting810/812.
No descendants in scientific workers; supervisor forwards interruption only to
newly owned child handles and waits4 each before replacements. No inventories.
UTC checks and checkpoints before/after every stage; unchanged754 absolute
Python-I-S-B bootstrap, task-local TMPDIR/cache, no inherited alarms, entry
markers/faulthandler, non-login pipes. Every failed attempt retained. A startup
attempt without entry after90wall is collected and classified using its own
CPU; <1CPU second is STARTUP_STALL, at most2 collected relaunches.

At least five unbuilt follow-ups ranked in final report; none started. Successful
cadence requires a completed NEW marathon, prospective applicable full-path
controls and matched-structure comparisons. Frozen historical failures and the
98%-plus-proven-equivalence gate remain unchanged.
