# Step 2122 · Tier 1 rows

Both old English sheets became readable when the solver received the right move size and had enough time in one try. The revised schedule read two of four new English sheets and the Finnish sheet, so the next sealed test stayed closed even though all four controls were ruled out.

| Date | Step | Solver | Family and setting | Known cells per body | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-30 | 2122 | cs2122-v1 | Separator, move size 8–16 withheld | 30 | Fresh English 2/4 exact, Finnish 1/1 exact, fresh and opened controls 36/36 sizes keyless with checked proofs. P38 gated. | 2,400 CPU s per sheet, two workers, 7,607.59 CPU s in the fresh pilot. [Tracked row](../../results/englishcrib_2122_20261130/TRACKED_ROW.json) |

| Step | Tier | Hypothesis | Test | Result |
| --- | ---: | --- | --- | --- |
| 2122 / 1 · Supplied move size | 1 | A longer uninterrupted reader visit can recover the two opened English sheets. | Run the frozen reader at each true size for up to 1,200 CPU s and profile the proof formula. | **SUPPORTED on both development sheets.** Exact at 434.73 and 266.63 CPU s. Initial builds finished in 7.14–7.66 CPU s on EN2. Later refinement rounds and a native CPU accounting error explain its proof caps. [Report](../ENGLISHCRIB_20261130.md) |
| 2122 / 2 · Proof-first reader | 1 | Checked proof slices can focus longer reader visits on the sizes most likely to read, with the size withheld. | Freeze 95 CPU s per proof size and up to 480 CPU s per reader visit before drawing five plants and a tree-preserving shuffle. | **PILOT FAIL.** Both English misses received a 480-second true-size visit. Two English and one Finnish sheet read exactly. All four controls had nine verified proofs. P38 and Eye pricing remained gated. [Report](../ENGLISHCRIB_20261130.md) |
