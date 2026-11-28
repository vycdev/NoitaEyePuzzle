# Starting deck from repeated windows · Step 2007

**The repeated-window score failed its oracle.** None of eight known-key sheets met the required certification, so the run stopped before the information ceiling, withheld recovery or chained read. With the true 16-card move and space times fixed, one wrong deck beat the planted score and three tied it. The other four joint proofs timed out. No new readable text appeared. [Oracle receipt](../results/windowdeck_2007_20261128/STAGE0.json) · [Stage gates](../results/windowdeck_2007_20261128/GATES.json)

| Sheet | Planted votes / available | Best single swap | Oracle result |
|---|---:|---:|---|
| English 1 | 597/749 | 594 | Proof timed out |
| English 2 | 281/296 | 279 | Proof timed out |
| English 3 | 193/197 | 193 | Replay-incompatible tie |
| English 4 | 413/520 | 412 | Proof timed out |
| Finnish 1 | 401/461 | 401 | Replay-incompatible tie |
| Finnish 2 | 300/346 | 300 | Replay-incompatible tie |
| Finnish 3 | 278/321 | 279 | Wrong deck scored higher |
| Finnish 4 | 330/385 | 327 | Proof timed out |

Each witness is one transposition away modulo the full affine gauge. An independent physical-deck replay ruled out all 83 possible space reader sites for each witness with its scored move, even allowing new space times and letter names. The score fits entry maps without requiring a common legal reader bank. The witnesses fail that later replay requirement. Recovery within 16 transpositions with the key withheld remains open. [Witness audit](../results/windowdeck_2007_20261128/WITNESS_AUDIT.json)

## What was checked

An equal source passage gives the relative map (D_0 R_{t_2} R_{t_1}^{-1} D_0^{-1}) because each equal letter applies the same subsequent operation in both bodies. The physical and coordinate models agreed on all 144 planted oracle windows and their 4,120 aligned positions, counting overlaps, and on the 28 detector windows that were whole literal copies. The frozen objective awarded one vote per distinct arrow in each detected window, with individual mismatches allowed. Shared ciphertext prefixes shared space decisions. Step 1225 tested public transports, step 1247 tested conjugacy and step 1969 used windows in a crib join. The ledger had no exact repeat of this experiment. [Protocol](../results/windowdeck_2007_20261128/PROTOCOL.json)

The frozen 2000 reader reproduced the archived English read's plaintext hash with 1,027 decoded characters and nine exact re-encryptions. The 1969 rerun matched the canonical receipt hash for all 148 detected windows across ten archived sheets. The affine distance agreed with 1,740 brute-force toy comparisons. All 12 new sheets round-tripped. The two English and two Finnish development sheets yielded 18, 19, 14 and 16 detector windows respectively. [Intake](../results/windowdeck_2007_20261128/INTAKE.json) · [Draws](../results/windowdeck_2007_20261128/DRAWS.json)

The freeze was pushed at `778914a77` before the draws. The run started at 10:33:00 UTC and reached the oracle checkpoint after 915.588 awake seconds. Intake used 4.480 CPU seconds. Stage 0 used 220.289 CPU seconds including 24.027 for the hot-start searches and all 27,224 fixed-profile transposition checks in the remaining time. Later stages used zero CPU seconds. The run used synthetic inputs and archived framing throughout. Initial discovery enumerated tracked filenames repository-wide. All result content reads used named paths. [Reproduction](../results/windowdeck_2007_20261128/REPRODUCE.md)

The retained 3.53 MiB includes frozen binaries, archived replay inputs, public sources, 12 sheets, evaluator keys and oracle witness decks for reproduction. The receipts record the seeds. Task-local temporary files were removed. [Retention](../results/windowdeck_2007_20261128/RETAINED.json)
