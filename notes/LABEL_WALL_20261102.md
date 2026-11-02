# The initial-label wall — step888, lane1

The result is **LU2_SAME**. No raw Eye input was read, hashed or fitted; all solver inputs were synthetic. Readable text appeared only in synthetic planted cases that completed; no unknown readable text was recovered. No family weights or recovery-gate status changed.

Start **2026-11-02T08:05:11Z**, hard end **12:05:11Z**; UTC elapsed charged in full as measured awake time. At most two single-thread solver children; no sub-agents. Stage checkpoints are in [CLOCK.jsonl](../results/label_wall_20261102/CLOCK.jsonl). Owned writes: this note, results/label_wall_20261102/, notes/IDEAS.md, pending-row folding and the generated research map. The exact synthetic input scope is in [PROTOCOL.md](../results/label_wall_20261102/PROTOCOL.md). Historical step884 files were read-only.

## Diagnosis and prediction

The 300-second trace copies use unchanged LU search logic. Every decision is a card-label assignment; letters are forced. Body counts below count a branch node once, at the first body blocked by the chosen face; depth histograms include all visited nodes. Candidate counts at every initially unknown site are retained in DIAGNOSIS.json from exact deterministic snapshots. Frontiers refer to current label-position domains.

|Case|Nodes|Deepest:884 / trace|Max decision depth|Frontier domain sizes by body|Sampled far>10 conflict cores|
|---|---:|---|---:|---|---|
|curve_GIBBS1_L48|23438|146 / 146|22|[2, 2, 2, 9, 7, 7, 10, 10, 10]|31/32|
|curve_GIBBS2_L48|26624|111 / 111|20|[7, 7, 7, 6, 8, 4, 8, 8, 8]|31/32|
|curve_PLAIN1_L48|20495|63 / 63|19|[5, 9, 6, 8, 9, 3, 7, 5, 8]|17/32|
|curve_PLAIN3_L48|20707|66 / 62|17|[8, 7, 6, 4, 7, 6, 5, 5, 13]|8/32|

The 32 reservoir-sampled conflicts/case were replayed as direct initial-label restrictions and greedily minimized. These are subset-minimal sufficient cores, not unique causes or a population estimate. Deepest is recorded before the next backward-path check and may be rejected there; it is never a partial-key success. Exact node counts at fixed wall limits vary with machine load.

Branch-node distribution over bodies 0–8:

- curve_GIBBS1_L48: [158, 0, 0, 260, 4790, 1362, 129, 0, 0].
- curve_GIBBS2_L48: [46, 0, 0, 411, 1603, 841, 1379, 0, 0].
- curve_PLAIN1_L48: [81, 219, 429, 1357, 146, 224, 2750, 233, 14].
- curve_PLAIN3_L48: [329, 46, 211, 2687, 122, 399, 103, 1177, 1].

[PREDICTION.md](../results/label_wall_20261102/PREDICTION.md) predates LU2 construction. It forecasts pilot passage, specifically two completed old failures, both fresh sources reaching 3/4 at L48, and no forecast of 83-label recovery.

## LU2 and controls

LU2 adds bidirectional occurrence-path propagation of initial-label, observed-site and possible-letter domains; exact prefix permutations avoid replaying known motion. The modular rolling-name equation and each action-driving letter are filtered mechanically. Alternating-component all-different removes Hall-set edges, and tied frontier choices prefer faces blocking more bodies and having more occurrences. No language, source equalities, hidden encoder state or unknown-action search enters the solver.

Controls passed=True; tiny complete witness counts=[1, 0, 1, 0, 372, 322, 42, 6]; historical full-size successes=32/32. Six deliberate faults traverse the actual final-label path: wrong action row, shifted origin, bank site off by one, wrong pinned label, false re-encryption witness, and capped SAT. All must produce FAILED_CONTROL. [CONTROLS.json](../results/label_wall_20261102/CONTROLS.json) records the errors; [ENGINEERING_LOG.md](../results/label_wall_20261102/ENGINEERING_LOG.md) records diagnostic and implementation qualifications.

## Pilot and fresh curve

|Case|884 deepest|LU2 deepest|SAT / pass|Nodes|Seconds|
|---|---:|---:|---|---:|---:|
|curve_GIBBS1_L48|146|146|UNKNOWN / False|6306|300.001000|
|curve_GIBBS2_L48|111|117|UNKNOWN / False|7025|300.000000|
|curve_PLAIN1_L48|63|1027|SAT / True|5135|273.305000|
|curve_PLAIN3_L48|66|1027|SAT / True|292|18.596800|

Pilot passed=True: 2/4 complete successful cases; 2/4 reach at least twice step884's depth. Cap300s each. Partial characters and depth never count as a complete plaintext. Large-case witness counts stop at the first solution and do not establish uniqueness.

|Source|L|Pass/4|SAT/4|Deepest|Correct characters|
|---|---:|---:|---:|---|---|
|GIBBS|48|2|2|[97, 130, 1027, 1027]|[3, 12, 1027, 1027]|
|PLAIN|48|4|4|[1027, 1027, 1027, 1027]|[1027, 1027, 1027, 1027]|
|PLAIN|64|0|0|[70, 84, 59, 79]|[31, 22, 8, 16]|

Not run after the stopping rule: GIBBS L64, GIBBS L83, PLAIN L83. These are not measured failures at those rungs.

Curve complete=True; all per-case nodes, seconds, depth, correct characters and witness counts are in [CURVE.csv](../results/label_wall_20261102/CURVE.csv). Fresh seeds888500000–3 and888500100–3; two English/two Finnish per source; A27 with Finnish ä/å→a,ö→o; nestedL48/64/83,600s/case. Each source stops at its first <3/4 rung. A success needs>=98%, complete legal labels, within cap and exact physical re-encryption.

## Wrong WALK parameters

Stage reading: **FAILED_CONTROL**, selected solver LU2. True-parameter positive controls reach SAT in 0/4 fresh plants with all 83 labels unknown at 60 seconds. Source/language balance is GIBBS EN/FI and PLAIN EN/FI.

true WALK parameter did not reach SAT within 60s with all 83 labels unknown; wrong-parameter stage stopped. No wrong parameter was credited as refuted. Refuted share, time-to-refutation quantiles and an empirically valid loop price are **undefined**, not 0/64. A purely mechanical single pass at the 60-second cap would cost 13,032×60=781,920 solver-seconds=9.05 serial days or 4.53 days at two workers (about a week or less in capped-pass wall time). This is not a price for exhaustive refutation: all capped candidates remain unresolved. The loop was never run.

## Bank rung, recount and scope

Bank rung **not run**: LU2_OPEN was not established. No bank or structural-null success/rejection is inferred. The task gate, rather than missing data or missing code, forbids this next stage.

The separate recount rebuilt 52 serialized rows and 40 complete keys, with a face-location decoder and physical re-encryption of every SAT witness, including at least one per completed source/L. It independently derives **LU2_SAME** and refutation control counts. [RECOUNT.json](../results/label_wall_20261102/RECOUNT.json) retains recovered labels and representative IDs. Solver outputs were sealed before grading; this is procedural answer separation, not OS-enforced blindness.

Prediction assessment: pilot forecast correct; the more specific forecast of two complete old failures correct. Fresh-L48 forecast not met.

Post hoc choices: the ladder and caps were stipulated after 884; the 98% and 3-of4 rules are owner-specified here; LU2 propagation, Hall filtering and tie-breaking were chosen from these exposed diagnosis cases. Fresh plants follow the fixed seeds/protocol; no arm is selected on fresh curve answers. Nothing here runs the owner recovery gate: that gate needs actions, labels, bank and origin unknown on fresh plants. No Eye fit/read/hash, private fixture, historical Eye answer, other-clone write, game/save/login, download/install, external research post/contact, unrelated-process intervention, settings/power change or event-log access occurred. All temporary/cache/bulk outputs stay under this task’s ignored generated/ with a size/hash manifest.

The independent recount also physically verifies all 744 tiny witnesses and independently rejects all six stored fault cases. All 11 research-map tests pass. Reproduction commands and the exact bulk manifest are in [REPRODUCE.md](../results/label_wall_20261102/REPRODUCE.md) and [GENERATED_MANIFEST.json](../results/label_wall_20261102/GENERATED_MANIFEST.json). Research and checks completed within the four-hour cap; all solver children were joined.

Delivery rebased onto concurrent step885 commit c4ab5928. Its pending IDEAS handoff was folded with its relative report link corrected; the original source and hash are retained in the generated manifest and PENDING_FOLD_AFTER_REBASE.json. No scientific row or solver setting changed.

A second concurrent delivery, step887 at e8439c08, was also folded with its original access-audit qualifications and corrected relative links. Its ledger-only metadata never enters LU2 or grading; PENDING_FOLD_AFTER_REBASE_2.json and the bulk manifest preserve the original handoff.

NEXT: Test dependency-local learned label clauses on the same four synthetic pilot failures, with exact tiny-catalogue retention before a fresh curve.
