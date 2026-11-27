# English joint release with 600 supplied letters

**EN0’s two- and three-move release finished cheaply and added zero rows. EN1 exceeded the projected CPU limit, so no long job was requested.** EN0’s lists still covered 16 of 27 moves when exact replay gave equivalent moves credit. Both readers capped without a key, and the shuffle remains unresolved.

| Practice case | Groups seen | Candidate rows added | Replay-correct rows added | Recall before → after | Enumeration CPU s | Reader outcome and CPU s |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| EN0 | 2,925/2,925 | 0 | 0 | 16/27 → 16/27 | 108.42 | Capped, 1,493.93 |
| EN0 suffix shuffle | 2,925/2,925 | 0 | — | — | 102.12 | Capped, 1,493.64 |

For each pair or triple, the enumerator held the other moves at their archived winner values and allowed the starting deck to vary. Neither case yielded a replacement schedule that fit the 600 supplied letters. The shuffle shared the observed prefixes and move lists with EN0, so the two releases agreed. [EN0 release](../results/jointlong_1889_20261127/jl1889_stage1_en0_release.json) · [EN0 reader](../results/jointlong_1889_20261127/jl1889_stage1_en0_reader.json) · [Shuffle release](../results/jointlong_1889_20261127/jl1889_stage1_shuffle_release.json) · [Shuffle reader](../results/jointlong_1889_20261127/jl1889_stage1_shuffle_reader.json)

The awake clock started at 01:25:04 UTC on November 27 with 112 GiB available. Intake checked the archived hashes for 38 proposals, 38 score files and the three practice packets. The EN0 planted key replayed all nine messages, all 20 toy checks agreed, and three damaged keys were restored. The first intake comparison stopped on numeric field names that the archive stored as JSON strings. Normalizing the field names gave exact agreement before the freeze. The protocol fixed the archived ranking and reader `5abe84da8`, 1,500 CPU seconds per release and per reader, and the EN1 timing sample before the search began. [Intake](../results/jointlong_1889_20261127/jl1889_stage0.json) · [Frozen protocol](../results/jointlong_1889_20261127/jl1889_protocol.json)

## EN1 exceeded the projected CPU limit

Both triples that capped in step 1880 capped again at 1,200 CPU seconds. The four other groups were sampled from the full ranking, excluding those triples, with seed 1889 fixed in advance.

| EN1 group | CPU s | Result |
| --- | ---: | --- |
| 4, 13, 26 | 1,200.012 | Capped |
| 4, 8, 26 | 1,200.029 | Capped |
| 11, 18, 21 | 0.224749 | Ruled out by propagation |
| 3, 9, 21 | 0.000021 | Ruled out by a known conflict |
| 4, 6, 14 | 0.007803 | Ruled out by segment constraints |
| 3, 13 | 0.007401 | Ruled out by segment constraints |

The mean of the six timings, multiplied by 2,925, gives a **lower-bound projection of 1,170,116.99 CPU seconds** when capped runs are charged their caps. The frozen sample deliberately includes the two previously slow triples. To meet the 250,000-second bar, the six cases would have to cost at most 512.82 CPU seconds combined and at least one pinned triple would have to finish. EN0 also missed the requirement to read a deck or add a replay-correct row. Both gates failed, so no request was filed for the 44-hour `jointlong_1889` job. [EN1 timings](../results/jointlong_1889_20261127/jl1889_stage2.json) · [Long-job decision](../results/jointlong_1889_20261127/jl1889_stage3.json)

| Date | Step | Solver and supplied sites | Known letters | Decks read | Budget and measured CPU |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-27 | 1889 | Step 1880 joint release and reader `5abe84da8`, L1249, all 27 sites supplied | 600 | 0/1 English plants attempted by the reader. Shuffle unresolved. | 1,500 CPU s per enumeration and reader, 1,200 per pinned triple and 300 per other timed group. 5,641.76 CPU s measured. |

The run used synthetic practice data. No new readable text appeared. About 194 MiB of copied inputs and scratch were removed. The compact receipts and their hash commitments remain available for verification. [Tracked row](../results/jointlong_1889_20261127/jl1889_tracked_row.json) · [Input hashes](../results/jointlong_1889_20261127/jl1889_inputs.json)
