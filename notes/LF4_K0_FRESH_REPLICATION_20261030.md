# Fresh LF4-TC6 versus K0 replication — step 570

**FRESH_SHIFTS.** The Eye's S2 of 66 is above the fresh LF4-TC6 32-group band, while E8 .227 remains inside. Fresh K0 excludes Eye E8. No readable text appeared or was sought; this is synthetic structural comparison, not Eye fitting or family exclusion.

The 64 groups per family use identical 32 English / 32 Finnish seed and book allocations, with book-residue quotas 11, 11, 10, 6, 6, 5, 5, 5, 5. The first eight per family formed the included pilot. The 564 E8 thresholds, lower-LF4 direction, allocation, nearest-rank rule and verdict were frozen before generation. Step 564 provided thresholds for cohort medians, not individuals: this study explicitly froze its size-32 threshold (.27586206896551724) as the individual threshold. Size 8, 16, 32 use their respective 564 thresholds .3035138620, .3169818755, .2758620690. Ties count as LF4. The pilot classified LF4 6/8 and K0 7/8: its requested 7/8 per family check failed for LF4. Generation projected 44.3 seconds for both 64-group samples, so no size reduction was needed; the frozen full study was retained and the pilot failure is reported rather than tuned away.

| Classifier | LF4-TC6 correct | K0 correct | Combined |
|---|---:|---:|---:|
| Individual | 41/64 | 57/64 | 98/128 (76.56%) |
| Disjoint 8-group medians | 8/8 | 8/8 | 16/16 |
| Disjoint 16-group medians | 4/4 | 4/4 | 8/8 |
| Disjoint 32-group medians | 2/2 | 2/2 | 4/4 |

Each cohort is balanced and disjoint within its size; the sizes are nested. The table gives nearest-rank 2.5 / 50 / 97.5 percentiles of the **two** disjoint 32-group medians per family, not a reliable 95% sampling interval. With only two observations the nearest-rank median is the lower one, and the endpoints are simply the two observed medians. Therefore the verdict is sensitive to cohort allocation and does not establish a population shift. All sizes, exact medians, and placements are in TABLES.json.

| Family | S2 | E8 | Early occupancy | Late occupancy | Late − early |
|---|---|---|---|---|---|
| LF4-TC6 | 53.5 / 53.5 / 56.5 | .20465 / .20465 / .23960 | .01736 / .01736 / .02083 | .04514 / .04514 / .05903 | .02778 / .02778 / .03125 |
| K0 | 72.5 / 72.5 / 77.5 | .42248 / .42248 / .44839 | .11111 / .11111 / .12153 | .08681 / .08681 / .10069 | −.01389 / −.01389 / 0 |
| Eye | 66 | .227 | 4/144 = .02778 | 11/144 = .07639 | 7/144 = .04861 |

Eye placement in LF4 is outside / inside / outside / outside / outside in the table's order; in K0 it is outside all five. Placement uses the previously published rounded .227; the Eye control uses 15/66. Occupancy counts equalities after first mismatch at offsets 1–4 and 5–8, using existing opportunities; S2 counts lag hits 1–32 and E8 is lag hits 1–8 / S2.

| Floor | LF4 pass/64 | LF4 leave out | K0 pass/64 | K0 leave out |
|---|---:|---:|---:|---:|
| passages ≥18 | 48 | 12 | 61 | 30 |
| extras ≥13 | 53 | 12 | 62 | 30 |
| max offsets ≥4 | 45 | 12 | 61 | 30 |
| closures ≥69 | 49 | 12 | 61 | 30 |
| noncommuting ≥119 | 51 | 12 | 62 | 30 |
| triangle agreements ≥25, no conflicts | 12 | 44 | 30 | 60 |
| **All six** | **12** | — | **30** | — |

The triangle floor is the binding floor in both samples. LF4 joint rates were 6/32 English and 6/32 Finnish; K0 rates were 16/32 and 14/32. Individual E8 correct counts were LF4 21/32 English, 20/32 Finnish; K0 28/32 and 29/32. Per-language floor counts are in TABLES.json. Closure enumeration is capped at 70; an insufficient lower bound or UNKNOWN closure remains UNKNOWN, not a pass. Passage discovery is the shared canonical detector, so this is not an independent audit of discovery.

Before fresh generation, two step 381 and two step 515 seeds reproduced S2, E8, all 64 lag counts and opportunities, and all six saved floor flags and joint decisions; the projection SHA f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d yielded 66, 15/66, 4/144 and 11/144. Twenty-one boundary/UNKNOWN/conflict toys and all 15 threshold swaps passed. The pre-generation recount reused step 559's independent counter. After generation, a separately written counter was checked against that recount on all 128 graphs, flags and tables and passed the same seed and toy controls; its timing is explicit and does not retroactively make it a pre-generation control. The copied K0 factory matches all 515 factory pins. No harness fixes were needed.

An empty-directory rebuild from the compact fresh ROWS.json reproduced TABLES.json under canonical parsed-JSON equality. FREEZE.json, JOBS.json, ROWS.json, CONTROLS.json, COUNTER_AUDIT.json, FACTORY_PINS.json, PILOT.json, MAIN.json, TABLES.json, REBUILD.json and CLOCK.jsonl are compact receipts under results/lf4_k0_fresh_replication_20261030/. Raw packets and the copied factory remain ignored in generated/. Start 2026-10-30 07:17:40 UTC; checkpoints show completion well inside the three-hour limit, with serial workers. No recovery-gate credit or new cipher signal is claimed.

NEXT: Replicate the frozen comparison with enough independently generated, allocation-matched groups to form many disjoint 32-group cohorts and assess the stability of S2 and late-occupancy placement.
