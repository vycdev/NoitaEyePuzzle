# FRONTSTRIDE · November 19, 2026

**Readable English and Finnish appeared in the opened floor-00 controls.** Both recovered all 1,027 letters and reproduced all nine ciphertexts.

## Replay and trace

The run started at 11:44:52 UTC with a 12,600-second awake limit. The archived frontier adapter, language tables and C1 selector matched their SHA-256 pins. The Finnish stride-15 replay expanded 6,724 nodes in 120 seconds, or 56.03 per second, against the archived 52.02 per second. The 7.7% difference cleared the 25% precheck. [Pins](../results/frontstride_1467_20261119/PINS.json) · [Replay](../results/frontstride_1467_20261119/STAGE0.json)

The first wrapper attempt paired stride readers with floor-coordinate observations and stopped before expansion. The corrected wrapper rebuilt the graph and checked it byte for byte against the archived native input, apart from the cap. A receipt-reader correction then reused the completed native outputs. [Correction](../results/frontstride_1467_20261119/REPLAY_INPUT_CORRECTION.json)

| Opened case | Expansions | Mean expansion | First failing link |
|---|---:|---:|---|
| Finnish floor-00, gate seed | 393,293 | 1.18 ms | Completed at decision depth 63. The planted branch held rank 1 at completion. |
| Finnish stride-15, gate seed | 58,454 | 20.50 ms | COST. The depth-5 branch entered at rank 2 with zero suffix letters read. It remained queued at rank 16 when time expired, with zero beam evictions. One alternative at depth 5 expanded while it waited. |
| English stride-01, 1412 seed | 257,563 | 1.24 ms | ORDER. The depth-83 branch had all 578 suffix letters. It entered at rank 1,650 and was evicted at rank 3,215 after 13.27 seconds, before that state expanded. |

The observer recorded branch splits, rankings, evictions, legal child counts and exclusive timing. The timed solver received no answer file. The offline verifier reconstructed the planted domains and checked the chosen arm after each attempted decision. It found no legality or propagation rejection on a compatible planted path. The reader timing covers partial traversal and full-leaf evaluation, including its embedded old four-gram calculation. The main search score was timed separately. [Frozen rules](../results/frontstride_1467_20261119/PROTOCOL.json) · [Trace](../results/frontstride_1467_20261119/STAGE1.json)

Finnish stride cost 17.3 times as much per expansion as Finnish floor. Composing the possible card moves accounted for 11.70 ms per expansion and permutation matching for 7.55 ms. Reader traversal accounted for 0.017 ms. The frozen split rule chose COST because 578 suffix letters remained unread in Finnish and all 578 had been read in the English state. English's beam eviction remains an independent failure. The incoming state that displaced the complete planted state had read 486 suffix letters. Its priority was −1.667 against the planted state's −1.722. [Split rule](../results/frontstride_1467_20261119/SPLIT_RULE.json)

## Exact propagation change

The new engine builds lookup tables for unions of four adjacent row masks when a non-floor composition needs a wide union. The table contains the bitwise OR for each selected subset of those rows. A lookup selects one subset per four rows and ORs their masks. Source masks remain fixed during each table's lifetime. Sparse masks keep the direct scan. The two implementations reduce the same cells in the same order. The beam, language tables and C1 selector are unchanged.

On 24 exhaustively checked seven-card toys, the solver kept all 78 distinct text certificates supported by 132 legal keys. All 12 stride toys exercised the new lookup, for 53,048 lookups in total. The 12 floor toys followed the original path. Each returned witness independently reproduced its ciphertext. [Toy checks](../results/frontstride_1467_20261119/TOYS.json)

The two full-size floor replays kept the same certificate text sets and returned the original byte strings. English took 615.93 seconds against 570.22 seconds at baseline, and Finnish took 476.03 against 424.87. Both ratios cleared 1.25. [Replays](../results/frontstride_1467_20261119/STAGE2.json) · [Fix freeze](../results/frontstride_1467_20261119/FIX_FREEZE.json)

## Paired stride pilot

| Case, 1,200 s cap per engine | Old frontier | New frontier | Planted path |
|---|---|---|---|
| Finnish stride-15 | 58,858 expansions, zero certificates, C1 abstained | 72,813 expansions, zero certificates, C1 abstained | Both queued at depth 5 with zero suffix letters read. |
| English stride-01 | 257,563 expansions, 3,208 legal certificates, C1 abstained | 257,563 expansions, 3,208 legal certificates, C1 abstained | Both evicted the fully read state at depth 83. Best retained text matched 962/1,027 in both arms. |

Finnish composition time dropped from 11.60 to 7.58 ms per expansion. The new engine expanded 23.7% more states. The two engines made identical decisions through the 58,857 finished Finnish expansions they shared. The entire English expansion sequence matched, and neither arm had an English certificate at the readability floor. The pilot passed its floor timing check and missed both recovery routes. The fresh panel, matched null, and two additional floor regressions stayed behind that rule. [Pilot](../results/frontstride_1467_20261119/STAGE3.json) · [Decision parity](../results/frontstride_1467_20261119/PILOT_PARITY.json) · [Panel disposition](../results/frontstride_1467_20261119/STAGE4.json)

| Tracked configuration | Known letters | Cap | Result |
|---|---:|---:|---|
| L1249, names unknown, 29 cards, readers drawn from family F, true layout supplied | 449/1,027 (7/16) | 1,200 s per engine and case | Opened stride pilot 0/2 old and 0/2 new. Fresh panel and matched null withheld. |

This was synthetic practice. The timed solver used the supplied layout and no planted answer. The pilot completed in 4,333.4 measured awake seconds. Its results carry zero fresh-gate credit. [Bulk manifest](../results/frontstride_1467_20261119/BULK_MANIFEST.json) · [Reproduction](../results/frontstride_1467_20261119/REPRODUCE.md)

NEXT: Verify complete candidates as they enter the frontier, before beam eviction, and test the English stride-01 replay under unchanged C1.
