# Reproduce the step 2102 synthetic pilot

Use macOS arm64, Apple clang, and the project's Python 3.12 environment with Z3. The two archived source builds, their race include and both language tables are pinned in [BUILD.json](BUILD.json). The lane-1 step 2084 checkout is used only as a read-only source of that revision's frozen race. The exact synthetic geometry is pinned in [PROTOCOL.json](PROTOCOL.json), which also records the source code, prefix constraints, CPU limits and adjudication rules. [BOOKS.json](BOOKS.json) has the UTF-8 Project Gutenberg download URLs and byte hashes.

To rerun the experiment, use a clean step-2102 output directory in a separate checkout with the pinned historical synthetic assets. Use the current UTC start. The controller draws a new pilot root.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
python -B scripts/rs2102_run.py "$(date -u +'%Y-%m-%dT%H:%M:%SZ')"
python -B scripts/rs2102_pilot.py preregister
python -B scripts/rs2102_pilot.py run
python -B scripts/rs2102_report.py
```

The recorded run used the public XMission Project Gutenberg mirror after the primary endpoint returned HTTP 503. If the same source acquisition fails before the pilot starts, use `python -B scripts/rs2102_resume.py` after Stage 1 has started. This uses the same four book IDs and the active stage deadline. It checks both admission wire formats on the Stage 0 audit sheet with zero search proposals.

For the report-only arm, the main controller initially reserved time for every miss. If it leaves the arm unrun and at least 1,050 stage-two awake seconds remain, `python -B scripts/rs2102_optional.py` attempts the misses in original packet order up to the same absolute deadline. Its results have no effect on the pilot verdict or P34 seal.

To regenerate the measured pilot packets, use the released evaluator root in [STAGE2.json](STAGE2.json), the recorded stage-two deadline in [STAGE2_START.json](STAGE2_START.json), and the four book bytes in [BOOKS.json](BOOKS.json). Using `scripts` on the Python path, call `rs2102_pilot.packet_set(root, books, awake() + allowance)` for the same cases and reader seeds, then `rs2102_pilot.wire(case, reader_seed, space, "A", recorded_deadline)` for each sealed public packet. Check the exact bytes against [PILOT_INPUT_SEAL.json](PILOT_INPUT_SEAL.json). The allowance for drawing may differ from the original. The literal deadline in the wire must match when comparing hashes.

To replay one retained input, copy it into a new ignored step-local directory and set its first line's last field to a future value from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`. Run `generated/rs2102-v1 generated/assets/en.lm generated/assets/fi.lm` with the wire forwarded on standard input. CPU-clocked search epochs can vary on repeat. Mode 7 with a final `-1` line admits every ranked coordinate except the supplied space site. Arm B calls `filter_sheet` on the same public fields and passes the explicit count and site list to mode 7, with the measured filter charge in the first post-body line. The evaluator checks outputs only after the output receipt seals their hashes. Evaluator files are separately retained in the ignored tree. This separation is procedural within one executor.

Any P34 public wires use a deadline of zero. P34's answer and root hashes are recorded separately from its wire hashes. Its root and answer files stay in the local evaluator directory.

## Prefix refutation

For a candidate pair, the read through each body's first firing cell is fixed by the reset deck and advance. Those sites must fit one 27-site bank with no adjacent reader sites. Arm B first applies the archived exact extension check for that bank. It then models the first 24 clocks of all nine bodies with the same bank and two full permutations. In advance-normalized coordinates a glyph shifts one slot before the row permutation for the emitted site's mover applies. The same ciphertext history therefore shares one symbolic position per glyph across bodies with that history. The permutation range, support bounds, bank membership and universal no-double conditions are enforced. Any legal complete key induces an assignment to this finite model, so UNSAT certifies a refutation. The resource limit, timeout and SAT status never supply a ranking score.
