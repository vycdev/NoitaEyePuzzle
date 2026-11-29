# Reader reach · Step 2056

**Readable practice text appeared at sizes 12, 14 and 16. co2012-v1 passed Gate R.** With the correct starting deck and advance, the unchanged reader searched sizes 2–35 with zero known letters and a cap of 1,200 CPU seconds per sheet. [Freeze](../results/readerreach_2056_20261129/FREEZE.json) · [Results](../results/readerreach_2056_20261129/STAGE2.json)

| Fresh move size | Reads | Total CPU seconds per sheet |
| --- | --- | --- |
| 12 | 4/4 | 326.1–373.7 |
| 14 | 4/4 | 330.1–383.8 |
| 16, information rung | 2/2 | 44.7–44.8 |

All ten reads recovered the planted size and matched 1,022–1,027 characters. Seven texts were exact. Both versions re-encrypted to the same nine bodies for every read, certifying the 12 character differences. Gate R required at least 3/4 qualifying reads at each of sizes 12 and 14. All four controls capped without a legal key. Best coverage was 661 for W4, 642 for the glyph shuffle, and 723 and 777 for the decks with eight card swaps. [Output seal](../results/readerreach_2056_20261129/STAGE2_SEAL.json)

## Pilot and CPU cost

| Pilot sheet | Result | CPU seconds | Covered cells | Size found |
| --- | --- | ---: | ---: | ---: |
| Size 12 English | Read | 406.8 | 1,027 | 12 |
| Size 12 Finnish | Read | 326.0 | 1,027 | 12 |
| Size 14 English | Read | 373.8 | 1,027 | 14 |
| Size 14 Finnish | Read | 330.4 | 1,027 | 14 |

The pilot read 4/4 at a 900-second cap. Each size-12 and size-14 plant spent about 300 CPU seconds on the size-16 opening search. The four controls took 4,800 of the fresh panel’s 7,704 CPU seconds. The receipts time each fixed-size scout and group flexible epochs by ending width. The native reader can change width inside those epochs and reports one combined timer for the two- and three-card prelude. [Pilot and per-width CPU](../results/readerreach_2056_20261129/STAGE1.json)

## Eight missing cards

The hash-matched dh2050-v1 read 1/2 size-12 sheets with eight holes and the move withheld. Finnish read exactly in 402.0 CPU seconds. English capped at 600.0 seconds with 893 projected cells and 275 cells reached by strict replay. The full-deck reader covers both requested sizes in step 2052’s bracket. The hole result shows partial transfer at size 12. Wrong-card repair still needs a trial at these sizes. Step 2052 also found a matching non-deck tracker. [Hole comparison](../results/readerreach_2056_20261129/STAGE3.json) · [Order calibration](ORDERCAL_20261129.md)

## Verification

The binary, both models, the archived English input and its selected read matched their frozen hashes. Native transcript timings varied. The known-key size-14 check replayed all nine bodies. Step 2012 had earlier development reads at sizes 16 and 21. The step 2052 generator used Gutenberg 5186 and 13691 with exact shared openings and zero doubles. The Finnish book also contributed to the frozen language model. [Intake](../results/readerreach_2056_20261129/STAGE0.json) · [Reproduction](../results/readerreach_2056_20261129/REPRODUCE.md)

The run started at 01:33:45 UTC and reached closeout after 6,825.6 awake seconds. No Eye glyph file was opened. The frozen executables, fresh sheet manifests and replay files occupy 6.33 MiB of ignored storage. [Retained files](../results/readerreach_2056_20261129/LOCAL_MANIFEST.json)

NEXT: Test the eight-hole reader on fresh size-12 practice sheets with the true move size supplied.
