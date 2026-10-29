# Independent exact red-team of finite-memory mask counts — step292

**The scientific result matches step281 in all12 original cells.** UPDATED
k1–4 are feasible; UPDATED k5–8 and OLD k1–8 are impossible under the fixed
input-prefix contract. Across all16 structural cells there are **4 feasible,
12 impossible, 0 UNKNOWN**. No readable text was sought or appeared.

One metadata discrepancy remains in the historical serialization: each of the
eight empty original cells stores forced edits, optional edits and forced
agreements as `[]`, although its report says these are undefined. This audit
uses `null` and does not infer forced positions for empty languages. Counts,
polynomials, extrema, feasible forced positions and source normalizations have
no scientific discrepancy. Historical files remain unchanged.

This is owner/orchestrator queue119, lane4, synthetic Tier1 work. The exposed
step281 summary numbers were known from the requested report; this is an
independent reconstruction, not a blind prediction. New sources and protocol
were frozen before controls, and all new main results were sealed at
**2026-10-29T20:32:28.542810Z**, before reading old CELLS/TABLE/DAG/witness data.
None of281's engine.py, verify.py, run.py or oracle.cpp was read or imported.

## Contract and independent proof

There are49 output ticks, identical arbitrary initial input tuples, and24 fixed
aligned INPUT agreements. The remaining25 input agreement/edit bits are free.
For A2/A3/A4, a physical k-cell register appends input and drops its oldest
symbol. UPDATED emits the resulting whole tuple; OLD emits before updating.
Every tuple has a distinct fixed label, with output alphabet A^k.

Induction on physical register contents gives UPDATED inequality at t exactly
when an input edit lies in `[t-k+1,t]`; OLD uses `[t-k,t-1]`. Prehistory can be
clipped because it is equal. Equivalently an edit at j contributes the clipped
disturbance interval `[j,j+k-1]`, or `[j+1,j+k]` for OLD. The UNION of all such
intervals must equal the prescribed unequal-output set. This holds for every
fixed left string, every common prehistory and every legal differing right
value, for all A>=2. Full derivation and DP proof are in
[THEORY](../results/finite_memory_mask_independent_redteam_20261029/THEORY.md).

For UPDATED, each decoded label's last coordinate recovers the current input;
initial/overlap consistency must hold. OLD reveals input t at emission t+1,
and its final input requires a final tuple or extra OLD flush emission outside
the49 outputs. N0 decodes empty. Supplying a different but overlap-consistent
last OLD symbol can specify another legal input; an unflushed last symbol is
not identifiable. Independent inverses check these boundaries explicitly.

OLD's output25 contains only inputs through24, so the fixed input agreements
contradict its required inequality. This is a framing obstruction, not an
intrinsic inability of old-state machines to make the output mask. A literal
OLD k1 witness on all three alphabets makes exactly this output mask when only
the first23 inputs are fixed agreeing, with edits24..27 and32..35. For UPDATED
k>=5, output25 forces edit25, but equal output29 forbids it. These contradictions
also certify the new k7/8 cells; neither a search timeout nor a heuristic failure
is used as an impossibility proof.

## Original k1–6 replication

P(z) counts binary edit masks; positions are one-based. A dash in an empty cell
means undefined. Complete coefficients, total and degree-resolved incidence,
forced agreements and all source-law fractions are in
[CELLS](../results/finite_memory_mask_independent_redteam_20261029/CELLS.json)
and [TABLE](../results/finite_memory_mask_independent_redteam_20261029/TABLE.csv).

|k|Timing|Feasibility|Masks / P(z)|Min..max|Forced edits|Optional edits|A2 / A3 right strings|Scientific comparison|
|---|---|---|---|---|---|---|---|---|
|1|UPDATED|feasible|1 / z^8|8..8|25,26,27,28,33,34,35,36|none|1 /256|MATCH|
|2|UPDATED|feasible|4 / z^4+2z^5+z^6|4..6|25,27,33,35|26,34|4 /144|MATCH|
|3|UPDATED|feasible|1 / z^4|4..4|25,26,33,34|none|1 /16|MATCH|
|4|UPDATED|feasible|1 / z^2|2..2|25,33|none|1 /4|MATCH|
|5|UPDATED|impossible|0 /0|—|—|—|0 /0|MATCH; empty-field metadata discrepancy|
|6|UPDATED|impossible|0 /0|—|—|—|0 /0|MATCH; empty-field metadata discrepancy|
|1|OLD|impossible|0 /0|—|—|—|0 /0|MATCH; empty-field metadata discrepancy|
|2|OLD|impossible|0 /0|—|—|—|0 /0|MATCH; empty-field metadata discrepancy|
|3|OLD|impossible|0 /0|—|—|—|0 /0|MATCH; empty-field metadata discrepancy|
|4|OLD|impossible|0 /0|—|—|—|0 /0|MATCH; empty-field metadata discrepancy|
|5|OLD|impossible|0 /0|—|—|—|0 /0|MATCH; empty-field metadata discrepancy|
|6|OLD|impossible|0 /0|—|—|—|0 /0|MATCH; empty-field metadata discrepancy|

In k2 the two optional positions each occur in2 of4 masks; each forced position
occurs in all4. All other free positions are forced agreements. Incidence counts
for empty languages are zero counts, while their forced-position sets remain
undefined. [COMPARISON](../results/finite_memory_mask_independent_redteam_20261029/COMPARISON.json)
reports MATCH/DISCREPANCY per original field and per cell, separating scientific
and serialization status. Eight cells have the serialization discrepancy; no
cell has a scientific discrepancy or UNKNOWN claim.

Every original accepting DAG equals the union of paths induced by the COMPLETE
new accepted-mask set, not just the extremal witnesses. Literal bit registers
also reconstruct every old forward edge/layer and first empty frontier:25 for
OLD,29 for UPDATED k5/6. Old DAG node/edge totals, all CSV scientific fields,
every historical witness trace/label/inverse and empty-clause certificate pass.
The comparison adapter initially compared numerical node lists lexically;
normalizing the node order removed that adapter-only difference. No scientific
output, frozen counter or sealed artifact was changed.

The eight-substitution diagnostic fixes edits25..28 and33..36. All12 original
diagnostic masks match exactly on A2/A3. It makes the requested mask only for
UPDATED k1. UPDATED k2/3/4 expand each unequal run to5/6/7 ticks and reduce the
bridge to3/2/1; k>=5 joins the runs. OLD delays the first inequality to26.
[DIAGNOSTIC](../results/finite_memory_mask_independent_redteam_20261029/DIAGNOSTIC.json)
also retains the separately labelled k7/8 and A4 evaluations.

## Extensions: k7/8 and A4

These are new calculations, with no historical comparator.

|k|Timing|Status|Masks / P(z)|Extrema and forced positions|Agreement of independent routes|
|---|---|---|---|---|---|
|7|UPDATED|impossible|0 /0|undefined|MATCH|
|8|UPDATED|impossible|0 /0|undefined|MATCH|
|7|OLD|impossible|0 /0|undefined|MATCH|
|8|OLD|impossible|0 /0|undefined|MATCH|

Feasibility is alphabet independent. For any fixed left string, a weight-e mask
has exactly (A-1)^e right strings, giving P(A-1). The A4 multiplicities for
UPDATED k1/2/3/4 are **6,561 /1,296 /81 /9**, and zero for every other cell.
These are combinatorial multiplicities, without a source probability assumption.
All8,374 legal right-string assignments across A2/A3/A4 and all seven accepted
full-size masks were separately physically encoded and inversely decoded.

Under the named **conditionally iid uniform-right source after the copied24
input prefix**, divide P(A-1) by A^25: denominators33,554,432 (A2),
847,288,609,443 (A3), and1,125,899,906,842,624 (A4). Historical reduced fractions
match exactly. Under **uniform binary edit masks**, divide P(1) by2^25.
Under **independent Bernoulli(q) edit bits**, mass is
sum c_e q^e(1-q)^(25-e); a full right-string law also declares alternative
symbol selection. These laws are distinct and none is a natural-language prior.

## Reconstruction, controls and sealing

[Route A](../results/finite_memory_mask_independent_redteam_20261029/interval_enum.cpp)
is a new compiled integer enumeration: dilate each25-bit mask by k shifts,
apply the timing offset and clip to49 bits. It independently accumulates P and
per-position incidence by edit degree, saving every accepted mask in order.
Each feasible main cell explicitly tests33,554,432 masks. The12 impossible
cells have checked analytic empty-coverage contradictions. Total accounting is
**134,217,728 explicitly tested +402,653,184 analytically rejected =536,870,912
candidate-cell pairs**, with seven accepted masks across the four feasible cells.

[Route B](../results/finite_memory_mask_independent_redteam_20261029/clauses.py)
derives equality-forbidden variables and positive window clauses, then scans
variables using a deadline DP of satisfied, unexpired clauses. Its proof graph
contains every reachable state, legal edge and path polynomial. Forward/backward
products compute incidence. The separate checker derives membership from edit
influence intervals and carries all incidence moments forward, rejecting omitted
or extra states/edges. It also verifies every accepted file against literal
windows. [Certificates](../results/finite_memory_mask_independent_redteam_20261029/CERTIFICATES.json)
and [witnesses](../results/finite_memory_mask_independent_redteam_20261029/WITNESSES.json)
are compact committed receipts.

Before target enumeration, complete controls passed:

- **3,697,908 physical paired cases**,15,498,864 paired emitted ticks and
  30,997,728 decoded input characters. All binary pairs through length6 and
  ternary pairs through length3 use every equal initial tuple for k<=6 and both
  timings. A2/A3 k7/8 and A4 pairs through length2 at k1..8 use zero, cycling and
  16seeded prehistories. Uniformity over other equal prehistories comes from the
  proof, not a claim of exhaustive A4^8 physical setup.
- **2,384 physical polynomial histogram cells**, including impossible masks,
  agree after exact normalization with both routes;2,032 distinct short counter
  cells check full polynomials and degree-resolved incidence/certificates.
- Namespace292000000 supplies **32 feasible +32 independently impossible**
  49-position masks and64 one-tick shifts. The128-cell exported rehearsal has
  64 feasible/64 impossible cells and324 physical witnesses. These are32 distinct
  structural cases per class, spanning30 distinct output masks per class.
- **5,376 explicit boundary physical checks** and1,792 boundary counter cells
  cover every short copied-prefix length, empty/clipped horizons, no edits,
  delayed mismatch and adjacent clusters. All48 malformed/missing OLD boundary
  cases are rejected; legitimate invisible-final-input alternatives are retained.

The actual full-size pilot covers80 structural cells,25 feasible/55 impossible,
with102 witnesses. Real tables, certificates, witness exporter, verifier,
comparator, report and finalizer pass; clean regeneration is byte-identical.
All15 deliberate corruption cases are rejected, including count, polynomial,
timing, witness, certificates, forced positions, multiplicity, coverage, missing
and duplicate cells, table/report, missing file and comparator changes. Semantic
changes have recomputed SHA manifests, so rejection is not a hash-only test.

A separately labelled **post-seal supplementary audit** strengthens output-mask
uniqueness:32 distinct feasible targets and32 distinct independently impossible
targets, plus all64 one-tick shifts, pass the actual128-cell exporter/checker.
The deterministic construction uses single edits25..49 and seven adjacent pairs,
shuffled with namespace292000000; the impossible partners require output1 to
differ despite the fixed prefix. All128 cells and192 witnesses pass. This is
additional capability evidence, not a retrospectively claimed pre-main gate.
The supplied32-plant gate was met by distinct structural k/timing/target cases.

Pilot duration2.300393s gave the frozen20x+30s forecast **76.007866s**, comfortably
inside the remaining budget while preserving1,200s for delivery. Main enumeration
took0.097885s, full export/check/seal0.124512s. A clean owned-directory rebuild of
both routes matches every scientific artifact byte. An independent deque encoder
and coordinate-scatter decoder then replayed **750 witness pairs /36,750 paired
ticks**, plus24 full49 OLD boundary cases and48 negative boundary tests. These
are deterministic capability checks, not tests of family-discrimination power.

## Scope, clock and preservation

Start **2026-10-29T20:25:00Z**, hard measured-awake cap10,800s. Before-stage and
checkpoint UTC/anchored-monotonic charges are in
[CLOCK](../results/finite_memory_mask_independent_redteam_20261029/CLOCK.jsonl).
The maximum of both clocks is charged on the owner-described never-sleeping Mac.
One serial worker and numerical pools1 were used. The sandbox denied nice+10;
inherited priority was used. All helpers ended. Delivery checks, clock budget and
staged artifact-budget receipt are in CHECKS.json.

Neither a noninjective output nor an output-storing FIFO inherits this theorem.
For persistent decks, common right actions conjugate a discrepancy, preventing
full merger while allowing finite R3 reader-path returns. Step213's separate
Q4 argument stores the last four emitted faces and excludes full R2 state
merger at those particular re-entry boundaries. It is not a universal output-mask
impossibility and does not conflict with these input-register examples.

No actual Eye array was read, hashed or fit. This audit infers no actual edits,
memory length, plaintext equality, natural-source probability, real83-symbol
cipher, family weight update, numerical key/plaintext bits or recovery-gate
credit. Reserved noninjective-emission and new mechanism work was not undertaken.
No private fixture, scratch tree, excluded live output, game, login, install,
contact, external research post, other-process intervention, system/power setting
or event-log access occurred. Only the task-owned paths are written; shared
ledgers/maps/AGENTS and all historical inputs are unchanged.

[Reproduction](../results/finite_memory_mask_independent_redteam_20261029/REPRODUCE.md)
gives exact commands and archival replay. All bulk files remain ignored and have
per-file sizes/SHA-256 in GENERATED_MANIFEST.json. No missing data or external
blocker remains.

NEXT: Fold this independent audit and its empty-cell metadata clarification into the shared ledger.
