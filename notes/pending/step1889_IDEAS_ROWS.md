# Step 1889 · English joint release at 600 letters

The English practice deck and its shuffle each finished the two- and three-move search with zero additions, and both readers capped without a key. Both slow EN1 triples capped again, putting the six-group projection above the long-job limit and leaving the job unrequested.

| Tier 1 row | Hypothesis and test | Result |
| --- | --- | --- |
| 1889-EN0 | A full pair and triple release can add replay-correct move rows or let the frozen reader read EN0 at 600 supplied letters. | NOTHING for the release. All 2,925 groups in 108.42 CPU s, 0 additions, 0 replay-correct additions, recall unchanged at 16/27. Reader capped in 1,493.93 CPU s, no key. [Release](../../results/jointlong_1889_20261127/jl1889_stage1_en0_release.json) · [Reader](../../results/jointlong_1889_20261127/jl1889_stage1_en0_reader.json) |
| 1889-SHUFFLE | Apply the same release and reader allowances to the matched suffix shuffle. | UNCLEAR. All 2,925 groups in 102.12 CPU s with 0 additions. Reader capped in 1,493.64 CPU s without a key or a keyless proof. [Reader](../../results/jointlong_1889_20261127/jl1889_stage1_shuffle_reader.json) |
| 1889-EN1 | Retime the two capped triples and four presampled groups. Require one finished triple and at most 250,000 projected CPU s. | COST STOP. 0/2 triples under 1,200 CPU s each. Four other groups used 0.240 CPU s combined. Lower-bound projection 1,170,116.99 CPU s. EN0 added no replay-correct row or read, so neither gate passed and no 44-hour job was requested. [Timings](../../results/jointlong_1889_20261127/jl1889_stage2.json) · [Decision](../../results/jointlong_1889_20261127/jl1889_stage3.json) |

| Date and step | Solver and framing | Known letters and reads | Budget |
| --- | --- | --- | --- |
| 2026-11-27 · 1889 | Step 1880 joint release, frozen reader `5abe84da8`, L1249 on 83 cards with all 27 sites supplied | 600/1,027, 0/1 English reader attempts, shuffle unresolved | 1,500 CPU s per enumeration and reader, 1,200 per pinned triple, 300 per other sample, 5,641.76 CPU s measured. [Tracked row](../../results/jointlong_1889_20261127/jl1889_tracked_row.json) |
