# REPAIRGUIDE · Step 1462

**Search limited both prior whole-message repair misses.** Readable synthetic text appeared on all eight benchmark releases in both arms. The frozen G-HINT pilot stopped at eight exact returns versus eight for baseline, with zero gains and zero losses. Only opened fi1 went forward to a new C1 check. [Diagnosis](../results/repairguide_1462_20261119/DIAGNOSIS.json) · [Pilot](../results/repairguide_1462_20261119/STAGE2.json)

| Diagnostic releases | Solved | Search-limited | Selection-limited |
| --- | ---: | ---: | ---: |
| Development benchmark with planted exteriors | 8 | 0 | 0 |
| Answer-bearing 1459 panel releases with their actual exteriors | 5 | 2 | 0 |
| Total | 13 | 2 | 0 |

The planted filling beat the best legal bigram incumbent on opened fi1 message 7 (−165,885 versus −260,134, upper bound −101,590) and on dev fi0 message 8 (−180,779 versus −231,439, upper bound −133,542). Both had the planted exterior. The two cases with a different exterior, opened en1 and dev EN_c, admitted the exact planted suffix in their actual exterior and solved it. Opened en0, the matched null and SHUFFLED had no leader to release. Both scrambled seed releases reproduced their scrambled filling at the optimum. [Per-release scores and bounds](../results/repairguide_1462_20261119/DIAGNOSIS.json)

The precommitted rule selected G-HINT because both unsolved releases were search-limited. The fix used the pinned five-gram tables to rank prefixes witnessed by legal endpoint traces, then supplied the CP-SAT hint and branching order. The integer repair objective and C1 stayed frozen. The seven-card check recovered the exact brute-force set across 40 toys and 2,295 fillings. Both fix-off replays matched every deterministic output byte. Six elapsed-time fields made the raw files differ. [Protocol](../results/repairguide_1462_20261119/DIAGNOSTIC_PROTOCOL.md) · [Freeze](../results/repairguide_1462_20261119/FREEZE.json)

The benchmark used eight distinct messages, four English and four Finnish, with the planted exterior and a 600-second cap per arm. Baseline proved the exact filling optimal in all eight. G-HINT found no initial seed in its 30-second feasibility pass on the four English releases. All four Finnish releases had their suffix letters fixed by the endpoint model. The resulting pilot exercised feasibility and fallback on this benchmark and provided no branching comparison. [Paired receipts](../results/repairguide_1462_20261119/STAGE2.json)

| Panel | Plant | 1459 C1 replay | 1462 C1 |
| --- | --- | --- | --- |
| Opened | en0 | Abstain | Skipped by pilot rule |
| Opened | en1 | 1,027/1,027, R2 | Skipped by pilot rule |
| Opened | fi0 | 1,027/1,027, guarded R0 | Skipped by pilot rule |
| Opened | fi1 | Abstain | Abstain |
| Dev | EN_a | 1,014/1,027, R2 | Skipped by pilot rule |
| Dev | EN_c | 1,025/1,027, R2 | Skipped by pilot rule |
| Dev | en1 | 1,027/1,027, guarded R0 | Skipped by pilot rule |
| Dev | fi0 | 1,027/1,027, R2 | Skipped by pilot rule |

The 1459 replay reproduced opened 2/4 and dev 4/4, including exact nine-message re-encryption and certified residual equivalence for each passing return. The matched null, SHUFFLED and both scrambled seeds abstained in replay. The pilot stop skipped their new runs. The known-key round trip reproduced nine messages, and the union replay checked 52,002 message instances. [Replay](../results/repairguide_1462_20261119/STAGE0.json)

Fi1's new repair saved 21 distinct legal fillings after 1.58 million branches in 1,196.3 awake seconds, peaking at 3.01 GiB. The beam reached all 74 released positions after 43,954 alternative prefix checks. The best bigram score improved to −246,006 with the same −101,590 bound. Letter accuracy held at 1,002/1,027, five short of the 1,007 requirement. C1 abstained with a top-20 spread of 25 against its limit of 20. All 21 new certificates replayed every message. [Fi1 seal](../results/repairguide_1462_20261119/PANEL_SEAL.json) · [C1 grade](../results/repairguide_1462_20261119/STAGE3.json)

The L1249 portfolio at 29 cards, names unknown and 3/8 known should rest. En0 lacks a legal seed and fi1 still misses the threshold at whole-message search. The exact-exterior benchmark also left no room for the required two pilot gains. A future repair comparison needs development releases with legal blind leaders and baseline misses before it can justify another panel or a sealed gate.

The run started at 09:36:02 UTC with 92.70 GiB free. At the research checkpoint, 2,630.4 awake seconds had elapsed. All 39 supervised children were reaped, with a 3.27 GiB maximum peak and 91.55 GiB minimum free disk at launch. The first discovery listed filenames broadly. Content reads used named synthetic artifacts, including the read-only lane 1 and lane 3 archives. [Closeout](../results/repairguide_1462_20261119/STAGE4.json) · [Bulk hashes and regeneration](../results/repairguide_1462_20261119/BULK_MANIFEST.json)

NEXT: Build a development benchmark with legal blind leaders and enough baseline misses to measure whole-message guidance.
