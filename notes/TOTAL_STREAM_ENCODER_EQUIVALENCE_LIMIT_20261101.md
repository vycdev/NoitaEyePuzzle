# Equality of total immediate stream encoders — step853

**THEOREM_PROVED; FINITE_IMPLEMENTATION_CHECKS_COMPLETE.** No total algorithm
decides equality of the entire reset source-to-wire functions for the effective
program class below, even when each event terminates after at most one abstract
machine transition, a supplied immediate inverse exists, and adjacent output
labels can never be equal. This follows from an effective halting reduction,
not the finite catalogue. No readable Eye text appeared or was sought.

Lane3/new1055/refined unstarted1051/845-N4. Start **2026-11-01T20:02:58Z**;
paper commit **5dac93492024ad9af3504a84570897202ec9675b** at20:04:09Z,
71seconds after start. Full paper/code/tables/controls/report/parser/consumer/
budget freeze **643a9fb0b700a08d02e8fd2809fe7b22001c66e3**,20:12:48Z,
9m50s after start, before all scientific outcomes. All science sealed
**20:13:06.380985Z**,608.381seconds after start. Science cutoff22:32:58Z and
hard end23:02:58Z preserve the final30minutes. The supplied never-sleeps
contract makes elapsed time the measured awake time; no power/event logs.
[Checkpoints](../results/total_stream_encoder_equivalence_limit_20261101/CHECKPOINTS.jsonl),
[original raw commits, UTC, bootstrap and source blobs](../results/total_stream_encoder_equivalence_limit_20261101/FROZEN_PINS.json).

## Exact effective model and reduction

[The paper-first proof](../results/total_stream_encoder_equivalence_limit_20261101/PAPER.md)
specifies a deterministic finite-table binary-tape machine M, two-sided blank0
tape/head0, finite control and permanent halt latch. Initially halted means
the latch is true at reset. On each source event, simulate one transition if
not latched, including write/move/control/latch update; then transform the
source symbol a by identity before halt or swap01 after halt, fixing extras.
Emit c=p+1+b modulo N and set p=c, with p initially0, A>=2 and N>A.
The event entering HALT already uses the swapped substitution. Epsilon
performs no transition, emission or state change.

Every event terminates without waiting for M to halt. Increments1..A are
nonzero modulo N, proving universal finite-stop no-doubles and one-label-per-
source length preservation. The supplied inverse advances its own M once,
subtracts the modular carrier difference and applies the same identity/swap,
then updates p from the received label. It uniquely recovers every valid
source immediately and re-encrypts exactly; invalid-image labels can be
explicitly rejected. The proof is induction on the entire state and prefix.

Let C be the fixed identity-source carrier with the same alphabet, reset and
framing. If M never halts, E_M=C on every finite source. If M first halts on
transition t, **0^t** separates them: the first t-1labels agree and event t
has increment2rather than1. Initial halt is separated by0at event1.
Therefore **E_M=C iff M never halts**. Effectively constructing E_M,C and
their inverses from any binary-tape blank-input machine turns a hypothetical
total equality decider into a halting decider. The paper explains finite
binary-block simulation/hardwired input and the diagonal contradiction.
There is no novelty claim for the halting problem.

The finite table, blank/reset, source/label/state naming, external body length
and framing, and full tape/head/control/latch/p entering state are supplied
and charged. Tape storage is unbounded; abstract unit-cost tape transitions
and arithmetic are not an OS, RAM-bit-complexity or latency theorem. The
baseline trace schema retains inert machine-reset slots, but its carrier
never simulates M and its wire function is the same fixed C for every M.

A useful limitation: each individual E_M actually has a finite observable
wire realization—either C forever or a finite countdown to permanent swap.
The reduction does not effectively supply that countdown/bound. It proves
undecidability for these program presentations, not unbounded observable
memory for every member, nor hardness of explicitly presented finite-state
transducers. Step848's observable-stack construction is a different result.
Known finite horizons remain decidable by exhaustive simulation. Step850's
explicit finite complete-state product theorem and checking supplied finite
certificates are unaffected. No finite83-card exclusion or security follows.

## Entire finite catalogue and independent classifications

All64one-state tables retain BOTH binary-symbol instructions, independently
choosing write0/1, moveL/R, and same/HALT on each. Exactly32halt on transition1.
For the other32, induction gives the same blank0instruction forever, moving
in one direction onto fresh zeros and leaving all writes behind; the1entry
is unreachable. This is a table invariant, independently checked by the
consumer, rather than a classification from finite wire agreement.

Four tables were literally declared before outcomes: H2and H4follow chains
and halt at2/4; PERIOD2returns after two steps to identical tape/head/control;
DRIFT2alternates controls, writes1behind it and moves right onto fresh zeros.
Both latter invariants prove nonhalting. Neither classification is inferred
from program/baseline equality in the finite sample.

|Domain|Model contexts|Halting/nonhalting|Source rows|
|---|---:|---:|---:|
|All one-state binary tables, A2/N3|64|32/32|960|
|Four literal multistate fixtures, A2/N3|4|2/2|60|
|Those fixtures at A27and A30, N83|8|4/4|48|
|Total|76|38/38|1068|

There are68distinct machine tables,148literal instruction entries, including
74unreachable entries under the independent invariants. Counting the repeated
native contexts gives188entries,94reachable/94unreachable. All1020tiny rows
use all15binary words of length0..3. Native embeddings use ONLY epsilon,0,1,2,
100,012210; no native table/source search or full83occupancy assertion.
Every catalogue retains76epsilon rows and2408source events.

Lawful baseline/program wires differ in **466rows**, with **602unchanged**.
First divergence counts are **448at event1,16at event2,2at event5**.
H4's tiny samples all agree because their length is at most3. For the mandated
native012210, HALT occurs at event4but that source symbol is2and is fixed:
the first wire difference is event5. This unavoidable timing qualification
was identified and written in the FIRST paper before code/outcomes. A
separately funded, predeclared H4/0000control in both A/B routes has event4wire
divergence, with its length3prefix unchanged. The1068row domain was never
altered. Thus event4is demonstrated by the timing control, not falsely claimed
as an event4difference inside the prescribed base catalogue.

## Full route, controls, pilots and physical mutants

A uses a sparse nonzero-cell tape. B independently uses a two-sided zipper
with separate control traversal, candidate-enumerating inverse, observer and
decision implementation. C independently expands radix source recipes and
bit-indexed tables and traverses a finite string-window tape. Both full B
directories began absent and neither B reads an A result. Shared components
are declarations/schema/orchestration/serialization/report/parser and C;
this is one-author algorithmic diversity with known fixture outcomes, not
human independence or answer blinding.

Every actual route is simulator/carrier -> both supplied inverses -> both
replays -> semantic observer -> proof-based decisions -> COMPLETE full report
-> ENTIRE parser -> independent consumer. C reconstructs the lawful baseline
and program path once each, checks all three supplied state paths against
those paths, source recovery against the source, and replay against the wire.
It performs fused verification rather than secretly constructing six extra
streams. Every full route finishes **24,726consumer checks** over all1068rows,
also for both rejected mutants. Machine tables include every unreachable row.

[Controls](../results/total_stream_encoder_equivalence_limit_20261101/CONTROLS.json):
**3lawful routes accepted,10fault routes rejected**,291small control rows.
Lawful routes cover epsilon, unchanged prehalt, known halt, proved nonhalt,
initial HALT and transported source/label/state/reset coordinates. Naming is
covariance, never a null. A genuine zero-proof-step decision budget produces
INCOMPLETE without classifying, while retaining complete physical rows;
observer work is separate from that budget. A false H4finite-prefix EQUIVALENT
claim is rejected with exactly one decision error despite all three physical
prefix rows agreeing and zero observer faults.

Other controls catch omitted model/empty/unreachable instruction, late use of
the halt latch, wrong inverse p-update from the untransformed recovered source,
false free-memory/finite-state assertions, verdict/report corruption and
truncation. The machine itself is source-independent; the incorrect inverse
source update is deliberately in the carrier state. Omission/format controls
earn interface sensitivity, while timing/inverse faults change actual wires,
source recovery or state paths. The newly owned interruption probe separately
exits23on SIGTERM and is collected; supplied INCOMPLETE is not an OS timeout.

Full cold A/B, both full physical mutants, and unchanged main A/absent B all
complete. Each mutant regenerates ALL1068rows, including every unaffected row:

|Physical fault|Lawful-rule wire failures|Failed recovered sources|Nonunique inverse rows|Bad rows / unaffected|Empty failures|
|---|---:|---:|---:|---:|---:|
|Suppress halt-triggered swap|466|466|0*|466/602|0|
|Map both0/1to0after halt|366|364|466|466/602|0|

*The suppressed-swap mutant retains the frozen lawful inverse;466inverse
candidate lists disagree with the correct source although each remains a
singleton. For the collision mutant the supplied mutant inverse is total
on received valid inputs: it returns local ambiguity sets and a canonical
least candidate for replay. It has no crash and zero replay or double faults;
ambiguity and source/rule violations supply the rejection. It retains702wires
equal to the lawful program, including cases with wrong/ambiguous source.
Suppression has1864observer issue incidences; collision1196. No exception,
schema or hash rejection is substituted for these physical effects.

All seven sealed cold A/B streams match byte for byte; all seven main A/B
streams match; cold/main match too, **3,857,454bytes per lawful comparison**.
Physical1177466bytes, report1300334bytes and every table/observer/decision/
parsed/consumer byte are included. Main report SHA256 is
`c92e7370ff08f020b7729388dceff8f20859829cd9c7af849f93e68037d3767c`.
[Cold](../results/total_stream_encoder_equivalence_limit_20261101/COLD_COMPARISON.json),
[main](../results/total_stream_encoder_equivalence_limit_20261101/MAIN_COMPARISON.json),
[repeat](../results/total_stream_encoder_equivalence_limit_20261101/REPEAT_COMPARISON.json).
Every compared stream was sealed before comparison. There was no scientific
repair, rerun, cap failure, required control/pilot failure or selected domain.

## Inclusive accounting, delivery and preserved scope

[Frozen independent bounds](../results/total_stream_encoder_equivalence_limit_20261101/BUDGET_PROOF.md)
fund SIX actual catalogues and EIGHT additional equivalents, paying six
physical paths and two fused consumer verifications per row, every epsilon,
both recipe expansions, tables, scalar/parser/cell/paired visits, failures,
preparation, comparison and delivery. The prelaunch14-equivalent construction
bound is138000<150000; labels11300000<12000000; conservative CPU528<600.
The separate initial literal doubled-remaining construction bound is128000.

After all controls/pilots/mutants, the binding
[main forecast](../results/total_stream_encoder_equivalence_limit_20261101/MAIN_AUTHORIZATION.json)
is **79904constructions,5972688labels,370.839651CPU seconds** for actual spent
+ twice the two remaining routes + entire delivery allowance. Funding the two
remaining PLUS eight untouched spares instead gives133904constructions,
10172688labels and442.839651CPU seconds. Every other global/component cap
passes; six actual routes never stand in for eight reserve equivalents.

Final instrumented scientific counters are57392constructions,270278transition/
candidate operations,321780tape-cell visits,26896paired visits,64144record
visits,2112100parser nodes,3925254coordinate charges and57728322charged bytes;
graphs/incidences0. Adding the ENTIRE frozen preparation/delivery provision
gives **61392constructions,4425254labels**,370278transitions,421780cells,
36896pairs,84144records,2412100nodes and157728322bytes. Adding all eight
unused equivalents still gives133392constructions and10025254labels, below
both owner caps. [Accounting](../results/total_stream_encoder_equivalence_limit_20261101/ACCOUNTING.json).

Accounting qualification: the fixed200input macro per route is instrumentation,
not an assertion that every setup object costs exactly200. A conservative
static allocation audit including model descriptors bounds setup by350/full
and250/small route:136table constructions, at most152model descriptors and
42source inventories/full; small routes use at most136+12+69+2. The residual
above200is at most6*150+13*50=1550, already paid inside the unconditional4000
administrative construction allowance, leaving2450for delivery (which does
not reconstruct science). Full-route8544+350<9000and total small controls
<8000still satisfy the ORIGINAL binding envelopes. The main forecast's same
4000allowance also covers its smaller residual. No bound is expanded and no
nominal raw counter is overwritten or credited as an exact allocation count.

Measured controller plus all owned-child CPU is **4.098300seconds**. With
300seconds for all preparation/static/Git/checks/delivery and20for supervision,
probe/tails, conservative inclusive CPU is **324.098300<600**. These provisions
are allowances, not invented measured CPU. **8/8science/probe children are
collected**, zero stalls/scientific relaunches/unexpected scientific failures;
no helper remains. Absolute Python-I-S-B, unchanged754bootstrap, entry markers,
faulthandler, disabled inherited own alarms, non-login pipes, task-local
tmp/cache and one-thread environment limits were used. Administrative children
are also synchronously awaited under the delivery provision. A pre-outcome
20:11:44editing patch missed its context and changed nothing; retained in
BUDGET_PROOF. All drafting corrections preceded the full freeze/outcomes.

Ignored bulk is **24,736,329bytes/152files**, with complete
[manifest](../results/total_stream_encoder_equivalence_limit_20261101/GENERATED_MANIFEST.json)
and [exact regeneration](../results/total_stream_encoder_equivalence_limit_20261101/REPRODUCE.md).
Only this note, task-owned results and notes/pending/step853_IDEAS_ROWS.md are
changed. Artifact and whitespace checks precede compact commit/push. Original
freeze raw SHA256 is
`5eb4154b6b3ff4f293a41d825615bb4b85537bf85fde173aeda0f601e8ffa26f`;
source blobs are verified unchanged and
[delivery/rebase lineage](../results/total_stream_encoder_equivalence_limit_20261101/DELIVERY_LINEAGE.json)
retains original delivery raw bytes and all delivered source blobs. No shared
IDEAS/README/AGENTS/map edit/build occurred.

Focused overlap checks found the unbuilt845/N4entry and the explicitly finite
850/observable-stack848context. The exact1051identifier was absent from the
checked IDEAS/map text; no claim of a new halting theorem or new cipher family
is made. No851/852science was read or awaited. Completed848/nextdue853is
preserved without claiming an automatic independent-cadence renewal for this
one-author theoretical extension. Preserve845partial,844failedpilot,
842reserve-stop and all prior qualifications.

Identical FULL entering states and common source prefixes yield literal wire
prefixes; a copied paragraph or shared p alone does not supply the tape/state.
No arbitrary-copy transport, flatness, full83occupancy, natural-source law,
mod101claim, weights/key bits, passive-family likelihood, Tier2or recovery
credit. The owner98%plus proven-equivalence gate remains unchanged and unused.
No Eye read/hash/reconstruction/fit, private fixture/historical answer, other-
clone write, package/download/game/Steam/login/contact/post, unrelated-process
inventory/intervention, system/power setting or event-log action occurred.

Six ranked follow-ups remain unstarted: a concrete consumer needing this
boundary; bounded-work-tape certificates; supplied finite observable quotient
verification; source-restricted equality; paid terminal-output framing; and
bit-cost analysis of a specified implementation. Rest this extension absent
a concrete consumer; no automatic infinite-program census or busy-beaver run.

NEXT: Identify a concrete finite-state certification claim whose conclusion changes when no explicit finite-state bound is supplied; otherwise leave this theoretical extension resting.
