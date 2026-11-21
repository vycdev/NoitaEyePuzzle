# GATE391BUILD · Step 1542

This is a fresh synthetic Noita puzzle gate for L1249 with 29 cards and supplied floor readers. The step 1528 framing fixes nine message lengths of 98, 102, 117, 101, 136, 123, 118, 119 and 113 letters, the historical shared-opening structure, and per-message cribs of 37, 39, 45, 38, 52, 47, 45, 45 and 43 letters. The panel has two English and two Finnish plants from unused public works and uses the same source and key generation as step 1528. [Protocol fixed before generation](PROTOCOL.json) · [Source reservation](SOURCE_RESERVATION.json) · [Input and answer commitments](PANEL.json)

## Search and controls

- Use the byte-pinned step 1537 E+P formula and CaDiCaL build with seed 1409 recorded. The seed has no observed search-order effect in step 1540. Use the frozen score tables and C1 selector with no alternate arm or repair. [Pins](PINS.json)
- Every root stops at its 4,200 awake-second cap, 1,200 seconds after the first replayed certificate, or 400 distinct certificates, whichever comes first. An earlier solver terminal result ends the cell. The 20-minute collection window is bounded by the cap.
- Each root has one independently seeded, prefix-preserving suffix shuffle, made by the step 1528/1537 shuffle procedure. Each control has 1,500 awake seconds and the same 400-text ceiling. Its cribs, suffix symbol multisets and no-adjacent-repeat condition are preserved.
- Launch all roots before starting any shuffle. In each group the order is English 0, Finnish 0, English 1, Finnish 1. Use at most two solver children, one thread per child, a 4 GiB watchdog per child and a 6 GiB free-disk floor at launch.
- Finish and hash the answer-free pool and C1 decision for each cell. An interrupted cell starts again in an empty attempt directory under the original cap. Completed cells are reused byte for byte. Grade only after all eight terminal cell records have been pinned in the output seal.

## Pass rule

At least three of four roots must have C1 selections matching at least 1,007 of 1,027 letters. Every selected key must be legal and reproduce all nine ciphertext messages exactly. The grader verifies both the planted and selected keys against the identical ciphertext to certify each residual difference. A selected root below 1,007 is a wrong pick, and the gate allows zero wrong picks. An abstention at the cap is a miss. Each shuffle must produce no C1 pick and zero candidates at the inherited four-gram readability floor of −2.46. A watchdog or unexpected solver error leaves the panel incomplete.

The answer packets, including the recorded source and key seeds, stay under `generated/gt1542/sealed/` with private permissions. The solver runs from the answer-free export with only the packet, root, score tables and pinned solver code. Only the grader opens the envelopes, and only after checking the full output seal. All search and rehearsal inputs are synthetic puzzle data.

The one-worker rehearsal uses the exact opened FI0 reference pinned by step 1537, capped at 600 seconds, and the opened EN1 matched shuffle capped at 60 seconds. The fresh panel remains queued for a later handoff after LONG31 has been graded.
