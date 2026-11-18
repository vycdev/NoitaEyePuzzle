# BANKFINISH · step 1396 · lane 2

**Readable synthetic puzzle text appeared. 2/3 completed development plants returned at least 98%. The null was clean. Fresh sealed gate handoff withheld.**

All 970 preserved manifest files matched their hashes. The known-key control independently reproduced nine messages and 1,027 characters.

FI_c first lost its planted state at depth **14**, expansion **7,483**, rank **3,913**. The cutoff was **5.16005177e-05** priority units above it (-1.967587067 versus -1.967638668). Of the surviving states, 3,912 had higher priority and 0 tied. The planted state had scored 460 unknown characters, versus 378 at the cutoff and 381.0 on average across survivors. FI0's 10,000-expansion control produced the exact certificate and kept its planted path. Both prefixes matched the frozen expansion-order hashes.

The search was frozen at a nominal **60,000 states** within the 256 MiB frontier estimate. Compact states omit domains already singleton at the root and raise the resolved-character bonus from 0.35 to 0.75. Dense states use their original storage and priority. Frequency branching remains in place. The seven-card checks matched **15 keys and texts from 102,966 trials** before and after the search change. The Stage 2 control returns were EN_a 1,027/1,027 with identical text, FI0 1,027/1,027 with identical text. Stage 2 targets were FI_c 1,027/1,027 best, 1,025/1,027 selected in 1,200.1 s, EN_b 989/1,027 best, 989/1,027 selected in 1,200.1 s. The exploratory return below 98% is a false accept.

|Frozen-rule replay|Sets|R0 returns / false accepts|R2 returns / false accepts|R2R0 returns / false accepts|
|---|---:|---:|---:|---:|
|1383|27|13 / 0 | 16 / 0 | 16 / 0|
|1385|4|2 / 0 | 3 / 0 | 3 / 0|
|1388|74|3 / 0 | 2 / 0 | 3 / 0|
|Total|105|18 / 0 | 21 / 0 | 22 / 0|

**R2R0** was frozen before the development panel. The fallback uses the original order-four floor of −2.46 and the original margin and cluster parameters. The 1383 replay matched available raw L1249 certificate selections and composed the audited, per-set decisions for the large exact census and W4 sets. The W4 bulk is absent from the allowed inputs. The 1388 count includes the interrupted empty null and empty intermediate sets, with the finite seven-card sample reported separately. On saved EN_b certificates, R2 abstained and R2R0 selected all 1,027 planted characters.

|Case|Returned|Best candidate|Certificates / readable|Decode seconds|Builder worker-s|Status|
|---|---:|---:|---:|---:|---:|---|
|gate_null|—|—|0 / 0|520.3|5,388.8|UNSAT|
|FI_c|1,025/1,027|1,027/1,027|99 / 96|1,200.1|5,391.4|CAPPED|
|EN_b|—|989/1,027|62 / 2|1,200.1|5,389.3|CAPPED|
|EN_c|—|—|— / —|—|—|Time limit, 4,171 s left at dispatch versus 4,750 s projected|
|FI_b|1,027/1,027|1,027/1,027|1 / 1|0.5|5,383.8|ALL|

The null started with a 1,200-second cap and exhausted its search in 520.3 seconds, with zero pruning and zero certificates. Every returned key independently reproduces all nine ciphertexts. Each returned witness and its planted key certify the same ciphertext for every residual difference. FI_b used six frozen pool seeds and 5,383.8 builder worker-seconds, followed by 203.7 seconds of probing. EN_c's fixed restarts need a nominal 3,000 seconds on two slots and another 1,200 seconds for decoding. About 4,060 seconds remained at the end of Stage 4. The named plants are opened development cases from step 1372. No Eye input or fresh-gate credit.

Start **2026-11-18T00:27:40+00:00**. Closeout started at **8,644.6/12,600 awake seconds**. Initial free disk **77.82 GiB**. A trace restart briefly overlapped four native children for about eight seconds while the two interrupted logging children were being reaped. The corrected trace and subsequent runs used two numerical workers. Early discovery listed task-number-matched result filenames and expanded a dated-note search beyond the named sources. Those extra notes supplied no inputs. [Receipts](../results/bankfinish_1396_20261118/)

|Date|Step|Solver|Model|Known|Development result|Budget|
|---|---:|---|---|---|---|---|
|2026-11-18 | 1396 | compact wider frequency beam + R2R0 | L1249, 29 cards | 3/8 | 2/3 completed plants ≥98%, null clean | 1,200 s per decode, 5,400 worker-s per rebuild, 3.5 h awake|

NEXT: Test a fixed 1,200-second portfolio that splits time between the original and wider beams, with unchanged R2R0, on the preserved EN_b and FI_c banks and matched null.
