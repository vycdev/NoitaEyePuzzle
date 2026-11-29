# Two-mover site race · Step 2084

**Readable text appeared on synthetic practice sheets.** With both sites supplied, the reader recovered 12/16 sheets, 8/16 exactly. The opened race read 7/16 sheets and kept 11/16 true extra sites in the last four. Fresh pilot stayed closed. P25 stayed closed.

The archived build matched its recorded hash. Two new known-key sheets replayed 18 bodies. With both sites supplied, 5/8 English and 7/8 Finnish sheets read. Search used 1541.832 CPU seconds across all sixteen. The 4 misses stopped at 651–685 cells covered. The strongest rows exceeded the extra move's 12-card limit in 4 misses. Capped row searches used 282 CPU seconds, with the remaining 18 reserved for naming. [Intake](../results/twomoversite_2084_20261129/STAGE0.json) · [Ceiling](../results/twomoversite_2084_20261129/STAGE1.json)

The old score counted how many cells could land in some legal reading bank. On every English sheet its best branch chose the wrong extra site and counted cells that differed from the planted trajectory. [Independent path check](../results/twomoversite_2084_20261129/CEILING_DIAGNOSIS.json)

| English sheet | Extra letter and uses | Opening rank | Old best and true-pair coverage | Wrong-site cells counted in old best | Supplied-site matches |
| --- | --- | ---: | ---: | ---: | ---: |
| dev-EN1-1 | i ×50 | 60 | 717 / 619 | 248 | 1027 |
| dev-EN1-2 | s ×54 | 64 | 764 / 630 | 198 | 1027 |
| dev-EN2-1 | w ×22 | 38 | 898 / 636 | 109 | 1027 |
| dev-EN2-2 | e ×108 | 79 | 717 / 610 | 308 | 1027 |
| pilot-EN1-1 | w ×27 | 10 | 765 / 635 | 208 | cap |
| pilot-EN1-2 | r ×49 | 63 | 651 / 636 | 500 | cap |
| pilot-EN2-1 | l ×33 | 1 | 692 / 621 | 365 | cap |
| pilot-EN2-2 | n ×66 | 4 | 826 / 673 | 152 | 1027 |

The race ranked each site by the first contradiction in its strongest tested prefix and cut the field from 64 to four. A replay with both moves essential to the recovered text had priority. Development used 9986.565 CPU seconds with a cap of 900 per sheet. The bar was 10 reads and 12 true sites in the last four. The true extra site survived on 4 sheets that still went unread. Earlier contradictions dropped 4 true sites, and 1 started outside the first 64. [Frozen score](../results/twomoversite_2084_20261129/SOLVER_FREEZE.json) · [Development](../results/twomoversite_2084_20261129/STAGE2.json)

The fresh pilot, P25 and all their controls stayed undrawn and used zero CPU seconds. [Pilot status](../results/twomoversite_2084_20261129/STAGE3.json) · [Gate status](../results/twomoversite_2084_20261129/P25.json)

The awake clock started at 2026-11-29T11:13:39+00:00 with a 3.5-hour limit. The original puzzle glyphs stayed closed. The retained builds, sheets and packets support replay. [Tracked row](../results/twomoversite_2084_20261129/TRACKED_ROW.json) · [Retention](../results/twomoversite_2084_20261129/RETAINED.json) · [Reproduction](../results/twomoversite_2084_20261129/REPRODUCE.md)

NEXT: Test exact short-prefix row constraints on the opened sheets to see whether they can refute wrong site pairs before the time budget is spent.
