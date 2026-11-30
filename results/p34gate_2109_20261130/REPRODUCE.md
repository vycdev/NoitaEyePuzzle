# Step 2109 replay

Use the macOS arm64 Python 3.12 puzzle environment with python-sat and the pinned step 2102 and 2107 assets. Reproduce in a fresh task-output directory. The gate has eight pre-existing public wires. Do not regenerate those wires or access the P34 evaluator when preparing solver inputs. [P34 input seal](../readsite_2102_20261130/P34_INPUT_SEAL.json) · [Frozen reader](../readsite_2102_20261130/SOLVER_FREEZE.json)

```sh
python -B scripts/pg2109_gate.py precheck --start "$(date -u +'%Y-%m-%dT%H:%M:%S+00:00')"
python -B scripts/pg2109_gate.py gate
python -B scripts/pg2109_consistency.py pilot
```

This is the procedure for reproducing the run in a separate checkout. For grading verification on the original run, first verify every ignored P34 output against the [output seal](P34_OUTPUT_SEAL.json). The gate controller invokes the evaluator only after writing and checking the complete seal. The native input differs from the archived wire in its awake watchdog placeholder. CPU-timed epochs can vary on replay.

The Stage 2 controller hashes the exact search code, 2107 library and lexicon, geometry, and four public books in [the protocol](PROTOCOL.json) before generating any pilot sheets. It uses the recorded seeds and source law to regenerate the 24 inputs. Compare output counts and timing against [the pilot receipt](STAGE2.json). Case budgets are process CPU seconds. Wall limits use the macOS awake clock.

The Stage 3 command `python -B scripts/pg2109_consistency.py eye` requires a durable Stage 2 pass. Its only glyph source is the pinned public transcription. The report-only frame and the 20 shuffles per frame are declared in the same protocol. [Stage 3 disposition](STAGE3.json)

The ignored files and hashes are inventoried in [the closeout](CLOSEOUT.json). Keep the P34 outputs as evidence of the original CPU-timed run and the 2107 binary and lexicon as exact search dependencies.
