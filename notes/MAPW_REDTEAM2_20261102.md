# MAPW prose rebuild, repaired rerun — step 892

**Part A: REBUILD_AGREES. Part B: BROAD.** No readable unknown plaintext appeared or was sought. The fixed pooled MAPW share reproduces, with an important qualification: **the language effects reverse and the conditioning cost roughly doubles**. This is a source-only Tier1 check, not a cipher recovery result or new cipher SIGNAL. Both laws jointly satisfy the supplied agreement label; neither drives a non-agreeing verdict.

The rebuild is by the **same model family and is not a blind author**. It starts from 889's prose readings and code. Original 871/875 implementations were not opened until the repaired build, readings, controls and pins were written. Those five stage-one pinned files remain byte-identical. No changes to the source/counter build followed reconciliation.

## Construction repair and controls

One repair round sufficed. The immutable-colliding-suffix/prefix-only loop is replaced by top-down tree construction: resample a colliding child edge or leaf suffix while retaining shared definitions. Null repacking also enforces exact fork characters by framing-only retries. Source no-run24 rejection is counted separately. There were no remaining caps or construction failures. The task's revised two-proportion final label replaced 889's rounded fixed bands before reconciliation.

All 14 analytical hand texts pass, including every specified MAPW boundary. Every pairwise exact fork passes on 96 balanced source blocks and 64 matched nulls (five fork nodes, 36 pair relations/block). All five actual mutations—off-by-one window, unmerged windows, confinement ignored, wrong R band, and alignment-preserving null—reach **FAILED_CONTROL through the final-label function** and its rendered receipt. [Controls](../results/mapw_redteam2_20261102/CONTROLS.json), [readings addendum](../results/mapw_redteam2_20261102/PROSE_READINGS_ADDENDUM.md), [repairs](../results/mapw_redteam2_20261102/REPAIRS.md).

## Reconciliation

128 saved seeds per C1, G3L, matched null and prose cell: 640 rows. All 384 original source texts match saved bytes; 256 null saved-window lists replay, and 256 deterministic null-text repeats agree (full saved null text is not present). The rebuilt counter agrees on **640/640 MAPW decisions**. It has 36 null geometry differences (11 C1, 25 G3L), all extra displacement-zero windows; none changes MAPW. Rebuild byte identity is inapplicable because the frozen RNG schedules differ (observed 0/640).

Divergences in one line: **public versus random openings and fork+1 boundary; Å/whitespace normalization; private lead-in lengths and fit rules; filler chunking; label/body/reference scheduling; seed/rejection streams; G3L collision fallback; null packing/frozen characters; window domain and empty-census convention.** These are classified individually in [DIVERGENCES.md](../results/mapw_redteam2_20261102/DIVERGENCES.md). No demonstrated original-code departure from its own prose changes MAPW on a saved row. G3L's unchecked rare fallback is explicitly recorded as a semantic risk; no repeated-object-per-body violation occurs in 128 saved G3L blocks. No rebuild was adjusted to match originals.

## Pilot, power and fresh main

Pilot 256/cell: C1 **39**, G3L **43**, both nulls and both prose cells **0**. The worst 2048-cell forecast was 13.18 seconds; observed main cells take 6.31–13.18 seconds, so no 1024 fallback. Exact joint-binomial enumeration of the specified pooled z test rejects the 8% versus 16% alternative with probability **0.99999996982** at n=2048 versus 2048, two-sided alpha .01 (1024 alternative: 0.99995972). This demonstrates separation at the requested alternative, not equivalence at arbitrary small differences.

All main cells have 1024 English/1024 Finnish blocks. C1 **337/2048=16.4551%**, versus 875's 324/2048, pooled two-sided **p=0.580844**. G3L **354/2048=17.2852%**, versus 359/2048, **p=0.836759**. Confinement removal leaves both counts and p values unchanged. Every null and prose count is 0/2048, below the fixed 4/2048 cap.

|Cell|n|MAPW|−confinement|−R/J|Both removed|Source rejections/proposals|Price bits|Framing retries|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|C1|2048|337|337|1370|1370|1164/3212|0.649256|3160|
|G3L|2048|354|354|1409|1409|1220/3268|0.674192|3276|
|C1_NULL|2048|0|139|0|396|0/0|inherits parent|2783|
|G3L_NULL|2048|0|106|0|357|0/0|inherits parent|2628|
|PROSE|2048|0|0|0|0|0/2048|0.000000|2031|
|UNTOUCHED|2048|0|0|0|7|54/2102|0.037547|2798|

C1 rejects 36.2391% of source proposals and G3L 37.3317%; prices 0.649256/0.674192 bits per accepted block exceed 875's 0.307201/0.325305. Bits are −log2(accepted/source proposals), excluding separately recorded framing redraws. The nulls inherit parent source conditioning, have 2783/2628 exact-fork repack retries and two packing failures each; neither has a map/score rejection filter. Study prose rejects 0, outside-book blend 54/2102. Complete per-source counters and language/book splits are in [MAIN_TABLES.json](../results/mapw_redteam2_20261102/MAIN_TABLES.json).

The extra fresh original-code reference gives C1 **367/2048** (p=.072794 versus 875), G3L **377/2048** (p=.463826), prices 0.293472/0.303781 bits; no cross-counter MAPW disagreements on 4096 original-source blocks. This run was additional calibration, not a replacement main.

**Pooled agreement conceals strong language differences.** C1 rebuilt EN/FI=144/193 versus 875's 249/75; G3L=136/218 versus 266/93, each denominator 1024. Descriptive two-sample p values are respectively 3.82e−9/1.06e−14 and 4.75e−13/1.40e−14. The fresh original reference retains the original direction (C1 263/104, G3L 285/92). These post-hoc splits do not change the fixed pooled label, but rule out treating the source distributions as interchangeable. Scheduling/whitespace/framing causes were not isolated here.

UNTOUCHED is an English transport control: Newton English 0/1024 plus matched study Finnish 0/1024. The only Finnish reference in data/reference_texts is Kalevala 7000, already a study book; no outside-study Finnish book exists there. Study prose is independently drawn 0/2048. Newton's short finite corpus and declared cyclic continuation remain qualifications.

## Whole class-size histogram and independent recount

Counts below sum **all nontrivial classes across all accepted blocks**, not just passing rows. Per-block histograms remain in authenticated bulk rows.

|Cell|Whole nontrivial class-size histogram (size: count)|
|---|---|
|C1|2: 49944, 3: 69943, 4: 94027, 5: 59|
|G3L|2: 48041, 3: 66922, 4: 96119, 5: 42|
|C1_NULL|2: 47295, 3: 73598, 4: 95221, 5: 365, 6: 24, 7: 11, 8: 14, 9: 5, 11: 1|
|G3L_NULL|2: 45754, 3: 69801, 4: 97138, 5: 303, 6: 33, 7: 34, 8: 24, 9: 1|
|PROSE|2: 963|
|UNTOUCHED|2: 163205, 3: 62665, 4: 15034, 5: 2848, 6: 226, 7: 6|

A separately written diagonal scanner plus adjacency/BFS recount verifies 16 balanced blocks in each of 8 rebuild/reference cells **and every MAPW-passing row's complete window list**. Total 1549 distinct blocks, 1435 passing rows (691 rebuild, 744 reference), no mismatch. [RECOUNT.json](../results/mapw_redteam2_20261102/RECOUNT.json) links the authenticated full passing-window list; [validation](../results/mapw_redteam2_20261102/VALIDATION.json) independently reconstructs all tables, exact forks, histogram totals, balances and final label from saved rows.

## Report-only sensitivity

Baseline C1/G3L=337/354; each row changes one clause. Nested bands use the pre-reconciliation 5% half-width contraction/expansion about the midpoint. Shifted bands multiply both endpoints, with ceil(lower), floor(upper). They are not set-nested tightenings.

|One-clause variant|Threshold changes|C1|G3L|
|---|---|---:|---:|
|M11|{"M":11}|338|354|
|M13|{"M":13}|306|329|
|largest4|{"largest":4}|337|351|
|largest6|{"largest":6}|337|354|
|unused1|{"unused":1}|337|354|
|unused3|{"unused":3}|74|76|
|R_shift_down|{"Rlo":311,"Rhi":379}|213|224|
|R_shift_up|{"Rlo":344,"Rhi":418}|419|419|
|R_narrower|{"Rlo":329,"Rhi":397}|322|334|
|R_wider|{"Rlo":326,"Rhi":400}|344|361|
|J_shift_down|{"Jlo":95,"Jhi":115}|316|319|
|J_shift_up|{"Jlo":105,"Jhi":128}|317|312|
|J_narrower|{"Jlo":101,"Jhi":121}|326|330|
|J_wider|{"Jlo":100,"Jhi":122}|337|354|

The sharpest clause is **unused bodies**: requiring 3 instead of 2 leaves 74/76 (21.96%/21.47% of baseline). Only this genuine tightening halves both laws, so **BROAD**. M13 leaves 306/329; largest4 leaves 337/351. The strongest shifted-band loss is R down 5%, leaving 213/224; it still does not halve either law. Supplemental alternative endpoint-nested bands are also shown in SENSITIVITY.json: R 344–379 leaves 184/177, J 105–115 leaves 230/222; neither halves both, so the BROAD conclusion does not depend on that ambiguity. All six main cells' sensitivities are saved.

## Clock, scope and reproduction

Start **2026-11-02T09:44:10Z**, deadline 12:44:10Z. UTC elapsed is conservatively charged awake on the owner-described never-sleeping Mac. [CLOCK.jsonl](../results/mapw_redteam2_20261102/CLOCK.jsonl) records each stage's before/complete checkpoints. All required research stages finished by 09:56:50 UTC (760.3 awake seconds); the supplementary language-split audit and delivery/checks followed under the same cap. At most two single-thread workers briefly overlap; main work is serial. No package installation or persistent change, and all own helper sessions finish.

All inputs are synthetic/public-book data, with named historical bulk read-only from lane2 and study books read-only from lane1. All writes, compiler temps and caches are local to step892. No raw Eye input, key fit, private fixture/historical plaintext answer, game/saves, login, contact/external post, unrelated-process intervention, settings or power/event logs. The owner's 98% plus proven-equivalence recovery gate is unused and unchanged. Shared ledger/map/README/AGENTS and other steps' directories remain untouched; the lane1 handoff is [step892_IDEAS_ROWS.md](pending/step892_IDEAS_ROWS.md).

[Reproduction](../results/mapw_redteam2_20261102/REPRODUCE.md), [generated manifest](../results/mapw_redteam2_20261102/GENERATED_MANIFEST.json), [source/counter pins](../results/mapw_redteam2_20261102/STAGE1_PINS.json). No blind-author or language-independent reproduction claim is made. The agreement is conditional on the supplied tree/frontier, exposed card, chosen public books and frozen prose interpretation.

NEXT: Factorially isolate whitespace and private lead-in length as causes of reversed English/Finnish MAPW rates on fresh public-book blocks with supplied framing.
