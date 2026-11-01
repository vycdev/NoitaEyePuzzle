# Framed causal correction stream and final-output delay

**COMPLETE within the frozen synthetic scope. No readable Eye text appeared or
was sought.** The proposed stateful law has no clean-wire doubles, is injective,
and corrects every unrestricted single substitution in an arbitrary finite
stream. More strongly, it corrects one substitution in **each known cell**.
Its price is three transmitted labels per source symbol, supplied naming,
external phase/body framing and two final outputs after the immediate branch
label. This is neither a high-rate nor an Eye-compatible-length assertion.

Step843, lane2, new1040/841-U1. Start **2026-11-01T17:25:05Z**;
paper checkpoint17:35:32Z, original pre-outcome Git freeze
**9e2cdc7894854ffcde06213e487dd4b09229e27b at17:36:39Z**.
Controls17:36:50–54Z; cold full A/B pilot17:36:54–56Z; full physical mutants
17:36:56–57Z; authorizing forecast17:36:57.605588Z; main/rebuild17:36:57–59Z.
Science finished17:36:59.106479Z. The hard deadline20:25:05Z and science
cutoff19:55:05Z reserve the final30minutes for delivery; every stage has before/
after UTC and a collected exit. Paper finished within45minutes, before outcomes.
There were **no scientific repairs, unexpected failures, stalls or relaunches**.

The [paper](../results/causal_correction_stream_20261101/PROOF.md),
[protocol](../results/causal_correction_stream_20261101/PROTOCOL.md),
[original pins](../results/causal_correction_stream_20261101/FROZEN_PINS.json),
[raw freeze commit](../results/causal_correction_stream_20261101/ORIGINAL_FREEZE_COMMIT.txt)
and [Git source blobs](../results/causal_correction_stream_20261101/ORIGINAL_SOURCE_BLOBS.txt)
preserve the pre-outcome commitments through delivery rebases.

## Construction and arbitrary-length proof

For every N>A>=2, source letters a in0..A-1 and reset p=0, a cell emits

    c_j = (p + 1 + a + j*A) mod N, j=0,1,2; next p=c_2.

Inside a cell adjacent labels differ by A mod N. At a boundary the next first
label differs from the preceding final label by1+a, in1..A<N. The same
argument handles reset. Epsilon has zero outputs and satisfies the property
vacuously. Corrupted received wires are unrestricted and may contain doubles.

Given correct p, compute residues `(y_j-p-1-j*A) mod N`. Accept only a unique
two-of-three residue in0..A-1. At most one substitution leaves at least two
true residues, so the recovered a is correct. Reconstruct its entire cell and
update from **corrected c_2**, never received c_2. Induction starts at reset0
and repeats at every cell. It proves the stronger cellwise guarantee for every
finite length, including errors at first outputs, cell ends and the final
output; the finite examples below do not substitute for the induction.

Any clean coordinate determines a with known p, proving injection cell by
cell. At the first source divergence p agrees and all three emitted labels
differ, so distinct equal-length full codewords have distance at least3.
Different source lengths have different wire lengths, and epsilon remains real.
There is no native source or source-pair enumeration.

Two prospectively fixed tiny cells demonstrate the limit: N3/A2 and N4/A3,
true a=0, reset0, with the first two coordinates replaced by a=1's coordinates.
Both decode to1 and lie one label from that alternative clean cell, while
being two labels from the true cell. **2/2 miscorrect**, as predicted outside
the promised channel. No arbitrary two-error correction is claimed. A separate
fixed three-cell example with errors at positions0,5,8 corrects all three cells.

## Final-output necessity and paid interface

After a last-source branch, fix a common remaining schedule and the same
boundary/length side information for two possible source letters. If t
transmitted positions remain, the completed codewords differ in at most t.
Unrestricted radius-one balls require distance at least3, including hybrids
that are invalid clean wires. Hence t>=3. If the immediate branch label is
one of them, at least **two further final positions** must remain. This is a
schedule-relative necessity; it is not applied to valid-only received wires,
branch-dependent length side channels, other schedules, or global optimality.

For L letters this construction sends exactly3L labels, including zero for
epsilon. Information rate is log2(A)/3 bits per label; decoding releases each
letter after the third cell observation, two outputs after its branch label.
Phase modulo3 and body boundary or supplied length are external. No delimiter
is transmitted or claimed free; no self-framing/self-delimiting result is made.
Supplied source names and a complete coordinate chart are not recovered keys.
An arbitrary fitted wire/source naming would require descriptions up to
log2(N!) and log2(A!) bits; no such fitting occurs.

Sufficient finite control-state bounds are N(1+3A) for the encoder and
N(1+N+N^2) for a decoder holding p and up to two residues. The third residue
and emitted output are transient. These bounds are not memory minima. Logs
and whole-report storage belong to the experiment, not streaming decoder state.
This is a variable output rate, not an immediate one-label/source cipher.

## Frozen finite catalogues and reconstruction

Every source receives its no-change event and every actual position/label
substitution. Invalid received words are retained rather than projected away.

|Domain|Source words|Physical observations per full catalogue|
|---|---:|---:|
|N3/A2, all lengths0..3|15|219|
|N4/A3, all lengths0..3|40|958|
|N83/A27, only epsilon,(0),(0,26),(0,26,0,26)|4|1726|
|N83/A30, only epsilon,(0),(0,29),(0,29,0,29)|4|1726|
|Total|63|4629|

The formula is `sum A^l*(1+3*l*(N-1))` on tiny domains and
`1+247+493+985` for each native alphabet. There are40680 received-coordinate
occurrences per full catalogue. Each lawful catalogue corrects **4629/4629**,
including4566 actual substitutions,63 no-change events,4 empty bodies and759
invalid received wires. It includes637 first-output errors,1522 cell-end errors
and637 final-output errors. These categories overlap and are not independent
samples. Received distances are0 for63 and1 for4566; corrupted received wires
are not required to re-encrypt. Corrected sources and reconstructed clean
wires are separate outputs and the clean reconstruction re-encrypts exactly.

A constructs chronological stateful cells and decodes by residue majority.
B constructs the wire from modular cumulative source increments, and uses
pair-consistent candidate codewords checked against the received cell. These
are three positional pairs, not native source-pair enumeration. A separate C
consumer uses direct prefix-sum formulas to check the clean law, every physical
error, decoded source, every recovered prefix/state, clean re-encryption,
received-wire distance, cost and decision.

Four lawful catalogues—cold A/B and main A/absent-storage B—give18516 correct
observations. Each B starts with absent storage and receives no A path. All
eight wire/error/decoded/state/cost/decision/entire-report/consumer streams are
sealed before cross-route comparison. Main A/B agree on **1968821 bytes**,
including the entire904366-byte Markdown report. The parser consumes the full
actual report before C opens expected source definitions. Decoder signatures
accept only received labels, parameters and supplied naming; candidates are
sealed before oracle comparison. One author and shared domain definitions,
schema, naming helper, fault plumbing, renderer and C consumer limit the
independence claim to algorithmic reconstruction, not human independence or a
new blind cohort. No primary output is read by B before its final seals.

## Controls, full mutants and main authorization

Every control uses production constructor -> semantic observer -> decision ->
complete Markdown renderer -> entire parser -> separate final consumer.
**12/12 small faults detected;6/6 lawful/limitation routes passed.** Faults
cover wrong phase, dropped final output, omitted empty/no-change/invalid rows,
false rate/delay, acceptance without a unique residue candidate, upper/lower
bound confusion, altered full report/verdict and cap-as-exact. Legal identity
and whole-rule reversal include reset and every rule coordinate. Genuine
empty/no-change/zero-distance cases pass; an honest two-observation output cap
passes as **INCOMPLETE**, with no completed-science credit. It still charges
all67 constructor attempts, since the cap is on decoded/reported observations.
The two-error limitations and the all-distinct-residue rejection are separate
announced channels. No-change success and naming are not matched noise nulls.

Both predeclared physical mutants regenerate **all4629** observations and
finish every semantic row, retaining all63 no-change and4 empty rows:

|Regenerated decoder law|Source failures|Corrected observations|Mechanism evidence|
|---|---:|---:|---|
|Update p from received final label|885|3744|All885 retained observations with an end-of-cell error and later cell show downstream propagation;1522 corrected-state failures|
|Omit previous-state offset, using p=0 in each cell|3882|747|6031 prefix-state failures; no-change/later-cell observations retained|

These are mechanism detections, not exceptions, hash failures or schema
rejections. Missing rows, false cost/bounds, altered reports/verdicts and cap
claims earn interface/integrity credit only. The cold A/B pilot corrected all
observations and matched every stream; both physical mutants then demonstrated
their prescribed effects through C before main was authorized. There were no
weak/failed controls, pilots or rebuilds and no pre/post-pilot scientific repair.

The sealed [authorizing forecast](../results/causal_correction_stream_20261101/AUTHORIZING_FORECAST.json)
used spent + twice remaining(main A+B) + delivery:37975 observations,
5549317 label charges,122040 candidate-coordinate pair checks,386149
transition/incidence charges,233811 parser/consumer checks, graph0,
110525823 bytes and254.535793 CPU seconds. Every cap passed before main.

## Inclusive accounting and delivery

Actual physical/source observation occurrences are **28717**:27774 for four
lawful full catalogues plus two full mutants, and943 small/control constructor
attempts, including dropped and capped rows. No source word is double-counted
in addition to its no-change event. The [accounting receipt](../results/causal_correction_stream_20261101/DELIVERY_ACCOUNTING.json)
records4021917 semantic emitted/checked label-coordinate charges;100000 delivery
reserve gives **4121917<6000000**. Labels are charged at coordinate construction,
transformation, physical observation, decoder, full parser and consumer passes;
identity list/storage copies are bytes rather than repeated coordinate transforms.
Actual transitions/incidences213045 plus100000 reserve give313045; candidate
position-pair checks81360; graph0; parser/consumer168789 plus10000 reserve give
178789. These are distinct work counters, not interchangeable sample sizes.
Bytes43796926 plus50000000 delivery reserve give93796926<300000000.

Measured supervisor/child CPU is6.149170 seconds. Preparation/admin/tooling/
delivery reserve200,25 launch-tail seconds and20 extra delivery seconds give
251.149170; round conservatively to **260 inclusive CPU seconds**, below600.
This includes preparation, every control, both pilots/mutants, main/rebuild,
manifest/receipt handling and delivery, rather than only successful main time.
All **25/25 supervised worker/probe children were collected**; both supervisors
also exited0. The fresh own-handle SIGINT forwarding/collection probe exited130
as intended. No helper remains; no startup stall, relaunch or package install.

Absolute Python-I-S-B through unchanged754boot, non-login pipes, entry markers,
faulthandler, disabled inherited alarms, task-local temporary/cache paths and
one-thread libraries were used. One serial scientific worker ran at a time.
Bulk11990407 bytes is ignored with [size/hash manifest](../results/causal_correction_stream_20261101/GENERATED_MANIFEST.json)
and [exact regeneration commands](../results/causal_correction_stream_20261101/REPRODUCE.md).
Frozen scientific/proof/protocol files remain byte-identical to the original
freeze. Delivery runs staged artifact-budget/whitespace checks and pushes only
owned results/note/pending paths; shared ledger/map/README/AGENTS stay untouched.

## Unstarted questions and historical limits

Ranked unbuilt questions, none started:

|Rank|Agent-only question|Unpaid obligation|
|---|---|---|
|1|Identify a concrete cipher-family consumer needing this framed correction interface.|Show the family uses the paid three-label schedule before extending coding work.|
|2|Unknown-phase substitution synchronization.|Prove framing recovery and charge its metadata/outputs.|
|3|Deletion/insertion framing.|New channel and length/termination proof.|
|4|Tight memory lower bounds under this fixed interface.|Sufficient finite-state bounds are not minima.|
|5|Branch-dependent termination side information.|Charge length/boundary information explicitly.|
|6|Finite-block high-rate encoding and bounded decoding.|No achievability from upper bounds or automatic tuning.|

This is the third841/842/843 coding-related step with distinct questions.
**Rest coding extensions after delivery absent a concrete family consumer.**
842/844 outputs were neither read nor awaited. EOF, occupancy and old
checksum/mod101 lines remain rested. No new family coverage/weight, actual key
bit, source likelihood, passive identifiability, recovery or cadence credit.
Cadence remains completed837,nextdue842; only a qualifying completed independent
842 red-team renews it, never this internal rebuild or a planned title.

Preserve810miss;822PILOT_TOO_SLOW;823/824native aggregateNOT_RUN;
827frozen1188versus1494;829original route failure/prepilot repair/six-new scope;
834shared_split exception/no later physical pair-law credit;
835ALIAS_SCOPED/QUALIFIED_PARTIAL/full-pilot faultsNOT_RUN;
838FAILED_REQUIRED_PILOT/no main/no cadence;840initial POST constructor
failure/prepilot reseal/administrative guard failures;841external framing and
standalone nonconcatenation. The present stateful law is a different paid
construction, not a repair or retrospective regrading of841.

No Eye read/hash/reconstruction/fit, private fixture or historical answer access,
game/Steam/login, downloads/installs, external contact/post, other-clone write,
unrelated-process action, settings/power/event-log access occurred. The owner's
98% plus proven-equivalence gate remains unchanged and unused.

NEXT: Identify one concrete cipher-family consumer requiring this paid framed correction interface; keep coding extensions rested unless such a consumer is justified.
