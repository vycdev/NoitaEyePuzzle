# Independent two-stream decoding under arbitrary interleaving

**COMPLETED within the specified strong interface. No readable Eye text appeared
or was sought.** The general sharp bound is **N>=A0+A1+2**. All required frozen
controls, cold pilots, two full physical mutants, main, independent empty rebuild
and accounting gates passed. This is a synthetic theorem/construction validation,
not a family-level discrimination result or cadence renewal.

Step847, lane3, one author/executor, no subagents. Conservative start
**2026-11-01T18:13:00Z**; proof checkpoint18:19:14Z, within45minutes. Original
Git freeze **631ffe5880eb64c7f6b86dbc95f4586fb45edd09 at18:22:51Z**.
Science finished18:23:33Z; hard stop21:13:00Z and science cutoff20:43:00Z leave
the required final30minutes available for delivery. UTC elapsed is conservatively
awake time on the owner-described never-sleeping Mac. Every launched stage has
before/after [clock checkpoints](../results/independent_stream_interleaving_20261101/CLOCK.jsonl).

## What the theorem proves

Each stream has A_i unrestricted source letters and a deterministic, locally
injective, one-output immediate transducer. Its output AND next state depend
only on its own input history, with no other stream/state, global previous
output, clock, timing or schedule. Every pair of local histories can be jointly
prepared. Every finite interleaving is legal, including consecutive operations
of one stream. Global adjacent outputs must differ for every such input/schedule.

Under precisely those conditions the two reachable output ranges are disjoint.
If both can emit z, jointly prepare the witnessing local histories and schedule
those two operations consecutively. The first leaves the other's local rule
unchanged, so the wire emits zz. Product reachability supplies the state pair;
arbitrary switching supplies adjacency; schedule blindness preserves the second
output. Further, after any one output z from stream i, its A_i distinct next
same-stream choices must all exclude z. Thus its range needs A_i+1 labels and
the disjoint ranges together need A0+A1+2. The constructive cyclic encoder
attains equality, so this is a sharp bound, not an assumed obstruction.

Independent immediate subsequence decodability alone does **not** imply this
strong encoder interface. Unary streams can trivially invert their own source
while a global-feedback encoder toggles a shared wire label on N2, violating
the strong N4 price. Strictly alternating unary singleton palettes also use N2
but fail arbitrary same-stream runs. Broader coordinated, restricted-schedule,
buffered or constrained-source families remain unexcluded. The frozen
[full proof and boundaries](../results/independent_stream_interleaving_20261101/THEORY.md)
are independent of all finite tests.

## Encoder, inverse, copies and framing

For each disjoint ordered palette C_i, M_i>=A_i+1, maintain local coordinate
r_i. On local letter a, set r_i=(r_i+1+a) mod M_i, then emit C_i[r_i]. Given
only that stream's supplied reset/palette and subsequence, invert by
a=(j-r_i-1) mod M_i, accepting only a<A_i, then r_i=j. Reject a foreign label
or invalid increment semantically while retaining its row. Local injection and
exact re-encryption follow directly. Same-stream increments are nonzero;
cross-stream outputs use disjoint palettes. Therefore all schedules forbid
doubles, including arbitrary same-stream runs.

At reset0 choose the external global predecessor C0[0]. First voice0 differs
from it by a nonzero increment; first voice1 differs by disjointness. Empty
schedules have no first comparison; one-stream schedules of either voice are
valid. Entering-state fixtures instead use predecessor C0[r0]. The predecessor
is framing, not an extra emitted event or source character.

Copies specify the voice at every event AND each voice's local input list.
From entering states r and s, the copied outputs differ by the piecewise
palette translation C_i[j] -> C_i[j+s_i-r_i mod M_i]. This bijection preserves
the entire position-indexed equality partition. Different arbitrary schedules
are not the same labelled block; a match by (voice,local index) is a different
statement. Whole-rule naming changes must transport palettes/predecessors and
all rule coordinates/resets consistently; naming alone is not a matched null.

An emitted letter decodes at that global event, with zero additional output
events. Arbitrary schedules have no finite service/inter-emission bound: K
events of the other voice may intervene for every K, or a voice may starve
forever. This says nothing about wall time waiting for source arrivals. In the
prospectively fixed repeated83-event period (01)^41 then1, voice0's maximum
event-index gap is **3**, voice1's **2** (two/one intervening events). A finite
body has no promise of future service beyond its boundary.

A supplied arbitrary schedule is described side information, up to L literal
bits or log2 choose(L,n0) with counts supplied. A fixed periodic rule has no
fitted selection bits but still needs phase, timing and body framing. Known
palettes already reveal voice membership, the fixed-route leakage proved in
**step698, including41/42**; this is no new class statistic. Unknown naming,
palettes, resets and source names cost descriptions, not recovered bits; gauge-
equivalent parametrizations must not be double-counted. No flatness or full83-
label occupancy follows from the cyclic construction or its eight native traces.

## Frozen domain and full-size effects

The [protocol](../results/independent_stream_interleaving_20261101/PROTOCOL.md)
freezes four complete tiny cells (N,A0,A1,M0,M1): (4,1,1,2,2), (5,1,2,2,3),
(6,2,2,3,3), (7,2,3,3,4). Every labelled-letter word of global length0..4 is
included once, retaining both local indices. The counts are31+121+341+781=1274;
no redundant multiplication by schedule counts. Native N83 uses ONLY fixed
palettes0..40/41..82, A27 and30, each with the four requested recipes: empty,
single0:0, alternating four events, and the fixed83-event period with local kth
input k mod A. These eight add176 events to4706 tiny events: **1282 base traces
and4882 events/catalogue**.

The predeclared48 entering-state/copy fixtures add96 physical bodies /160 events,
including empty and nonempty zero-translation cases. No native entering-state
product was enumerated. Each catalogue has1330 rows /1378 bodies /5042 events.

|Full catalogue|Rows completing observer and final consumer|Bad base traces /1282|Bad rows including copies /1330|Expected result|
|---|---:|---:|---:|---|
|Cold pilot A|1330|0|0|PASS|
|Cold pilot B|1330|0|0|PASS|
|Inactive-state physical mutant|1330|1268|1308|FAIL detected|
|Overlapping-output physical mutant|1330|1206|1230|FAIL detected|
|Main A|1330|0|0|PASS|
|Empty independent main B|1330|0|0|PASS|

The inactive mutant also advances the inactive register by1+a. It produces1308
state failures and905 wrong decoded sources, retaining14 unaffected base traces.
Its first voice0 input0 in N4 emits1 but stores[1,1] instead of[1,0]; input
schedule01 emits[1,2] rather than[1,3] and the second local inverse rejects.
It need not create a global double to break the independent-stream interface.

The overlapping-output mutant maps every voice1 coordinate j to C0[j mod M0]
while retaining its declared C1 and all state rules. It produces1230 range/source
failures and742 rows with a predecessor/adjacent double, retaining76 unaffected
base traces. In N4, schedule01 with both inputs0 emits[1,1]; voice1's foreign-
palette inverse yields null, followed by semantic failures rather than exceptions.
Both full mutants regenerate the complete prescribed domain, including every
empty/unaffected row; full final consumers are valid and report the intended FAIL.

A separate small *legal local-transducer* witness uses identical toggle palettes
[0,1], unary alphabets and independent empty histories: schedule01 emits11,
with exact source inverses and just the no-double failure. Unlike the physical
range mutant, this fixture is legal under its declared local rules. It witnesses
the necessity premise; it excludes no general coordinated family.

## Controls and independent reconstruction

All **24/24 full-production control routes** behave as frozen: three ordinary/
transported/no-change PASS routes, one valid capped INCOMPLETE, and20 detected
fault routes. Five physical/access routes produce concrete semantic FAIL with
valid reporting: wrong step, supplied schedule, phase, reset, and the legal
overlapping-toggle witness. The other15 test local-index/recipe integrity,
omitted empty/copy rows, duplication, suppression, false verdicts, report record/
suffix/truncation, false bounded starvation, free schedule/naming, incorrect
period gap and cap/false-completion claims. Report/interface rejection is not
physical-law or family-power credit. The small controls do not replace the two
full-size physical mutant gates.

The route is constructor -> inverse/re-encryption -> semantic observer ->
decision -> COMPLETE Markdown -> ENTIRE strict parser -> separate C consumer.
Parsing finishes before recipe/oracle comparison. C recomputes every retained
physical row's source, state, range, re-encryption, no-double, translation and
equality checks, then recomputes the decision; it does not merely verify hashes.
Full faults retain invalid inverse results as values and finish every row.

A uses chronological local-register updates. B reconstructs direct local prefix
sums and first differences, with separate prefix re-encryption and observer;
it imports no A engine and reads no A output. C is separately written with
positional prefix formulas. B starts at absent output storage. For pilot and
main, both sides seal all five physical/semantic/decision/complete-report/C
streams before the pairwise comparison: **1483453 bytes/catalogue match exactly**.
See [pilot](../results/independent_stream_interleaving_20261101/PILOT_COMPARISON.json)
and [main](../results/independent_stream_interleaving_20261101/MAIN_COMPARISON.json).
The deterministic main repeats the frozen catalogue; it is not fresh-source
replication. One author knows the mathematical outcomes and shares recipes,
schema and renderer/parser. Algorithmic reconstruction is claimed; independent
humans, blindness and independent authored infrastructure are not.

## Resource gates, delivery and limits

Before any scientific worker the eight-catalogue-equivalent forecast reserves
**10256 base traces**, not the actual six-catalogue7692. It fits430 CPU seconds,
62000 observation visits and5400000 label charges. After cold pilots and mutants,
the [actual gate](../results/independent_stream_interleaving_20261101/ACTUAL_PREMAIN_FORECAST.json)
uses spent plus TWICE the two remaining catalogues plus delivery:345.737346 CPU,
39346 observations and4362933 labels, authorizing main. No impossible protocol
was launched and no reserve was retrospectively removed.

Metered science/controls: **25614 observation visits,2806815 conservative label
charges,30782 emitted events,108068 transitions,318911 prefix incidences,
64620 pair checks,0 graphs**. Production parser8197 rows /3053379 bytes;
delivery-only extraction reads7980 summary rows /578647 JSON bytes. Entire
delivery reserves are charged, giving **27614 observations,2906815 labels and
300 conservative inclusive CPU seconds**, below100000/6000000/600 caps. Full
[accounting](../results/independent_stream_interleaving_20261101/ACCOUNTING.md)
includes preparation, all attempts, controls, both cold routes, mutants, main,
rebuild, comparison and delivery. Ignored bulk191 files /9461928 bytes has a
[size/hash manifest](../results/independent_stream_interleaving_20261101/GENERATED_MANIFEST.json)
and [regeneration commands](../results/independent_stream_interleaving_20261101/REPRODUCE.md).
Run `node results/independent_stream_interleaving_20261101/compact847.mjs` to
regenerate only the compact delivery summary after the prescribed science.

All **8/8 owned children collected**: expected probe130, seven science children0;
no startup stall, relaunch, exception or helper left running. Absolute owner
Python-I-S-B through unchanged754 boot, entry markers/faulthandler, disabled
inherited alarms, task-local temp/cache and one-thread libraries were used.
No runtime/control/pilot/mutant/rebuild/accounting gate failed. The original
unsealed budget drafting correction and one harmless failed patch context are
retained in [preparation](../results/independent_stream_interleaving_20261101/PREPARATION.md).
All13 frozen source/boot pins still match; zero post-pilot scientific edits.

Only the owned note/results/pending847 paths were written. No shared ledger,
README, AGENTS, map edit/build, other pending or other-clone write, Eye read/
hash/reconstruction/fit, private fixture/historical-answer access, game/Steam/
login, download/install, contact/post, unrelated-process intervention, system/
power/event-log action occurred. Owner98%-plus-proven-equivalence gate unchanged
and unused. No natural-source null, likelihood, passive identifiability, family
weight/coverage, recovered bits, Tier2, recovery or cadence credit. Cadence last
earned837, due842, remains overdue. Preserve810miss;822PILOT_TOO_SLOW;823/824native
aggregateNOT_RUN;8271188vs1494;829original failure/prepilot repair/six-new scope;
834shared_split exception/no later physical pair-law credit;835ALIAS_SCOPED/
QUALIFIED_PARTIAL;838FAILED_REQUIRED_PILOT;840initial POST failure/reseal/guard
failures;841external framing/nonconcatenation;842REQUIRED_RESERVE_BLOCK/component-
label miss/no main/no cadence;843paid three-label framed interface;844FAILED_REQUIRED_
PILOT/18copy-ID mismatches/no mutants/main. No845/846 dependency was used.

Ranked unbuilt follow-ups, all rested:1 minimal shared encoder feedback that beats
the bound while preserving independent multi-letter inversion;2 exact price for
a specified restricted schedule language;3 state-dependent palette transport
with copied-block covariance;4 constrained-source-grammar disjointness;5 service
guarantees under a specified arrival model;6 passive hidden-palette identifiability
with a new frozen family-level consumer. None started.

NEXT: Characterize the smallest shared-feedback interface that beats the strong
two-stream alphabet bound while retaining independent multi-letter subsequence inversion.
