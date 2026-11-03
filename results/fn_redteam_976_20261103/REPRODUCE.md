# Reproduce step 976

Use the task clone and `/Users/vycdev/eyeloop/venv/bin/python`. No numerical
parallelism is used. Set `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`,
`VECLIB_MAXIMUM_THREADS=1`, `MKL_NUM_THREADS=1`, `PYTHONDONTWRITEBYTECODE=1`.
Set `TMPDIR`, `XDG_CACHE_HOME` and `CLANG_MODULE_CACHE_PATH` inside
`results/fn_redteam_976_20261103/generated/` (create tmp/cache first).

Compile:

```
clang++ -O3 -Wno-unqualified-std-cast-call -std=c++17 scripts/fnrt976_engine.cpp -o results/fn_redteam_976_20261103/generated/engine
```

The serial Python runner has `init`, `controls`, `replay`, `replay_extra` and
`ladder` commands. The generated 972 inputs/answers/outputs are read only from
`/Users/vycdev/code/NoitaEyePuzzle/results/free_naming_crib_972_20261103/generated/`.
Only the exact allowlisted 972/949 files are used. `init` records immutable input
hashes; do not regenerate historical plants or replace their source books.

`controls` enumerates 36 N7/A3,A4 and 36 N33/A27,A30 reduced cases against
independent Python brute force, using seeds976000000+i and976001000+i. It also
runs the three faults on a fixture with seed976002000. `replay` compares all
original exhaustive 2x truths and their originally empty companions. Its extra
original1x null replays initially use20s. `replay_extra` repeats only those
capped nulls with600s. `ladder` first performs all24 supplied-key power checks,
then the24 truth and48 wrong-menu60s calls, followed by the declared H2/H3 A27
600s calls and the conditional single1800s call. The1800s call is skipped when
its cell mate remains capped, because it cannot change either exhaustive cell
label. The engine and real caps must remain frozen for these censuses.

Each generated `.in` file contains the complete whitespace native input and
can be replayed directly using the compiled executable. Each `.jsonl` contains
all complete witnesses followed by its native summary. CALLS.jsonl seals input
and output SHA-256 hashes. Final per-call records are distinguished from the
retained development runs; development outputs were not claimed blind.

Run `scripts/fnrt976_close.py` to derive cell labels and conditional pricing;
if it reports STAGE3_REQUIRED, do not close the task as ineligible. Run
`scripts/fnrt976_recount.py` for independent sealed-output/pin/null recount and
the generated SHA manifest. Dependencies are Python standard library, clang++,
and the permitted `engrt949_model.py` order definitions. No packages were
installed and no actual Eye packet is used by any of these scripts.

The driver commands document the executed pipeline. Preserve the sealed
receipts and generated files when replaying: direct the native CLI's output
to a fresh task-owned filename or use a clean reproduction directory.
