# Canonical prefix classes for the 37-card English practice deck

**Canonicalization preserved the tiny key sets. The opened English pilot recovered no hidden text and stopped at the frozen 5 GiB memory limit.** The last snapshot had 29 of 36 root pieces closed, zero prefix classes and 48,421 conflicts. The failed pilot closed the fresh English and optional Finnish stages. [Tracked row](../results/prefixclass37_1675_20261123/TRACKED_ROW.json)

## Prefix observation

The 1665 formula uses identity-first SAT phases and blocks complete move tables after replay failure. Its clauses allow distinct legal choices for unused moves. The 1606 full decoder checks physical replay, and lz1333 traces card origins lazily. Neither supplies canonical move-table clauses to the 1665 prefix formula.

At 960 supplied letters, the opened English pilot applied 23 of 27 move rows. All 37 destinations were observed in 22 of those rows on the planted key. Its one partly observed used row had 20 observed destinations. Finnish applied 24 rows, with full observation in 21 and 17, 33 and 34 observed destinations in the other three. English began with 16 live root pieces versus Finnish’s 12 in step 1668. Most of the English table participates in supplied reads, so the difficulty may lie in choosing the observed routes before replay has a chance to discard duplicate completions. These are two opened examples. The receipt includes frequency, root-domain observation bounds and planted observation counts for every letter. [Stage 0](../results/prefixclass37_1675_20261123/STAGE0.json)

## Exactness and measurement

A move destination is observed when the glyph in that slot can be traced to a supplied read below that point in the prefix trie. Two keys with the same reset deck and the same pull entries on all such paths give the same traced reads and have the same observed entries. The new clauses use the first legal completion in physical destination order, preferring the baseline pull at each site. During hidden replay, the solver branches only when tracing the next ciphertext glyph requires an unspecified move entry. At a successful leaf any still-unspecified entries can be legally completed.

Literal enumeration tested 105,912 assignments over eight 5–7-card plants and two matched impossible shuffles. The original 876 prefix keys reduced to 36 canonical classes. Exhaustive lazy replay reproduced all 31 legal full keys and all 25 distinct texts, summed across cases. Both shuffles kept prefix classes and had zero legal full keys. The first check stopped at a deck accessor. Bit-deck glyph membership was repaired and the suite passed before the pilot froze. [Exactness](../results/prefixclass37_1675_20261123/STAGE1.json) · [Freeze](../results/prefixclass37_1675_20261123/FREEZE.json)

| English pilot | Awake / CPU seconds | Root pieces closed | Conflicts | Prefix results |
| --- | ---: | ---: | ---: | ---: |
| Step 1668 stock, time cap | 1,498.48 / 1,465.52 | 34/36 | 462,164 | 0 keys |
| Step 1675 canonical, memory cap | 364.74 / 352.68 | 29/36 | 48,421 | 0 classes |

Both runs started with the same 20 closures and the same root cubes. The canonical run reached 24 closures at 137.13 seconds and 29 at 324.77 seconds. Its last snapshot was at 355.28 seconds. The observed rate after the initial split was 1.67 root closures per minute through that snapshot, compared with 0.57 through the longer stock run. The 1668 log is empty and its retained snapshot gives initial and final counts. The canonical run ended before a comparison at equal elapsed time. [Comparison](../results/prefixclass37_1675_20261123/PILOT_COMPARISON.json) · [Pilot](../results/prefixclass37_1675_20261123/STAGE2.json)

The canonical formula added 5,527,479 clauses and 2,369,437 variables to the stock formula. One partially observed row accounted for 933,460 of the 1,029,601 decision-diagram nodes. Peak RSS reached 5.14 GiB before the one-worker watchdog reaped the process. The controller labeled this an error with a memory watchdog reason. The tracked row records the specific memory cap. The fresh English plant and shuffle and optional Finnish shuffle stayed behind the pilot gate. The historical Finnish shuffles reached 20,404 and 21,382 raw keys, so this run supplies no new class counts on those shuffles.

The run began at 07:31:05 UTC on November 23, 2026. The frozen generator, compact receipts and 647,858 bytes of ignored pinned inputs, timer and snapshots remain for reproduction. The pilot found no key. All inputs were synthetic and the run earned zero actual-puzzle recovery-gate credit. [Start](../results/prefixclass37_1675_20261123/START.json) · [Retention](../results/prefixclass37_1675_20261123/RETENTION.json)
