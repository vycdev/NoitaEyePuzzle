# Completion and interpretation

The source, menu, design, and controls were pinned in `STARTED.json` before running controls. Their hashes are included in `CONTROL_RESULTS.json`; no code or menu edits followed the run. The controls used only synthetic inputs.

## Exactness argument

Let the concatenated transformed bodies contribute scalar digits `d[0..3N)`. For width `B`, complete output block `k` and column `j` depends on exactly `d[3Bk+j]`, `d[3Bk+B+j]`, and `d[3Bk+2B+j]`. The third coordinate is the largest, and the generated triples are sorted by that coordinate. Once an ordered body prefix contributes `L` scalar digits, every triple with third coordinate `< L` is fully determined and no later body can change it. Therefore decoding those triples exactly once when the prefix grows yields the support for the known part of the global output. The final incomplete block is omitted by the same `G+3B <= 3N` condition as the model.

Each branch appends one unused body in ascending index order and one of all six slot permutations. The mutable path retains the entire selected order and axes, so this enumerates every one of `8! * 6^8` full assignments absent a resource cap. A branch is safely pruned only when already-decoded output support exceeds 30: support is monotone as future output labels are added. Exhaustion without a terminal is an exact exclusion under the stated coordinate model. A node/time cap is `CAPPED_UNKNOWN`, never exclusion. A terminal is a full order/axes/support witness, not plaintext recovery.

## Frozen-control results

All three tiny cases at B=2, 5, and 7 completed without caps. Independent exhaustive enumeration of all 24 orders and 1,296 axis assignments found minimum supports 13, 11, and 10, respectively; the DFS excluded all three under cap 6. The DFS support/witness decision was checked against this brute-force result.

All five planted full-size positives passed an independent literal inverse/forward round trip and prefix-support check. The DFS found witnesses for B=136, 200, and 300 (833, 1,878, and 10,316 extensions). B=457 and 914 hit the frozen 100,000-extension cap (approximately 0.66s and 1.20s) and are unknown, despite the separately verified planted witness. This shows the proof search may fail to find a witness before its budget even on positives.

For each of the five fixed iid nulls, widths 136, 200, and 300 were exactly excluded under cap 30. At width 457 and 914, all five hit the node cap and remain unknown. Thus this frozen calibration supports discrimination through B=300 on these controls; it provides no calibrated conclusion for B=457 or 914. Five null samples are a small calibration set, not a population-level power estimate.

No actual ciphertext data was read or screened, and no rejection claim is made. A future approved actual run must use these exact pinned bytes/menu or a separately reviewed freeze, report `CAPPED_UNKNOWN` as such, and keep any actual rejection separate from synthetic calibration. The positive witness output can be independently replayed from its order, axis indices, and support alphabet in `CONTROL_RESULTS.json`.
