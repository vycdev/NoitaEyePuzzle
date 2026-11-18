# VALUEFIRST · step 1428

**Readable synthetic text appeared in all four answer-guided walks.** Choosing letters first exposed hidden text immediately. The full-path rank cost rose on all four cases and 0/4 comparisons met the frozen rule. The pilot, half-known panel and shuffle were withheld.

The new solver sets the observed card at the chosen letter’s reader position, links the next deck transition and propagates. It advances to another letter even if some earlier move rows still have multiple legal choices. Step 1379 required move splits to explain each letter before continuing. Candidate letters use the frozen order-5 language score and the already determined left neighbours. Queue priority keeps the existing language and progress formula.

|Case|Full planted rank product, baseline → value-first|First reveal depth|Baseline binary splits → value-first move splits before reveal|Value ranks, first / rank ones / maximum|Walk rule|
|---|---:|---:|---:|---:|---|
|en0|8 → 7.126e+63|29 → 0|5 → 0|1 / 118 of 239 / 26|Miss|
|fi0|65,536 → 2.412e+158|58 → 1|43 → 0|4 / 195 of 465 / 23|Miss|
|en1|2,048 → 5.621e+151|86 → 0|43 → 0|1 / 231 of 462 / 26|Miss|
|fi1|128 → 1.132e+142|56 → 0|21 → 0|1 / 198 of 448 / 17|Miss|

The full-path measure multiplies the planted sibling’s ordinal rank in the queue from root to certificate. Ties use enqueue order. The frozen rule required a 100-fold reduction on fi0 and en1 and no increase on en0 or fi1. The first-reveal child-count products from step 1427 were 32, 2^43, 2^43 and 2^21 in table order. Those dropped to 1, 26, 1 and 1. Three trees revealed one letter at the root. The 5,000-record fi0 prefix and all four original walks matched. [Baseline](../results/valuefirst_1428_20261118/STAGE0_BASELINE.json) · [Rule](../results/valuefirst_1428_20261118/WALK_RULE.json)

The language ranks in the table count siblings surviving propagation. The receipts give raw language ranks, surviving language ranks, queue ranks and move splits between reveals. All four walked paths recovered 1,027 characters and independently replayed all nine messages. [Walks](../results/valuefirst_1428_20261118/STAGE1.json) · [Audit](../results/valuefirst_1428_20261118/WALK_AUDIT.json)

|Panel|C1|R2|Guarded R0|
|---|---|---|---|
|en0, fi0, en1, fi1|Unrun|Unrun|Unrun|
|Shuffled null|Unrun|Unrun|Unrun|

The frozen screen withheld the seven-card and supplied-move search checks, 600-second pilot depths, full panel and optional plants. The practice walks give no fresh-gate credit. The null remains unmeasured and no gate handoff was opened.

|Date / step|Solver and settings|Known|Development result|Budget|
|---|---|---|---|---|
|2026-11-18 / 1428|Indexed value-first W4, 29 cards, names and moves unknown, supplied readers|50% (511/1,027)|Walk rule stopped (0/4 component checks passed). Recovery panel unrun.|600 s cap per planted walk|

Started at 17:31:36 UTC with 90 GiB free as rounded down by `df`. The recorded children used a 4 GiB memory watchdog and a 6 GiB disk floor, with up to two workers. The ranking audit ended at 582 awake seconds and independently rescored 41,825 choices. All puzzle data were synthetic practice inputs. [Children](../results/valuefirst_1428_20261118/CHILDREN.json)

NEXT: On fresh synthetic W4 plants, measure whether scoring short suffix blocks jointly improves the rank of the planted letters.
