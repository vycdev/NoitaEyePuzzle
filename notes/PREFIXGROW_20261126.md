# Time-ordered prefix growth for W4 · Step 1841

**The 837-position W4 question remains open.** Stage 0 stopped at the duplicate check. Step 1345 already tried the proposed time order on a deck reader. It carried every surviving partial key through the supplied text, one read at a time. Step 1841 produced no new readable text. [Stage 0](../results/prefixgrow_1841_20261126/STAGE0.json)

## What matched

Step 1345 visits the supplied cells by message depth, breaking ties by message order. Each cell expands every surviving partial reset-deck naming and its associated move-row domains. It carries the full set of legal successors into the next cell and leaves unseen names unassigned. There is no width pruning inside the supplied prefix. Nine toy key sets matched brute force over 879,120 trials. The earlier guarded formula in step 1570 carried a single model as a search hint, and step 1285 attempted a census at one depth. Step 1345 is the match for the time-ordered, lossless carry specified in the stop rule. [Implementation](../scripts/bs1345_search.cpp#L29) · [Event order](../scripts/ry1344_search.cpp#L38) · [Step 1345](BINDSETS_20261117.md) · [Step 1570](WALLGROW270_20261121.md) · [Step 1285](TCSTALL_20261110.md)

| Prior 29-card case, eight unknown move rows | Supplied cells completed / 253 | Peak partial name bindings | Peak move-domain combinations | Elapsed s |
| --- | ---: | ---: | ---: | ---: |
| English | 54 | 64,386 | 5,977,034 | 16.73 |
| Finnish | 57 | 1,439,442 | 4,285,536 | 15.65 |

All six prior harder cases reached a 768 MiB memory cap within their supplied prefixes and certified zero reads. Their six matched shuffles also stopped before reaching any changed cell. Peaks can include successors from the unfinished cell. The prior test used the narrower L1249 move law and represented moves as correlated domains. The saturation counts measure those 29-card cases. The W4 SAT projection, its per-depth counts and the 1837 shuffle outcome remain unmeasured. [Prior outcomes](../results/bindsets_1345_20261117/STAGE1.json)

## Tracked number

| Step | Tier | Model and supply | Reads and controls | CPU budget |
| --- | --- | --- | --- | --- |
| 1841 | 1 | W4, 83 cards, 27 supplied reader sites, planned L = 93 / 80 / 67 / 50 | Duplicate stop. Zero launches at every rung and on the shuffle. No full-supply oracle or qualifying rung. | 2,400 CPU s planned per deck, zero solver CPU spent |

The UTC start was **13:45:14** on November 26, 2026. The stop preceded the new input hash and key replay pass. The original input hashes and 36 fresh-deck bidirectional message replays remain in step 1837's receipts. The Eye CSV stayed closed. No solver scratch was created. [Reader and deck pins](../results/prefixw4_1837_20261126/STAGE0.json) · [Mask and shuffle pins](../results/prefixw4_1837_20261126/STAGE1.json)

NEXT: Derive a certified lower bound on the number of distinct early W4 prefix states from legal move variations that preserve the supplied letters.
