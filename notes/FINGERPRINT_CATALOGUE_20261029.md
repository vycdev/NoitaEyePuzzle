# Fingerprint catalogue — October 29, 2026

**No readable Eye text appeared. The power pilot did not pass because the frozen fingerprint computation could not complete the declared grid. No full catalogue or Eye lookup ran.** Partial completed-cell held-out coverage is **155/160 (96.875%)**; the largest measured separation is **28/32 (87.500%)**. These partial figures do not pass the frozen eight-cell gate. Surviving cells, nearest cell, and both bits-removed values are **unavailable**, not zero.

## Protocol and measured time

Owner/orchestrator Tier 1; conservative start **2026-10-28T23:14:20Z**, four-hour measured awake cap including publication. Python monotonic_ns plus the conservatively charged initial UTC interval supplies all checkpoints. The final freeze was **2026-10-28T23:23:40.446461+00:00**, 560.446 awake seconds after start, before catalogue generation. Protocol SHA-256: `3b4f0739d628279181fb83ac1c5150abd83910ce2245ae20baeb5ffdc0385e05`. [Protocol](../results/fingerprint_catalogue_20261029/PROTOCOL.json), [freeze](../results/fingerprint_catalogue_20261029/FREEZE.json), [clock](../results/fingerprint_catalogue_20261029/CLOCK.jsonl).

All nine exact pinned books were present. Excerpts are sampled with replacement, shared across dose/mechanism cells; no disjoint-book or independent-book claim. The grid has **51 cells = (11 step-60 laws + 6 context parameter settings) × 3 repetition doses**. U1 register lengths1/2, U2 periods3×5/5×7, and U4 packet lengths24/36 each use three base charts and a complete injective decoder. A common label permutation and previous-output exclusion give universal no-adjacent doubles and the exact nine-body opening tree. [Exact encoders](../results/fingerprint_catalogue_20261029/ENCODERS.md).

The initial 8192/cell capacity target failed a detector-only projection before a protocol or plant existed. The prospective 1024/cell plan projects about 3090.7 seconds on two workers for detection alone. This check was **insufficient**: it did not bound dense-graph closure enumeration. A static F8 correction restricted the selected pair to at least two distinct offsets; it also preceded every plant, and the earlier task-only freeze is preserved. [Capacity](../results/fingerprint_catalogue_20261029/CAPACITY.json), [pre-plant correction](../results/fingerprint_catalogue_20261029/PRE_PLANT_CORRECTION.json).

The frozen primary rule uses F1 passages, F2 extras, F3 maximum offsets, F4 timed closures and F5 noncommuting relations. Inclusive two-sided reference ranks enter a rank product, then independent calibration supplies joint predictive p-values; a cell contains a test packet iff p≥.05. The full split is 256 reference / 768 calibration, so the joint five-feature resolution is 1/769=0.0013004. The optional 51-cell Bonferroni floor is 51/769=0.0663199: it cannot support individual grid-wide corrected rejection claims. The survival set instead inverts per-cell 95% predictive tests; composite-union rejection uses max(cell p). Neither weighting nor confidence-set inversion supplies recovered-key entropy. The frozen weighting counts declared mechanical table entries, not equiprobable legal keys.

F6 off-overlap, F7 all-83-label component sizes, F8 common-power obstruction, F9 length ≤4 affine certificate-free maximum, and F10 fixed gap bins are secondary. F9 was prospectively deferred until a passing pilot and was never computed; unavailable is never treated as zero or compatible.

## Pilot and actual failure

Each of eight declared cells requests 96 plants: 32 reference, 32 calibration and **32 fresh held-out**. The pass rule requires ≥95% pooled true-cell containment, ≥80% exclusion by a different mechanism/dose, and completion of all declared cells. No source, model, feature, seed, threshold or measured output was changed after plant generation. At most two Node workers and an asynchronous waiting controller run; V8 concurrent work and GC are off, V8pool/UVpool/BLAS limits are1. All helpers are awaited or terminated only by their own common 2400-second deadline.

The frozen step-59 `groupoid` stores canonical elementary-relation strings in `cycleSeen`. The high-dose pure-rotation and anchor trial 0 packets each raise **RangeError: Set maximum size exceeded** at its `Set.add`. Dense cases also occupy the workers far longer than the detector-only projection. Other cells finish and every available result is retained. This is a **measurement/runtime failure**, not low family likelihood, an UNSAT result, or a population false-exclusion estimate. The full gate's coverage and separation are unavailable; the following partial table is descriptive. [Completion/errors](../results/fingerprint_catalogue_20261029/PILOT_COMPLETION.json), [gate](../results/fingerprint_catalogue_20261029/PILOT.json), [partial per-feature power and regions](../results/fingerprint_catalogue_20261029/PILOT_PARTIAL_POWER.json).

5/8 cells complete all 96 fingerprints; 485 fingerprints finish in total, including incomplete-cell prefixes. Partial held-out coverage is 155/160 (96.875%); maximum measured separation is 28/32 (87.500%). Missing cells are not replaced or reweighted into a passed pilot. Completed-cell medians are:

| Completed pilot cell | Passages | Extras | Offsets | Closures | Relations |
| --- | ---: | ---: | ---: | ---: | ---: |
| pure_rotation_D0 | 0 | 0 | 0 | 0 | 0 |
| cycle83_anchor_site_D0 | 1 | 1 | 1 | 0 | 0 |
| U1_register1_D0 | 0 | 0 | 0 | 0 | 0 |
| U2_3x5_D2 | 1 | 1 | 1 | 0 | 0 |
| U4_packet36_D0 | 3 | 3 | 1 | 0 | 2 |

The Eye reference 18/13/4/69/119 was supplied in the task; it was **not looked up or scored here**. There is no authorized closest-cell selection. Repeated zero counts in the P2 cells limit discrimination, but increasing plant count alone cannot repair the high-dose counter failure. The next prerequisite is an exact bounded counter implementation that agrees with the frozen definition on synthetic packets, including dense cases, before freezing a new pilot.

## Same-attempt runtime diagnosis and correctness

After the failed pilot, the exact two already-attempted trial-0 high-dose packets are deterministically regenerated and fast frozen endpoints extracted. No new plant, full groupoid rerun, cell replacement, region or Eye test is introduced. These are incomplete diagnostic vectors, never full fingerprints:

- Same attempted trial 0 `pure_rotation_D2`: 157 passages, 157 extras, 4 offsets, 4176 noncommuting failures; detector 0.1264s, rapid endpoints 0.0977s. Full closures and off-overlap remain unknown.
- Same attempted trial 0 `cycle83_anchor_site_D2`: 186 passages, 186 extras, 4 offsets, 14250 noncommuting failures; detector 0.1073s, rapid endpoints 0.2584s. Full closures and off-overlap remain unknown.

[Runtime diagnosis](../results/fingerprint_catalogue_20261029/RUNTIME_DIAGNOSTIC.json). The independent card-to-slot implementation replays all available pilot audit packets; a separate explicit context interpreter verifies each of the six parameterized encoders. Source plaintext is deliberately known in these correctness checks. They supply no power or recovery-gate credit. [Pilot physical audit](../results/fingerprint_catalogue_20261029/INDEPENDENT_AUDIT_FINAL.json), [encoder controls](../results/fingerprint_catalogue_20261029/ENCODER_CONTROLS.json), [independent context audit](../results/fingerprint_catalogue_20261029/INDEPENDENT_ENCODER_AUDIT.json).

The independent NumPy sorted-rank calculation matches every completed-cell cross-score exactly. Common random relabellings reproduce all selected windows and conjugated arrows, with identical fast features; the groupoid and affine invariance proofs avoid repeating the dense enumeration. [Score audit](../results/fingerprint_catalogue_20261029/SCORE_AUDIT.json), [label invariance](../results/fingerprint_catalogue_20261029/LABEL_INVARIANCE.json).

## Unavailable study and preservation

Stage 2 main plants: **0 generated**, no per-cell main regions or new null cohort. Stage 3 validation: **0 generated**, coverage and false-exclusion rate unavailable. Stage 4 Eye lookups: **0**; survivors, nearest cell and bits removed are JSON null. This is not evidence that no mechanism fits. The planned formulas remain log2(51/survivor count) and log2(total mechanical weight/surviving weight); with zero actual comparisons neither has a measured value. [All 51 cell statuses](../results/fingerprint_catalogue_20261029/PER_CELL_TABLE.csv), [catalogue](../results/fingerprint_catalogue_20261029/CATALOGUE.json), [validation](../results/fingerprint_catalogue_20261029/VALIDATION.json), [lookup](../results/fingerprint_catalogue_20261029/EYE_LOOKUP.json).

The active 98% plus proven-equivalence owner gate is unchanged and receives zero credit. No Eye key/plaintext/LM fit, raw Eye read/hash/redetection, cipher SIGNAL or Tier 2 promotion. All historical code/pins/receipts and AGENTS.md remain unchanged; no Completed section is added. No private fixture/historical answer or broad scratch/raw/results/truth search, download/install, game/saves/login/contact/external research post, unrelated-process action, settings/power/event-log change. One read-only query for only our worker PIDs was unavailable in this sandbox and obtained no process list. An own-child nice request was denied; workers inherit the owner-declared background environment. No subagents.

The isolated checkout, exact owned/input paths, prospective corrections, environment limits and no-input fallback are recorded in SCOPE.json. Pending idea rows are folded and removed if present. The ledger receives Tier 1rows and a five-sentence non-specialist summary; the research map and current README brief are updated. [Reproduction](../results/fingerprint_catalogue_20261029/REPRODUCE.md), [generated manifest](../results/fingerprint_catalogue_20261029/GENERATED_MANIFEST.json), [checks](../results/fingerprint_catalogue_20261029/CHECKS.json). All delivery stays inside the same four-hour cap.

NEXT: Build a bounded compiled timed-closure counter and verify exact agreement with the frozen counter on synthetic packets before a new catalogue pilot.
