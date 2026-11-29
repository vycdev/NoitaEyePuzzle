# Reproduce step 2063

Run on macOS arm64 with Apple clang and the repository Python environment, including python-sat for the archived step-2060 check. Use a new workspace for a timed repeat and preserve the original receipts. Fresh source windows come from the locally pinned English and Finnish books in step 2050. No Eye glyphs are needed.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/mm2063_run.py stage0
python -B scripts/mm2063_run.py baseline
```

In a fresh workspace, remove only the copied step-2063 receipts and its generated directory before reproducing so the runner creates a new UTC and awake-clock anchor. The first stage rebuilds the archived binders, compiles the archived Python inferrer from hash-pinned source, repeats its toy checks, and compares the new search with exhaustive physical replay. It then verifies the two language tables and independently re-encrypts a step-2060 development sheet. The hashes of the first correctness attempt and the correction are recorded separately.

The four baseline packets use the fixed sizes and seed root in the source. Only glyph bodies, a reset deck, the space site and a support cap go into the native search. The per-case CPU limit includes the unchanged binder when it runs. The native search counts deepest completed frontier reads and records the live partial move at a timed cap. For a fresh baseline repeat, answers are stored under `generated/evaluator/baseline/`. The measured baseline retained its original answer location under each case folder. The native program reads its packet from standard input.

Run `python -B scripts/mm2063_run.py stage2b` if the baseline returns no complete move. If the baseline finds at least one, run `pilot`, then `stage2b` only if the pilot falls short. Stage 2b follows the planted edges and space events through the same search using a separate diagnostic packet after the original outputs are sealed. It records branch ranks, depth and open outgoing and incoming edges.

Run `freeze` and `retain` after the last eligible stage. A passing pilot requires committing and pushing the freeze before invoking `p8`. Its supplied-move calibration replaces unreadable draws before the fresh gate is scored. The four controls share the gate CPU allowance. Run `report_rungs` only if P8 passes. CPU-timed runs can visit different numbers of nodes on repeat.

The complete generated inventory uses relative paths, byte lengths and SHA-256 hashes. The tracked `RETAINED.json` pins that inventory, the build and the main packets and transcripts.
