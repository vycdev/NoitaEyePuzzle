# Finite source-transducer reciprocity — step850, November1,2026

**FINITE_TRANSDUCER_RECIPROCITY_COMPLETE.** The exact decision theorem and
independently verified finite certificates classify115YES/33NO rooted models.
All1,208physical traces, required controls, full cold pilot, two full physical
mutants and unchanged main/absent-storage rebuild completed. No readable Eye
text appeared; no Eye input was read, hashed, reconstructed or fitted.

Lane3, owner/orchestrator Tier1, new1046/845-U3. Start19:04:47UTC; paper/code/
tables/protocol freeze **19:19:44.271930UTC**, original commit
**624892a0ee6d6a38ed173824f63b82854a6afa8f**, under15minutes and within45.
Science finished19:19:48.794794UTC,901.795awake seconds after start. Under the
supplied never-sleeps contract awake equals elapsed time. Science cutoff was
21:34:47UTC and hard end22:04:47UTC, preserving the final30minutes for delivery.
[Checkpoints](../results/finite_transducer_reciprocity_20261101/CHECKPOINTS.jsonl)
record before/after each supervised stage. Original freeze UTC, raw commit and
source blobs are preserved; there was no post-pilot scientific edit or repair.

## Exact theorem and observable-state qualification

For finite Q, alphabet A, reset q0, local permutation pi_q and arbitrary
source-attached delta, emit b=pi_q(a), then update delta(q,a). Starting at
(q0,q0), the composition machine on Q squared emits

    b=pi_q(a), c=pi_r(b),
    successor=(delta(q,a),delta(r,b)).

The source function satisfies T(T(x))=x for EVERY finite x iff every edge out
of a reachable pair has c=a. This is source-function composition, separate
from path reversal, detailed balance, inverse-paired deck actions and wire
involution. A finite reset-containing, letter-closed reachable set with all
edge identities certifies YES. A complete physical disagreeing word certifies
NO; BFS supplies the shortest lexicographically first witness and parent
depths certify minimality. With R the reachable pair set, a shortest witness
has **1<=length<=|R|<=|Q| squared**: all pre-final prefix pairs must be distinct,
or a loop can be deleted. Epsilon always agrees; the failing event is an edge,
and no sharp-attainability claim is made. An empty alphabet has only epsilon
and the trivial reset-only YES certificate. Q must contain its reset.

The separate inverse machine recovers a=pi_q inverse(b) and updates delta(q,a)
using that recovered source. Its local tables are bijections even when delta
is many-to-one. Thus reciprocity is exactly equality of the full functions
T_q0 and I_q0. AlgorithmB refines original-versus-inverse state products,
whose successors differ from A's composition graph. Shortest distinguishing
transformed words are recovered and ordered in SOURCE lexicographic order.

Observable equivalence means equality of complete residual source functions,
not identical state names, trajectories or key descriptions. For locally
involutive substitutions, invariant delta is sufficient; equality modulo
observable residual equivalence is also sufficient. Neither raw equality nor
that sufficient test is asserted necessary in general. The exact relation at
a reachable composition pair is **T_r=I_q**, not generally T_r=T_q. A redundant
uniform-swap control is reciprocal while raw delta alignment fails.

The [paper-first proof](../results/finite_transducer_reciprocity_20261101/PROOF.md)
contains the induction, certificates, edge convention, inverse construction,
observable quotient argument and all literal fixture/native update rules.
A uses O(|Q| squared times|A|) graph edges before canonical sorting; naive B
refinement takes at most|Q| squared refinement depths. The conclusion comes
from the theorem and checked finite certificates, not repeated descriptive runs.

## Complete finite family and exact certificates

[Literal tables](../results/finite_transducer_reciprocity_20261101/TABLES.json)
were sealed before outcomes. All128Q2/A2 rooted models cover every local
permutation table, every2^4transition table and both resets. BothQ1/A2 and
all sixQ1/A3 permutations are also present. Each uses every word length0..2.
Four declared ternary fixtures use all40words length0..3. Eight native
embeddings use only epsilon,0,1,2,100,012210. No native table search occurred.

|Family|Models|YES|NO|Physical traces|Reachable labelled product edges|
|---|---:|---:|---:|---:|---:|
|All rooted Q2/A2|128|100|28|908|616|
|Q1/A2|2|2|0|14|4|
|Q1/A3|6|4|2|78|18|
|Four ternary fixtures|4|3|1|160|33|
|Eight A27/A30 embeddings|8|6|2|48|627|
|Total|148|115|33|1208|1298|

The base catalogue has1196traces;12binary NO models add absent canonical
length3witnesses. All33NO certificates have one shortest physical witness:
2of length1,16of length2,15of length3. All148epsilon rows remain. Across the
583possible pairs,349are reachable and234unreachable; all2306possible labelled
product edges split into1298reachable and1008unreachable. Every rooted model
retains exact reachable/unreachable sets, BFS parents and complete edge lists.
[Certificates](../results/finite_transducer_reciprocity_20261101/CERTIFICATES.json)
and the separate [count/hash audit](../results/finite_transducer_reciprocity_20261101/DELIVERY_AUDIT.json)
retain these independent counts.

GOOD updates s xor[a>=2] with identity/swap01 local substitutions; BAD updates
s=[a=1] with the same substitutions. BAD's witness100 gives T(100)=110 and
T(110)=101. REDUNDANT has identity output with source-dependent update.
FORK swaps01 at reset, sends0/1to opposite children carrying inverse3-cycles,
keeps2at reset and stays in either selected child forever. Leading2s are
fixed; after the first0/1 the two applications enter opposite children and
their inverse cycles cancel on every suffix. Hence FORK is globally reciprocal
despite reachable non-involutive local substitutions. Each native fixture has
the same universal graph certificate; six sample words do not classify other
native tables. Extra letters are fixed; GOOD toggles on extras, BAD sets0,
REDUNDANT uses a mod2, and FORK keeps reset/selected child as sealed.

Carrier p'=p+1+b modN uses N7tiny/N83native and reset0. All increments are
nonzero because A<N. Modular differences recover b and the supplied source
inverse recovers x. Across one lawful catalogue,1966source positions give
5898forward/second/replay no-double checks, all passing; all1208inverse/replay
checks pass. There are106expected finite-word source disagreements in NO models.

## Gates, diversity, full reports and physical sensitivity

A independently builds composition BFS and physical paths. B independently
constructs inverse tables, product refinement, canonical source witnesses and
physical paths; only after its decision does it build the common certificate
schema. B starts in absent storage, reads only tables and its own output, and
receives no A result/path. The separate consumer parses every full report node
then checks every path edge, reset, closure, shortest witness and entire summary.
The third direct word oracle exhausts **1945words on all140tiny models** through
its independently computed, proven reachable-pair witness bound, agreeing on
every decision and canonical shortest witness. It performs3890charged source
constructions, including epsilon and all words after an early mismatch.

This is one author's algorithmic diversity, with known fixture outcomes, not
human independence or technical answer blinding. Shared helpers are explicit:
input/schema/serialization/accounting, worker catalogue/report assembly, and
the separately authored common consumer. No transform/inverse/decision/graph
routine is shared between A and B.

All14control routes meet their expected verdicts: genuine identity/nontrivial
reciprocity, BAD and non-involutive Q1 negatives, epsilon/empty selection,
unreachable state, full state/source conjugacy, actual zero-edge-budget
INCOMPLETE, false local-involution sufficiency/raw-state necessity, omitted
NO witness/YES closure edge, wrong physical reset, free naming, altered last
report/verdict and false completion. Some share the same full route. Naming
is covariance, never a null. A diagonal-only consumer falsely accepts BAD
despite its later100disagreement; this earns algorithmic sensitivity only.
[Control receipts](../results/finite_transducer_reciprocity_20261101/CONTROLS.json)
make no physical sensitivity claim for report/interface faults.

Both full physical mutants regenerate ALL1208unchanged catalogue rows and run
all consumer checks; each changes312rows and retains896unchanged, including
all148empty rows. The second-pass wrong-update mutant has400state-update
violations,31lost NO witnesses and34violated YES source identities. The inverse
wrong-update mutant has402update violations and116actual failed source inverses
and replays. No exception/schema/hash rejection supplies this sensitivity.
[Mutant receipts](../results/finite_transducer_reciprocity_20261101/MUTANTS.json).

The full cold A/B pilot separates all declared reciprocal/BAD/non-involutive
cases at planned size. Main then runs unchanged. In the absent-storage B
rebuild, all six complete streams match A byte exactly: semantic27749,
physical420754, certificates43282, decisions7186, full report493241 and
consumer974bytes, **993186bytes total**. All outputs and consumer results were
sealed before comparison. [Rebuild](../results/finite_transducer_reciprocity_20261101/REBUILD.json)
and cold-to-main receipts preserve all rows and stream hashes.

## Inclusive budget, delivery and preservation

Four lawful plus two mutant catalogues ran; eight additional reserve-equivalent
catalogues were funded but unused. Five construction/verification occurrences
per trace pay first T/carrier, second T/carrier, supplied inverse, replay, and
one fused consumer constraint verification. The consumer checks supplied
paths without reconstructing four more T paths. Every internal table/edge,
JSON-node, repeated report/summary and word-oracle visit is separately charged.

Before any science, the full schedule construction bound was99470<100000;
the literal initial spent+twice-remaining+delivery bound was97740. The latter
also bounded transitions6.7M, graph visits9.1M, labels11.5M<12M, rows470000
and bytes580MB. Full-schedule CPU bound568<600. Preparation draft corrections
were disclosed and frozen before any scientific outcome; none followed pilot.
Every generous global/component bound passed. Immediately before main, the
literal construction forecast was54606, or92406including six undrawn reserve
equivalents; label forecast4,729,847/8,929,847; CPU forecast494.071680seconds.
[Prelaunch bounds](../results/finite_transducer_reciprocity_20261101/PRELAUNCH_BOUNDS.json),
[forecast](../results/finite_transducer_reciprocity_20261101/FORECAST.json).

Actual charged science/controller totals:41086construction/verification
occurrences,156700transitions,415505graph/certificate/check visits,
2670451label-coordinate charges,80243row visits and21896453bytes. Adding the
ENTIRE delivery allowance gives41486constructions,256700transitions,
515505visits,2770451labels,90243rows and121896453bytes, still below all caps.
These bounds include terminal manifest/hash/audit work; no final-row rebate.
All eight untouched reserve-equivalents still fit on top of the actual totals.

Measured supervised child+controller CPU was4.290495seconds. With320seconds
conservative preparation/delivery/admin allowance and15launch-tail seconds,
inclusive CPU is **339.290495seconds<600**. The blocking newly owned-handle
SIGTERM rehearsal exits23 and is collected. **15/15scientific/probe children
are collected**, with0stalls,0relaunches and0unexpected failed scientific
attempts. No helper remains. Absolute Python-I-S-B, unchanged754bootstrap,
entry markers/faulthandler, disabled inherited own alarms, task-local temp/cache,
non-login pipes and one-thread limits were used. Administrative tool calls are
awaited separately and covered by the delivery allowance.

Only task-owned results, this note and notes/pending/step850_IDEAS_ROWS.md
are changed. No shared IDEAS/README/map/AGENTS edit or map build occurred.
Compact receipts/source pins are committed; bulk remains ignored with exact
size/hash manifest and [regeneration commands](../results/finite_transducer_reciprocity_20261101/REPRODUCE.md).
Delivery/rebase lineage and checks are recorded beside the original freeze pins.
The first push was rejected on origin's advance to24d3f9c6. A clean rebase maps
original freeze624892a0 tobef7f9ee and original delivery4a5d2b22 to20627c42;
all scientific blobs and original UTC/raw commit objects remain unchanged.
Frozen-byte verification, complete generated-manifest/count audit, staged
artifact budget and whitespace checks pass. Only administrative upstream Git
metadata was inspected; no848/849scientific file or result became an input.

Scope overlap was checked in IDEAS/map, including IM15-GI and step833's
joint-source/key reversal note. Static inverse-paired actions and time-reversed
joint path laws are separate questions. No848/849dependency or other-clone
write; no private fixture/historical answer, game/Steam/login, download/install,
contact/post, unrelated-process inventory/intervention, system/power/event-log
action. The finite theorem excludes no unbounded stack machine, supplies no
natural source law and proves no longer-copy covariance without complete state.
No weights/key bits, passive identifiability, new family coverage, Tier2,
recovery or independent-cadence credit. Owner98%+proven-equivalence gate stays
unchanged/unused. Preserve845partial,844failedpilot,842reserve-stop and all prior
qualifications; completed846/nextdue851 is unchanged.

Ranked unstarted follow-ups: observable-state minimization/certificates;
finite terminal-output reciprocity; inverse-residual pair structure;
witness bounds under restricted transitions; complete-state copy covariance;
finite quotients of bounded-stack laws. None was started.

NEXT: Derive a minimal observable-state certificate for reciprocal finite source transducers.
