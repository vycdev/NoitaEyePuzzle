# LAYOUTFAM · November 19, 2026

**Readable practice text appeared in the panel.** All six in-family plants retained only their true layout. C1 cleared 4/4 opened plants and 0/2 in-family re-plants. The panel missed the frozen recovery rule. Both out-of-family controls and the shuffled-tail null were clean. [Panel receipt](../results/layoutfam_1458_20261119/STAGE3.json)

## Family and exact checks

In the normalized coordinates, reader 0 sits at site 0 and the advance is +1. Reversing the alphabet duplicates all 28 strides, and the two floor-spacing orders contribute 54, for a total of 82 distinct layouts. The identity move for letter 0 sends its just-emitted card to site 28. That site must be a hole, leaving six physically legal layouts in the registered menu. That alone meets the pilot’s numerical cap. The known prefixes then reduce six to one on each in-family plant. At 83 cards the same enumeration gives 136 layouts, of which 110 pass the identity check. The structured-layout restriction is an experiment assumption. There is no Eye evidence for it. [Frozen family](../results/layoutfam_1458_20261119/FAMILY.json)

After the identity check, the 1454 propagator starts with every layout coordinate bound. Root clause propagation uses the 1455 clamped encoding on the same known prefixes. A contradiction rejects a layout, and a cap retains it. The full-size refuter makes zero search decisions. Exhaustive counts on 24 seven-card plants and four conflicting controls kept all 27 feasible layouts and rejected all 421 empty ones. Treating a cap as a contradiction would have discarded a toy layout with 27,000 legal keys. The two 1454 random re-plants matched the archived input and answer hashes. The two new plants reused the opened en0 and fi0 text with independently sampled legal keys. [Protocol](../results/layoutfam_1458_20261119/PROTOCOL.json) · [Toy checks](../results/layoutfam_1458_20261119/TOYS.json) · [Timeout audit](../results/layoutfam_1458_20261119/TOY_TIMEOUT_AUDIT.json)

The unmodified fg1412 engine replay reached 1,027/1,027 at 70.595 s and matched the archived certificate scores and text hash. The panel adapter supplies the selected layout and streams every distinct certificate. Its search, tables and selector are the frozen versions. C1 first tries R2 at the −2.46 floor, then guarded R0. Independent replay checks both keys against all nine ciphertexts, including any residual text differences. [Engine replay](../results/layoutfam_1458_20261119/STAGE0_REPLAY.json)

## Pilot and panel

The pilot left one layout in each English case. The true layout ranked first after 28.95 s on opened en0 and 29.94 s on the in-family English re-plant. The engine ran only on surviving layouts. Each survivor had up to 1,200 s. [Pilot](../results/layoutfam_1458_20261119/STAGE2.json)

The initial layout adapter left a floor-spaced legality lookup in the decoder. It rejected both non-floor re-plants before expanding a node, contradicting their legal planted keys. The corrected lookup reads the supplied layout and is identical on floor-spaced packets. Both affected runs were repeated with 1,199 s, reserving one second each for the initial attempt. [Correction](../results/layoutfam_1458_20261119/ADAPTER_CORRECTION.json)

The fi1 grader hit its 90 s watchdog while replaying 21,294 certificates. The retry used the same certificate streams and C1. [Grading receipt](../results/layoutfam_1458_20261119/GRADER_RESUME.json)

| Case | Surviving layout (true rank) | Refute / engine awake seconds | C1 and characters correct |
|---|---|---:|---|
| Opened en0 | floor-00 (1) | 28.95 / 539.69 | R2 · 1,027/1,027 · floor-00 |
| Opened en1 | floor-00 (1) | 33.05 / 506.14 | R2 · 1,027/1,027 · floor-00 |
| Opened fi0 | floor-00 (1) | 22.54 / 387.17 | R2 · 1,027/1,027 · floor-00 |
| Opened fi1 | floor-00 (1) | 25.84 / 723.70 | R2 · 1,027/1,027 · floor-00 |
| Family en0 | stride-01 (1) | 29.94 / 792.02 | abstain |
| Family fi0 | stride-15 (1) | 3.21 / 1199.36 | abstain |
| Random en0 | None | 2.30 / — | abstain |
| Random fi0 | None | 2.30 / — | abstain |
| Shuffled-tail null | floor-00 | 29.75 / 1.40 | abstain |

Every selected layout matched the planted layout, and every selected key replayed all nine messages.

Family en0 kept the correct reader layout, and the engine's best legal certificate had 997/1,027 correct across 9,582 distinct texts, including 10 above the readability floor. Family fi0 kept the correct reader layout, and the engine reached its cap without a legal certificate.

## Known-prefix curve

| Known prefix | Known letters | Opened en0 survivors | Family en0 survivors |
|---|---:|---:|---:|
| 7/16 | 449 | 1 | 1 |
| 3/8 | 385 | 1 | 1 |
| 1/4 | 257 | 1 | 1 |
| 1/8 | 129 | 1 | 1 |
| 0 | 0 | 6 | 6 |

At zero known letters the refuter used anonymous shared ciphertext openings and the reset, with no known letter labels. [Curve](../results/layoutfam_1458_20261119/STAGE4.json)

| Tracked configuration | Result |
|---|---|
| L1249, names unknown, supplied readers, 29 cards | Published fg1412 gate 4/4 exact at 449/1,027, clean matched null, 1,200 s cutoff. |
| L1249, names unknown, readers from family F, 29 cards | 4/4 opened and 0/2 in-family at 7/16, clean controls. Opened synthetic practice, 1,200 s per case. |

Started 07:11:26 UTC with 96 GiB free. The last research stage finished at 3980.9 measured awake seconds. Freeze `2dbf04601` reached origin before the pilot. The run used only synthetic puzzle data and earned no fresh gate credit. The named lane 3 PROP source was inspected directly before the read-only copy. Builds and runs used the local copy. [Bulk manifest](../results/layoutfam_1458_20261119/BULK_MANIFEST.json)

NEXT: Replay the missed in-family plants in the clamped clause solver with their sole surviving layouts to isolate the certificate-search failure.
