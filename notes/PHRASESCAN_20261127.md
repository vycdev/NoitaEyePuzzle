# Phrase-first passage scan · step 1877

**No public-source set cleared the frozen crib cutoff of 16.** The Federalist and the Book of Common Prayer reached the exact maximum of **15/18** full copies. Their best witnesses met **5/36** forks and **4/15** and **3/15** ties, respectively. At least one control also reached 15, with the caps allowing up to 67 of 200. The run supplied zero positions and produced no readable Eye text. [Source scores](../results/phrasescan_1877_20261127/EYE.json)

| Source | Full maximum | Trimmed maximum | Forks / ties at best full witness | Full upper bound with all forks and ties |
| --- | ---: | ---: | ---: | ---: |
| Book of Common Prayer 1662, FPEC | 15 | 17 | 5 / 3 | 4 |
| The Federalist | 15 | 15–18 | 5 / 4 | 2 |
| Douay–Rheims 1899 | 14 | 14–18 | 6 / 2 | 14 |
| Finlex 39-001/1889 | 14 | 16 | 6 / 5 | 2 |
| Finnish 1933/38 HELFI | 14 | 14–18 | 8 / 5 | 12 |
| King James 1769 Psalms | 14 | 16 | 5 / 3 | 6 |
| Chesterfield’s letters | 14 | 15–18 | 3 / 5 | 1 |
| Kalevala, Crawford | 14 | 18 | 17 / 2 | 3 |
| Kalevala, Finnish | 14 | 16 | 5 / 4 | 5 |
| Kanteletar | 14 | 16 | 3 / 4 | 6 |
| Finnish incantations | 13 | 15 | 3 / 4 | 1 |
| Pascal’s Pensées | 12 | 15–16 | 3 / 3 | 1 |
| Finnish letters (PG45500) | 12 | 15 | 3 / 3 | 0 |
| US Constitution, Archives | 12 | 15 | 3 / 3 | 0 |
| Watts’s hymns | 11 | 13 | 4 / 2 | 0 |
| Finnish proverbs | 7 | 13 | 3 / 2 | 0 |
| Finlex 94-001/1919 | 6 | 11 | 7 / 6 | 0 |
| Noita secret messages | 6 | 11 | 2 / 3 | 0 |
| Newton’s Latin tablet | 1 | 5 | 4 / 4 | 0 |
| Newton’s English tablet | 0 | 6–7 | 4 / 2 | 0 |
| Newton’s Latin commentary | 0 | 6 | 3 / 2 | 0 |
| Noita creation lore, English | 0 | 3 | 13 / 2 | 0 |
| Noita creation lore, Finnish | 0 | 2 | 4 / 6 | 0 |
| Noita Wiki tablets | 0 | 7 | 6 / 6 | 0 |

Ranges give witnessed lower bounds and unresolved upper bounds. Full counts were exact in **72/72** cells and trimmed joins capped in **31/72**. Crawford’s *Kalevala* supplied a set with all **18** trimmed cores, **2** full windows, **3** forks and **4** ties. The table scores the selected full-window witness. Each window in a joint fit must satisfy its own pair’s fork and ties, bounding any all-fork, all-tie set to **14/18** full windows. [Cell receipts](../results/phrasescan_1877_20261127/EYE_CELLS_0.json) · [Second half](../results/phrasescan_1877_20261127/EYE_CELLS_1.json)

## Controls and scope

The 1875 detector and 1761 trims recovered **8/8** held-out sets under each of L1249, W4 and free moves. Each planted tuple appeared in the catalog with its full literal windows in the planned boundary class. A replay under the stricter 1761 detector separately returned **6/120** planned flags. Ninety exhaustive small cases checked the joins and cap bounds. A small-source empty-index error was fixed before freezing. [Plants](../results/phrasescan_1877_20261127/PLANTS.json) · [Index fix](../results/phrasescan_1877_20261127/INDEX_EDGE_FIX.json)

| Geometries | Full median | Full 99th percentile | Trimmed median | Trimmed 99th percentile |
| --- | ---: | ---: | ---: | ---: |
| 100 shifted | 10–15 | 13–15 | 11–18 | 14–18 |
| 100 random-text | 7–8 | 13–16 | 8–18 | 15–18 |
| 200 pooled | 10–14 | 13–15 | 11–18 | 14–18 |

The cutoff uses the upper end of the pooled full-window 99th percentile and requires at least four literal windows. Shifted draws preserve overlap within each alignment group. The control maximum uses all 72 cells by scanning 48 and certifying the other 24 through accent folds or address suffixes. Freeze commit **acf6f54da2** was pushed before comparison. [Controls](../results/phrasescan_1877_20261127/CONTROLS.json) · [Freeze](../results/phrasescan_1877_20261127/FREEZE.json)

The scanner indexed exact-length passages from word starts across consecutive verses, stanzas and blocks. Passages can use different chunks of one edition and normalization. The panel combines step 1875’s editions, committed wiki transcriptions, Newton’s pinned texts and King James Psalms. The 28-field game-cache wording was unavailable. [Provenance](../results/phrasescan_1877_20261127/SOURCES.json) · [Geometry replay](../results/phrasescan_1877_20261127/STAGE0.json)

Started **2026-11-26T22:31:11Z**. Completed stage workloads used **4,279 CPU s**. Retained **114 MiB** of pinned sources, normalized cells and control receipts for replay. [Closeout](../results/phrasescan_1877_20261127/CLOSEOUT.json)
