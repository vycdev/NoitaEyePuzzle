# Permutation inventories and one common phase — step822

**PILOT_TOO_SLOW.** The quantified inventory criterion and source-frame transport
theorems are proved, but the frozen independent completion pilot capped. Complete
independent finite validation, pilot claim sensitivity and main/rebuild are
**UNKNOWN / not completed**. No readable Eye text appeared or was sought; no Eye
input, equality pattern, hash, detector output or recovered bit was used.

Start2026-11-01T11:22:44Z; science stopped11:34:33Z. Hard awake deadline14:22:44Z,
science cutoff13:52:44Z, final30minutes reserved. This Mac's elapsed UTC is charged
awake. One serial scientific worker and its supervisor, single-thread libraries.
All owned work is confined to this report, pending822 and
[the task results](../results/permutation_frame_phase_contract_20261101/).
Shared ledgers, map, README and AGENTS were not edited. Owner98%-plus-proven-
equivalence gate remains unchanged and unused. Zero family points, recovered
bits, unknown-key recovery credit or actual-input authorization.

## Exact family-level statement

For every N>=3, a finite word w has phase s when observed position i occupies
slot s+i in a concatenation of N-label permutation frames. The broad family
allows every permutation, requires unequal boundary endpoints, and permits
arbitrary extension. It is broader than820's PF rank codebook.

**Sound and complete criterion:** a phase is feasible exactly when every induced
frame segment is all-distinct and every adjacent observed pair differs. Complete
the incomplete first/last frames with their missing labels. Boundaries between
these intersected frames already have both endpoints observed, so no completion
can introduce another boundary obstruction. Add exterior guard permutations
ending/starting differently from the completed endpoint; repeat each guard
outwards. This proves two-sided extension for every N>=3, without an unproved
partial-frame proviso. Empty words also extend. Accepting certificates contain
the physical completed chain and guards; rejecting certificates contain an
adjacent equal pair or equal pair inside one induced frame.

For L<=N, any multiplicity>=3 is impossible. Otherwise each repeated label's
two occurrences i_a<j_a must straddle the SAME cut c:

    max_a(i_a+1) <= c <= min_a(j_a),       s=N-c.

Adjacent doubles remain forbidden even if split across a boundary. With at
least one repeated label the exact feasible-phase count is
max(0,min_a j_a-max_a i_a); all-distinct or empty words admit all N phases.
This includes the strict-left/weak-right endpoint distinction. Different
matching blocks cannot choose independent cuts.

For longer words, test EVERY induced frame. Equivalently each consecutive
equal-label pair i<j of distance<N requires phase in the cyclic arc
{(-b)mod N:i<b<=j}; greater distances impose no same-frame constraint. Intersect
all these arcs globally and prohibit doubles. The proof gives O(L+N+E) phase
recognition with circular difference arrays, where E is the equality list size;
a linear consecutive-occurrence list suffices. The frozen straightforward
implementation instead costs O(NL+E), plus explicit certificates of total
O(A*(L+4N)) for A feasible phases. These are proofs for all N>=3, not inferences
from tiny enumerations. Full details: [frozen proof](../results/permutation_frame_phase_contract_20261101/PROOFS.md).

Reset-aligned inventory means s=0. The broad inventory definition alone has no
virtual predecessor; actual PF additionally supplies previous coordinate0 at
body reset and checks the first emitted label against it. Arbitrary fragments
have ONE common unknown phase for the entire fragment. An internally cropped
codeword inherits its original frame origin; known context/codebook ranks can
impose additional conditions. Broad membership is necessary, never sufficient,
for the restricted codebook. No truncation, padding or fitted per-block phase
repairs820's external framing.

## Actual PF transport and its limit

Let P_r be820's cyclic-suffix-ranked relative permutation. For ordered source
frames R=(r_1,...,r_m), entering p, define t_0=0 and
t_j=t_(j-1)+P_(r_j)[N-1] moduloN. Output position i of frame j is
p+t_(j-1)+P_(r_j)[i]. Induction through the carried previous coordinate proves
this for every legal sequence and N>=3.

Identical ordered COMPLETE k-bit source frames therefore produce ONE global
translation x->x+(q-p), regardless of entering coordinates. A fixed naming h
conjugates this bijection. Identically positioned symbol crops of these already
identical aligned frame sequences inherit it. Equal output length or all-distinct
inventory does not imply source-frame equality; any two single output frames
are isomorphic. For two different sequences, the bijection determined by the
first output frames must map every later output too; this is an exact iff test,
not a source-equality inference.

Explicit universal failure witness for arbitrary copied source bits: compare
legal ranks[0,0] with[0,1], reset0. Their unaligned bit intervals[1,k+1) are the
same k zeros (k>=2 for every N>=3). Their first output frames are literally the
same complete tour, forcing any global output relabelling to identity. Their
second frames differ in the last two labels. Hence their two-frame envelopes
have no global relabelling. This is also a native N83/k413 witness. PF has no
canonical N-label output corresponding to an unaligned k-bit interval; the
two-frame envelope is stated explicitly. Aligned frame transport is not
arbitrary natural copied-passage transport. The413bits/83labels rate and external
rank framing are fully charged, unchanged from820.

## Frozen implementation, controls and the preserved pilot failure

Original Git freeze **90e293af** preceded all controls and numerical outcomes.
It contains proof, protocol, literal recipes, primary recognizer, independent
frame-completion oracle, two PF rank/unrank implementations and the actual
finalizer/renderer/parser/consumer. All eight frozen scientific/runtime files
remain byte-unchanged. No post-pilot scientific repair or regrading occurred.
The later delivery helper only records the stop, receipts, hashes and budget.

The domain was1534 no-double words over3 labels through length9 and4373 over4
through length7, every phase including rejections: **22094 tiny word/phase
checks per implementation**. Ten prospectively named algebraic N83 fragment
recipes add830. Two native transport witnesses bring the whole native menu to
12 recipes, each <=166 output labels. Each planned catalogue has5917 word rows,
22924 phases and7 supplied-key transport rows. Four whole catalogues plus70
literal control phase calls would total **91766**, including repeats. No
post-outcome shrinking was used.

All **20 isolated fault controls were detected** through the production chain;
the legal relabelling companion was **NO_CHANGE**. Controls cover within-frame
repeats, inconsistent cuts, third occurrence, endpoints, reset confusion,
boundary doubles, impossible partial completion, unaligned bits, invalid naming,
dropped rejected phase/word, cap, suppressed disagreement, altered counts/report,
duplicate case and bad physical witness. These are contract fault injections
against an independent literal reconstruction, not population-power evidence.
All7 literal PF examples were independently rank/unrank replayed and re-encrypted
on that control route. [Controls](../results/permutation_frame_phase_contract_20261101/CONTROLS.json).

The primary cold pilot sealed all22924 phase results in0.659 child CPU seconds.
Its self-reported catalogue is **UNVALIDATED_PRIMARY_ONLY**: N3 accepted1260/4602
phases, N4 accepted4280/17492, and native fixtures500/830. These numbers earn no
independent validation credit. The original generated primary report's internal
PHASE_CRITERION_COMPLETE string is its provisional finalizer output, not this
task's final status. [Primary-only summary](../results/permutation_frame_phase_contract_20261101/PRIMARY_UNVALIDATED.json).

The independent oracle used117.431044 child CPU seconds, hit its frozen120-wall-
second watchdog at120.424829s, was killed with SIGKILL, and was collected. It
never sealed semantic/report outputs. Its exact completed phase count is UNKNOWN;
unsealed in-memory work is not credited. **Pilot false-claim sensitivity,
complete tiny/native independent validation and main/rebuild did not run to
completion.** The literal dropped/altered-report controls passed before pilot,
but they do not substitute for the missing full-domain pilot comparison.

Static code inspection identifies the unbounded search defect without running
another scientific attempt: for N83_TRIPLE_ONE_CUT, word01010 at phase81, the
first partial frame fixes slots81,82 to0,1, admitting81! permutations. The next
frame fixes0,1,2 to0,1,0 and has no completion. The depth-first chain generator
may enumerate every first-frame completion before reporting that later conflict.
There is no progress receipt proving the killed process's exact location; this
is a proved pathological path in the frozen code, not an observed stack trace.
The declared case-count bound fit, but a usable cold-oracle cost bound did not.
The algorithm was not repaired after this outcome.

At stop the inclusive supervised CPU was119.020807s; already-incomplete pilot
cost makes the frozen factor-two forecast lower bound **1043.516562CPU seconds**,
above600. Accordingly **PILOT_TOO_SLOW is binding before main**. No missing output
was replaced with a rejection or passed phase, and no failed attempt was removed.
[Pilot stop](../results/permutation_frame_phase_contract_20261101/PILOT.json),
[budget stop](../results/permutation_frame_phase_contract_20261101/BUDGET_GATE.json).

## Symbolic implications only

For N83 and lengths25..34, a reset-aligned early window wholly inside frame0
must contain no repeat at all. An early within-frame repeat would falsify that
reset-aligned inventory law. With unknown phase, the repeat is permitted only
when all repeated-label pairs straddle one common cut, multiplicity<=2, without
doubles. That changes the falsifier. Restricted PF rank legality can reject
additional words that pass this broad-family criterion.

For lengths98..136, reset0 has an internal cut at83. Unknown phase has one or
two internal cuts exactly83 apart and at most three intersected frames. A label
can occur at most three times, with each occurrence in a different frame; all
labels must satisfy the same phase. Multiplicity bounds alone are insufficient.
These are symbolic length-range statements, not claims about any Eye pattern.

Flat aggregate counts by themselves impose no matching-block geometry. The
stronger hypothesis of FULL INVENTORY AT EVERY FIXED FRAME does impose this
family-level observable obligation. A later known-data prediction would need
predeclared body origins/crop offsets or a single justified unknown phase per
fragment, complete equality constraints, and the restricted rank/entering-state
obligations. None is tested here. There is no natural-source probability, new
null, empirical comparison, readiness or power claim; tasks821/823 are untouched.

## Ranked unbuilt work (none started)

1. Prove a small worst-case bound for an independent physical completion oracle,
   freeze it in a new task, then repeat the entire controls/pilot/rebuild domain.
   Resolve impossible downstream frames before enumerating factorially many
   prefixes; preserve this failed run and prohibit inherited validation credit.
2. Implement and independently audit the linear circular-arc phase recognizer,
   using the existing theorem rather than enlarging the model.
3. Specify fixed neighboring context for internally cropped codewords and prove
   the additional endpoint/rank-extension conditions.
4. Characterize when different multi-frame rank sequences have the same global
   equality partition, without treating single-frame inventories as rank evidence.
5. Draft a genuinely prospective known-data framing prediction, including the
   source/reset/crop provenance and which full equality obligations would be new.
6. Determine additional membership restrictions from PF's unused permutation
   ranks, with framing and previous coordinate supplied; no actual-input fit.

Runtime and preservation: unchanged754 absolute bootstrap, non-login pipes,
first-statement markers, faulthandler, disabled inherited alarms and task-local
temp/cache. Own-handle interruption forwarding/collection passed. All **4/4 own
worker children collected**, zero descendants by construction, zero startup
stalls/relaunches; no process inventory. Final measured/charged CPU is recorded
in [runtime summary](../results/permutation_frame_phase_contract_20261101/RUNTIME_SUMMARY.json),
including the capped attempt, preparation/delivery allowances and launch tails.
At artifact-check completion these were119.837727 measured /253.837727 charged
CPU seconds, below600. The staged artifact check passed (36,356 new results
bytes at that check; frozen source was already committed).
Bulk stays ignored with [sizes/hashes](../results/permutation_frame_phase_contract_20261101/GENERATED_MANIFEST.json)
and [regeneration instructions](../results/permutation_frame_phase_contract_20261101/REPRODUCE.md).
Artifact check and low-thread commit/push finish delivery under the same cap.
The first push was rejected by concurrent work; clean rebase changed the freeze
commit to5b2615dc and delivery commit to0e088f66. All eight frozen files compare
byte-identically to the original freeze, whose raw commit object and pins are
preserved. [Rebase provenance](../results/permutation_frame_phase_contract_20261101/REBASE_PROVENANCE.json).
