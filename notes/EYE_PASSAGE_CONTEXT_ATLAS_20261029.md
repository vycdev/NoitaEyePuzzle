# Frozen Eye passage context atlas — October 29, 2026

No readable plaintext appeared or was sought. The full frozen 18-row atlas is complete, with zero catalogue differences. Its observed ciphertext equality patterns do not establish equal plaintext. The complete partial forward/inverse maps, first-occurrence signatures, conflict arrows, clipped 1/2/4/8/12/16/24/32 flank tables, boundaries and cut relationships are in [ATLAS.json](../results/eye_passage_context_atlas_20261029/ATLAS.json); the [specification](../results/eye_passage_context_atlas_20261029/DEFINITIONS.md) fixes definitions and input allowlist.

Lengths, including overlapping entries, are 25: 3, 26: 1, 27: 1, 28: 8, 30: 1, 33: 3, 34: 1. Each core-preserving left and right extension terminates at its first adjacent map conflict: 36/36 are zero-length. Independently reset left flanks span 5–22 positions and right flanks 7–15; 36/36 are incompatible with the core. Reset termination is a pattern conflict for 35/36 flanks, and one reaches a body boundary. These are separately reset flanks, not a joint extension, and their lengths cannot be added to the core. The aligned preceding literal suffix is zero in 17 rows and one in one row. Common body-start prefixes are 9, 20 or 24 positions depending on the pair.

## Passage table

Coordinates are zero-based half-open in values[1:]; offset is second start minus first start. Anonymous numbers in the linked atlas are ciphertext labels, not inferred letters.

| ID | bodies and half-open intervals | offset | length | distinct/repeats | literal | core L/R | reset L/R | preceding literal |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P01 | E1 [52,77) / E2 [64,89) | 12 | 25 | 22/3 | 1 | 0/0 | 7/7 | 0 |
| P02 | W1 [61,86) / E2 [36,61) | -25 | 25 | 20/5 | 0 | 0/0 | 7/9 | 0 |
| P03 | W1 [28,56) / E2 [33,61) | 5 | 28 | 21/7 | 0 | 0/0 | 7/11 | 0 |
| P04 | W1 [59,86) / E2 [69,96) | 10 | 27 | 22/5 | 0 | 0/0 | 5/9 | 0 |
| P05 | W1 [31,56) / E2 [71,96) | 40 | 25 | 20/5 | 0 | 0/0 | 10/9 | 0 |
| P06 | E3 [62,90) / E4 [71,99) | 9 | 28 | 25/3 | 0 | 0/0 | 12/15 | 0 |
| P07 | E3 [62,90) / W4 [74,102) | 12 | 28 | 25/3 | 0 | 0/0 | 16/14 | 0 |
| P08 | E3 [62,90) / E5 [72,100) | 10 | 28 | 25/3 | 0 | 0/0 | 12/7 | 0 |
| P09 | E4 [67,101) / W4 [70,104) | 3 | 34 | 27/7 | 0 | 0/0 | 8/12 | 1 |
| P10 | E4 [81,107) / W4 [84,110) | 3 | 26 | 23/3 | 0 | 0/0 | 19/9 | 0 |
| P11 | E4 [56,89) / E5 [57,90) | 1 | 33 | 30/3 | 0 | 0/0 | 11/10 | 0 |
| P12 | E4 [67,97) / E5 [68,98) | 1 | 30 | 25/5 | 0 | 0/0 | 22/9 | 0 |
| P13 | E4 [70,98) / E5 [71,99) | 1 | 28 | 25/3 | 0 | 0/0 | 14/8 | 0 |
| P14 | E4 [71,99) / E5 [72,100) | 1 | 28 | 25/3 | 0 | 0/0 | 15/7 | 0 |
| P15 | W4 [67,100) / E5 [65,98) | -2 | 33 | 28/5 | 0 | 0/0 | 10/9 | 0 |
| P16 | W4 [73,101) / E5 [71,99) | -2 | 28 | 25/3 | 0 | 0/0 | 11/8 | 0 |
| P17 | W4 [74,102) / E5 [72,100) | -2 | 28 | 25/3 | 0 | 0/0 | 12/7 | 0 |
| P18 | W4 [33,66) / E5 [32,65) | -1 | 33 | 27/6 | 0 | 0/0 | 9/12 | 0 |

## Context termination table

| ID | prefix | preceding termination | left reset termination | right reset termination |
| --- | ---: | --- | --- | --- |
| P01 | 24 | mismatch 5→81 | pattern conflict 48→10 | pattern conflict 81→5 |
| P02 | 24 | mismatch 30→49 | pattern conflict 64→48 | pattern conflict 10→4 |
| P03 | 24 | mismatch 52→64 | pattern conflict 29→76 | pattern conflict 64→77 |
| P04 | 24 | mismatch 64→21 | pattern conflict 64→81 | pattern conflict 10→54 |
| P05 | 24 | mismatch 19→4 | pattern conflict 29→77 | pattern conflict 33→54 |
| P06 | 9 | mismatch 2→56 | pattern conflict 40→45 | pattern conflict 17→77 |
| P07 | 9 | mismatch 2→19 | pattern conflict 67→26 | pattern conflict 6→20 |
| P08 | 9 | mismatch 2→5 | pattern conflict 40→34 | pattern conflict 82→61 |
| P09 | 20 | mismatch 78→32 | pattern conflict 45→56 | pattern conflict 68→20 |
| P10 | 20 | mismatch 42→54 | pattern conflict 68→73 | boundary (source False, target True) |
| P11 | 20 | mismatch 79→19 | pattern conflict 47→57 | pattern conflict 26→40 |
| P12 | 20 | mismatch 26→54 | pattern conflict 47→57 | pattern conflict 39→61 |
| P13 | 20 | mismatch 4→60 | pattern conflict 79→19 | pattern conflict 39→61 |
| P14 | 20 | mismatch 56→5 | pattern conflict 79→19 | pattern conflict 39→61 |
| P15 | 20 | mismatch 21→55 | pattern conflict 75→30 | pattern conflict 20→61 |
| P16 | 20 | mismatch 37→60 | pattern conflict 56→34 | pattern conflict 20→61 |
| P17 | 20 | mismatch 19→5 | pattern conflict 56→34 | pattern conflict 20→61 |
| P18 | 20 | mismatch 66→79 | pattern conflict 1→59 | pattern conflict 34→25 |

Each common-prefix mismatch/boundary and each preceding suffix's first mismatch is recorded at actual aligned coordinates in the atlas. Each flank table records available source and target lengths separately, used length, clipping, both signatures, reset equality, core compatibility and obstruction. An example is P01, E1 [52,77) and E2 [64,89): the offset is +12 and the 25-position core has 22 distinct labels. All reported arrows are observed partial mappings only; no 83-label permutation is completed.

## Overlap and coverage

The passage-node overlap components are [['P01', 'P02', 'P03', 'P04', 'P05'], ['P06', 'P07', 'P08', 'P09', 'P10', 'P11', 'P12', 'P13', 'P14', 'P15', 'P16', 'P17', 'P18']]. Union endpoint coverage by body is {'E1': 25, 'E2': 60, 'E3': 28, 'E4': 51, 'E5': 68, 'W1': 55, 'W2': 0, 'W3': 0, 'W4': 76}, totaling 363 body positions. Intervals from different rows may overlap, so rows and lengths are not independent observations. This is not a fresh census, source-law analysis, localization inference, family weighting, decryption, holdout prediction or recovery-gate credit.

## Pilot, input and validation

Start 20:03:53 UTC, one serial worker and numerical pools one; preparation and pilot freeze at 20:05:51, one input read 20:05:54, continuation freeze 20:06:10, sealed atlas 20:06:13, regeneration 20:06:16 UTC. All are within the 7,200-second awake limit and leave over the 1,200-second delivery reserve. [Pilot](../results/eye_passage_context_atlas_20261029/PILOT.json): 153,811 pairs for ternary lengths 0–5 and binary lengths 0–8; 18-row 1,027-character synthetic carrier, overlap/nesting, empty and boundary, injectivity and repeated-label conflicts, fresh extension, swapped offsets, global relabel and injected context change. The full export, validator, comparator and report path was exercised. Eight omitted/duplicate/coordinate/map/signature/truncation/censor/incomplete mutations were rejected even when their hashes were recomputed. Twice the complete pilot time plus the 1,200-second delivery reserve was forecast before input.

The first pilot failed twice because its intended context change was identical to the periodic original, then intersected another overlapping synthetic core; both were corrected and the complete pilot passed before the initial freeze. The first target attempt loaded the bytes once and verified the expected hash but stopped before computing any passage because the adapter expected `E1` rather than the actual `east1` JSON key. The [initial code](../results/eye_passage_context_atlas_20261029/atlas_initial.py), [initial freeze](../results/eye_passage_context_atlas_20261029/FREEZE.json), and [read receipt](../results/eye_passage_context_atlas_20261029/READ_RECEIPT.json) preserve this error. The name-only adapter was corrected, the full synthetic pilot rerun, and the [continuation freeze](../results/eye_passage_context_atlas_20261029/CONTINUATION_FREEZE.json) recorded before any row computation. The retained identical bytes were used for continuation; source load count remains one. No catalogue, filter or measurement rule was changed.

All 18 maps and endpoints match the step273 export; earlier-body cuts and endpoint masks match. Independent first-occurrence signatures and pairwise equality kernels verify each core and maximal extension; separate interval-set union and graph checks validate coverage/components. Literal slices, clipping, conflict/boundary labels and complete serialized fields were checked. The [seal](../results/eye_passage_context_atlas_20261029/SEAL.json) preceded aggregate reporting, and [validation](../results/eye_passage_context_atlas_20261029/VALIDATION.json) and [regeneration](../results/eye_passage_context_atlas_20261029/REGENERATION.json) passed. The latter is byte-identical and uses only the owned cache, not a second original-file read. A separate [pairwise audit](../results/eye_passage_context_atlas_20261029/INDEPENDENT_AUDIT.json) checks 18 cores, 36 core and 36 reset maximality witnesses, 288 flank table rows and 18 literal contexts. The main validator shares the output constructor for detailed field comparison; independent kernel/maximality and interval checks provide a separate mathematical oracle, not a fully independent implementation of every exported field.

From the repository root, regenerate in a clean owned destination with `rm -rf results/eye_passage_context_atlas_20261029/generated/regenerated && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 results/eye_passage_context_atlas_20261029/atlas.py regen`, then `python3 results/eye_passage_context_atlas_20261029/finalize.py`. This depends on the retained ignored source cache and the pinned step273 mask copy; the [manifest](../results/eye_passage_context_atlas_20261029/GENERATED_MANIFEST.json) records sizes and SHA-256. No original input reread is needed. No private fixture, answer, corpus, other Eye input, live result, game, installation, contact or external research post was used.
