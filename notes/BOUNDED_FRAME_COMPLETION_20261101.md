# Bounded physical frame completion — step826, lane3

**PHASE_CRITERION_COMPLETE / BOUNDED_ORACLE_VALIDATED /
SOURCE_FRAME_TRANSPORT_ONLY.** The complete frozen synthetic domain, cold pilot,
validation and separate empty-storage rebuild passed. No readable Eye text
appeared or was sought; no Eye input, equality pattern, hash, reconstruction,
fitted phase or recovered bit was used. This is the first changed-algorithm
retry. **Step822 remains PILOT_TOO_SLOW and primary-only under its original
protocol**, with its capped117.431CPU/120.425wall attempt preserved. This run
provides no independent cadence credit or retrospective822 repair;824/825 were
not used.

Start2026-11-01T12:10:40Z; science finished12:17:07Z. Hard deadline15:10:40Z;
science cutoff14:40:40Z reserved final30minutes. Proof preceded numerical work;
controls and whole cold pilot finished within their30minute allowance. All
elapsed UTC is charged awake. [Stage checkpoints](../results/bounded_frame_completion_20261101/CHECKPOINTS.jsonl)
record clocks and seals. Owned paths are this report,
results/bounded_frame_completion_20261101/ and pending826 only. No shared ledger,
README, map or AGENTS changes; other clones and historical artifacts unchanged.

## The bounded construction

For a contiguous fragment of length L at phase s, allocate its F intersected
physical N-slot frames (one unconstrained frame for an empty fragment). Scan
ALL fixed assignments in ALL frames using direct label-indexed arrays, recording
every duplicate label against its first occurrence. Check every observed
adjacent pair before filling ANY unassigned slot. A conflict emits an actual
equal-site impossibility certificate, with adjacency taking canonical priority.

Otherwise put each frame's sorted missing labels in its empty slots in order.
Every boundary between two intersected frames has both endpoints observed:
the interval is contiguous, so a missing prefix/suffix cannot alter an internal
boundary. Thus there is no completion coupling between frames. Add two full
guard permutations with endpoints different from the completed core endpoints;
the guards can repeat outward indefinitely. Empty and one-frame fragments have
no internal coupling. This proves both acceptance and rejection, rather than
using a successful search as the sufficiency argument.

Time and space per phase are O(L+FN+N), including the emitted witness, with
FN<=L+2N. All N phases therefore cost O(N(L+N)) time/output words, with
O(L+N) streaming workspace; retained JSON additionally charges integer byte
widths. Physical sorting checks and serialization/hashing CPU are fully measured.
The explicit loop-work bound is20*(L+FN+3N+F+1); no product of permutations is
enumerated. [Full pre-outcome proof](../results/bounded_frame_completion_20261101/PROOFS.md).

For N83_TRIPLE_ONE_CUT=01010,phase81, the second frame fixes0,1,2 to0,1,0.
Sites2,4 contradict its inventory. The new implementation rejects in **341
counted operations, zero missing-label placements**, below8460, without filling
the81 free first-frame slots. Every inconsistent-later-frame variant has the
same preflight bound2FN+L+max(0,L-1), regardless of the free prefix. Instrumented
guards reject both preflight bypass and entry into candidate permutation search;
no factorial work was attempted. [Operation control](../results/bounded_frame_completion_20261101/OPERATION_CONTROL.json).

## Freeze, controls and full-domain evidence

Original pre-outcome Git freeze **bf45b606c38652338a75ed96449d5c2cae2ad6c4**
contains the proof/protocol, immutable recipes, circular-arc primary recognizer,
physical assignment observer, independent PF rank/unrank implementations and
production finalizer/renderer/parser/consumer/fault recipes. Frozen scientific
sources remain byte-identical; there were **zero repairs or failed new attempts**.
Later delivery code only accounts, pins and summarizes existing sealed outputs.
[Pins](../results/bounded_frame_completion_20261101/FROZEN_PINS.json) and the raw
original commit object preserve provenance through any clean rebase.

The recipes are byte-identical to822's cases source; no822 ignored bulk or
primary-only answers were imported. Each catalogue contains every no-double N3
word through length9 and N4 word through length7, plus the ten named algebraic
N83 fragments and seven supplied-key PF examples including two native witnesses.
All rejected phases remain in the sealed table.

|Domain|Word rows|Phase rows|Accepted|Rejected|
|---|---:|---:|---:|---:|
|N3, lengths0..9|1534|4602|1260|3342|
|N4, lengths0..7|4373|17492|4280|13212|
|Ten N83 fragments|10|830|500|330|
|Each complete catalogue|5917|22924|6040|16884|

These newly validated numbers were computed from this run's rows. Native
fixtures are algebraic examples, not exhaustive native coverage or a power
estimate. Full phase lists, including rejections, are in ignored sealed semantic
tables, with committed hashes and regeneration commands.

Before pilot, **23/23 report-route fault controls** detected in-frame repeats,
inconsistent common cuts, third occurrences, strict/weak endpoints, reset/crop
confusion, boundary doubles, impossible later frames, invalid guards, unaligned
bits called aligned, naming errors, omitted rejected phases/words, cap-as-complete,
suppressed disagreement, altered counts/report cases/decisions, duplicate recipes
and invalid physical witnesses. Both operation guards also detected their faults.
Legal relabelling and legitimate edge-frame extension were **NO_CHANGE** and
earned no sensitivity credit. Mutated reports were re-sealed, so stale hashes
did not supply the detections. Every fault used the production pipeline and
independent expected physical rows. [Controls](../results/bounded_frame_completion_20261101/CONTROLS.json).

The cold pilot completed BOTH22924phase routes and the identical consumer/report
chain in **8.756065 inclusive supervised CPU seconds**. False completeness,
false arbitrary-bit transport, omitted-report and altered-report claims were
all rejected. The measured factor-two full-run/rebuild/delivery forecast was
**389.994518CPU seconds**, below600, and the wall forecast passed before main.
[Pilot](../results/bounded_frame_completion_20261101/PILOT.json),
[prospective budget gate](../results/bounded_frame_completion_20261101/BUDGET_GATE.json).

Validation A and independent rebuild B then repeated the ENTIRE domain.
Rebuild storage was absent at entry; B read no A output and sealed all physical
witnesses/rejections plus semantic, decision and report bytes before comparison.
Both consumers passed. The three files were identical across pilot, validation
and rebuild: **2,928,072 semantic bytes +498,315 decision bytes +498,377 report
bytes =3,924,764 bytes per catalogue**, excluding seals. No missing/capped case
was supplied from historical counts. [Rebuild receipt](../results/bounded_frame_completion_20261101/REBUILD.json).

Algorithmic independence is explicit: primary feasibility uses consecutive-repeat
circular cut distances; observer feasibility builds actual physical assignments
without calling that formula or importing the primary. Recipes, serialization
and physical checks are shared, and this is one author, not independent human
review. All accepted assignments and guards are physically checked; every
rejection has an equal-site local contradiction.

## Supplied-key transport and its limit

All seven PF examples independently rank/unrank and exactly re-encrypt on each
route. Across controls and four catalogues,70 transport-example executions give
**140 supplied-key body round trips**. They authenticate source-frame aligned
transport under identity/reversal naming and the explicit native unaligned-bit
envelope counterexample. No unknown key was recovered.

With carried relative last-coordinate sums t_j, frame j emits
p+t_(j-1)+P_rj. Identical ordered COMPLETE source frames therefore transport by
one global translation; a fixed naming conjugates it. Crops of those already
identical aligned output sequences inherit the translation. Any two single
all-distinct output frames are isomorphic, so a single frame does not identify
the source. The legal rank sequences[0,0] and[0,1] share the unaligned bit
interval[1,k+1), yet their two-frame output envelopes admit no global relabelling.
This is checked at N83,k413. **413bits/83labels and external framing remain
fully charged.** Broad inventory membership is necessary, not sufficient, for
the restricted rank codebook.

Symbolically, N83 lengths25..34 permit at most one internal cut: every repeated
span must share it, no label occurs three times, and no adjacent double is legal.
Reset0 instead makes an early window wholly inside frame0 all-distinct. For
lengths98..136, one or two cuts83 apart induce at most three frames; all labels
must satisfy ONE phase and each frame's inventory. Multiplicity<=3 alone does
not suffice. These are length-range obligations, not Eye-pattern observations.
There is no natural-source frequency, family-power or actual-input claim.

## Work, preservation and delivery

Exactly **four catalogues +249 literal phase calls =91,945 phase calls**; no
post-outcome shrinking. The two physical catalogues consumed3,460,478 instrumented
oracle loop-work units; control accounting adds17,054, giving **3,477,532 total**,
below the accumulated44,608,120 bound. Primary arc scans total431,614. The largest
catalogue phase used1825 oracle work units. Across recognition routes1,098,502
physical witness labels were emitted; candidate permutations enumerated:0.
These count defined algorithmic work units, not CPU instructions. Validator,
PF arithmetic, hash, report/parser and all delivery work are charged in CPU.
[Work accounting](../results/bounded_frame_completion_20261101/WORK_ACCOUNTING.json).

At the delivery checkpoint, supervised inclusive CPU was14.325817s; preparation
and administration increased the measured total to15.259995s and the conservative
charged total to163.259995s, including120s preparation/delivery reserve and
per-launch tails. The final runtime receipt includes artifact-check and delivery
updates. All **10/10 own worker handles were collected**, with zero descendants,
startup stalls or relaunches. Interruption forwarding and collection passed.
Rebuild ended12:17:05.437359Z before comparison started12:17:05.549727Z; workers
were serial. No process inventory or unrelated process action occurred.
[Runtime](../results/bounded_frame_completion_20261101/RUNTIME_SUMMARY.json).

Bulk is ignored (31,889,908 bytes at initial complete-manifest checkpoint),
with [size/hash manifest](../results/bounded_frame_completion_20261101/GENERATED_MANIFEST.json)
and [exact regeneration instructions](../results/bounded_frame_completion_20261101/REPRODUCE.md).
No private fixture, historical answer, game/Steam/login, external post/contact,
download/install, settings/power/event-log access occurred. Recovery gate unchanged
and unused; zero automatic family points, recovered bits or unknown-key credit.
The staged artifact-budget check passed (50,114 new results bytes at that check,
largest22,695); the final runtime checkpoint measured16.402542CPU seconds and
conservatively charged170.402542, including delivery/tail allowances. Only owned
files are staged for commit and push; low-thread Git disables automatic
maintenance/gc. Lane1 receives pending826 for ledger folding.

## Ranked unbuilt work — none started

1. Implement and independently audit the O(L+N) all-phase circular-difference-array
   recognizer, retaining complete certificates and this immutable synthetic domain.
2. Specify fixed neighboring context for an internal crop and prove its additional
   endpoint constraints with an independent physical matching observer.
3. Characterize rank-restricted edge-frame completion with entering coordinates
   supplied, separating unused-rank rejection from broad inventory membership.
4. Classify different multi-frame rank sequences sharing one global equality
   partition, explicitly excluding single-frame source-equality inference.
5. Derive minimal common-phase contradiction certificates from cyclic arc
   intersections and validate their minimality on tiny finite examples.
6. Draft a prospective symbolic framing prediction with source/reset/crop
   provenance and restricted-rank obligations; perform no actual-input test.
