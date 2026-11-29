# Reproduce the step 2062 correctness stop

Use Apple Clang 21 and the local Python 3.12 venv. The script copies hash-pinned source and practice inputs from `NoitaEyePuzzle-lane2` and writes its builds and replay files under this clone's ignored task directory. Run in a separate reproduction checkout to preserve the recorded receipts. Set `START.json` to a new UTC and matching `CLOCK_UPTIME_RAW` start with `hard_awake_s` at 10,800 before launching.

```sh
~/eyeloop/venv/bin/python -B scripts/md2062_run.py
```

Expect exit status 1 after the witness is written to [STAGE0.json](STAGE0.json). The receipt pins the archived repair packet and evaluator key, rebuilt binaries, native move wrapper, and reproduced replay transcript. It also includes every input needed to recount the 11-card witness. Current timing fields in the archived replay packet and transcript change on reproduction. The score, eight swaps, repaired deck, and nine-body re-encryption are checked independently.

The negative price floor failed before any fresh sheet was drawn. The retained files include both rebuilt archived binaries, the native move evaluator, pinned generator inputs copied in preparation, the archived practice sheet and repaired deck and move, and the replay transcript. [Retention manifest](RETAINED.json)
