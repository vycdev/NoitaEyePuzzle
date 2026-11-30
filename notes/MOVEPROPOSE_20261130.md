# Why the 30-cell crib missed the space move

Readable synthetic text appeared. The new chain read 2/4 fresh synthetic sheets. The pilot missed its bar.

| Opened sheet | True size | Forced cards / wires | Compatible moves | Old-chain proposals / rank of true move | Diagnosis | New chain / CPU s |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| EN1 | 11 | 70 / 83 | 1 | 1 / 1 | S | size unresolved / 1,084.41 |
| EN3 | 15 | 3 / 2 | ≥1 | 0 / — | O | Read 1,027, replayed all nine / 1,120.29 |
| FI2 | 12 | 71 / 83 | 1 | 1 / 1 | S | size unresolved / 1,083.22 |
| fresh-EN2 | 16 | 1 / 1 | ≥1 | 0 / — | O | size unresolved / 1,087.98 |
| fresh-FI1 | 14 | 75 / 83 | 1 | 1 / 1 | S | Read 1,027, replayed all nine / 1,106.11 |
| EN2 | 14 | — | — | — | — | Read 1,027, replayed all nine / 623.16 |
| FI1 | 10 | — | — | — | — | Read 1,027, replayed all nine / 1,155.97 |
| FI3 | 8 | — | — | — | — | Read 1,027, replayed all nine / 1,179.21 |
| fresh-EN1 | 14 | — | — | — | — | Read 1,027, replayed all nine / 271.26 |
| fresh-FI2 | 16 | — | — | — | — | Read 1,027, replayed all nine / 57.51 |

S means supplying the size brought back the true move. U means the chain omitted it and the opening admits more than 2,000 legal moves. O records another cause. The tally was **3 S, 0 U, 2 O**, selecting shared sizes. Counts marked ≥ are replay-certified lower bounds. [Rules](../results/movepropose_2130_20261130/PREREG.json) · [Diagnosis and CPU breakdown](../results/movepropose_2130_20261130/STAGE1.json)

EN3 and fresh-EN2 reached their allotted stage time without an opening witness.

The isolated-size chain spent EN1 618.21 CPU s, EN3 458.33 CPU s, FI2 419.38 CPU s, fresh-EN2 583.68 CPU s, fresh-FI1 219.22 CPU s. Its opening formulas, move enumeration and judges are timed separately in the receipt.

The earlier two-wire result on EN1 was a lower bound. At the supplied size the longer query proved all 83 wires. The three recovered true moves each ranked first.

The frozen cc2123-v1 build and three links matched their hashes. A new key and ciphertext gave a zero-double, 1,027-cell round trip. The archived fresh FI2 recovered all 1,027 cells and replayed all nine bodies in 155.79 CPU seconds. [Replay](../results/movepropose_2130_20261130/STAGE0.json)

The proposer matched brute force on 12 toys and accepted all 10 separately pinned legal assignments. One solver reused opening clauses across all sizes, with 1,080 CPU seconds for proposals. The starter kept the card positions from each opening witness and filled the unobserved positions from the sheet's seed. [Checks](../results/movepropose_2130_20261130/STAGE2_CHECKS.json) · [Freeze](../results/movepropose_2130_20261130/CC2130_FREEZE.json)

Development rescued 2/5 misses and retained 5/5 former reads in 8,769.12 CPU seconds. Reads required at least 1,007 names and exact re-encryption of all nine bodies. The number matching all 1,027 names was 7. Each sheet had a 2,400-CPU-second allowance. [Development](../results/movepropose_2130_20261130/STAGE2.json)

| Fresh sheet or control | Verdict | Named cells | CPU s |
| --- | --- | ---: | ---: |
| W4 | Unresolved | — | 1,086.07 |
| fresh-EN1 | size unresolved | 0 | 1,084.03 |
| fresh-EN2 | size unresolved | 0 | 1,086.85 |
| fresh-FI1 | Exact replay | 1024 | 167.63 |
| fresh-FI2 | Exact replay | 1027 | 1,102.42 |
| tree-shuffle | Keyless | — | 3.83 |

The pilot outputs were sealed before grading. W4 reached the shared proposal cap with zero candidates. Fresh-FI1 differs in 3 names, and its legal key reproduces every glyph. [Pilot](../results/movepropose_2130_20261130/STAGE3.json) · [PG 79073](https://www.gutenberg.org/ebooks/79073), [PG 79023](https://www.gutenberg.org/ebooks/79023), [PG 77339](https://www.gutenberg.org/ebooks/77339), [PG 77459](https://www.gutenberg.org/ebooks/77459)

P40 stayed unsealed. The run started at 09:50:25 UTC. The initial filename inventory went beyond the input list. The research reads used the named synthetic archives. The retained files provide the solver pins, sheets and replay receipts. [Inventory](../results/movepropose_2130_20261130/RETAINED.json)

NEXT: Benchmark a compact opening formula that links repeated glyphs on fresh English practice sheets with the sizes withheld.
