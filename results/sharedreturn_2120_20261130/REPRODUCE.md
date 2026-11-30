# Step 2120 reproduction

[FREEZE.json](FREEZE.json) pins the scripts, layout receipts and four local public Gutenberg books. The historical diagnosis reads exactly step 2119’s `generated/pilot_sheets.jsonl`, `FREEZE.json` and `STAGE1.json` under `results/sharedpost_2119_20261130/`. Their hashes are in [STAGE0_CHECKS.json](STAGE0_CHECKS.json). Earlier-step data, repository ledgers and the original Eye file were preserved.

Use a disposable repository copy to regenerate the sheets. In the copy, initialize this task’s output directory with `START.json` and an empty `generated/tmp/` directory. Set `start_utc` to the current UTC time, `start_awake` to `time.clock_gettime(time.CLOCK_UPTIME_RAW)` and the hard cap to 9,000 seconds. Use the frozen Python 3.12 and `python-sat` environment, with one worker and repository-local temporary paths.

```sh
out="$PWD/results/sharedreturn_2120_20261130"
mkdir -p "$out/generated/tmp"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
export TMPDIR="$out/generated/tmp" TEMP="$out/generated/tmp" TMP="$out/generated/tmp"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python scripts/sr2120_run.py 0
python scripts/sr2120_run.py calibrate
python scripts/sr2120_run.py 1
```

The first step freezes the study before any full-size draws, then writes the toy, round-trip and independent count receipt. [FREEZE_INITIAL.json](FREEZE_INITIAL.json) records the freeze from the first invocation. A shadowed path variable halted its readback before any sheet draw. The corrected freeze differs in timestamps and the runner hash. The calibration invocation seals the cutoffs before any pilot draw. The pilot failed, so the `2` command stayed gated with zero Eye reads.

The ignored `generated/` directory retains these exact sheet archives. Each sealed receipt records the byte count and SHA-256.

| Archive | Retained data | Receipt |
| --- | --- | --- |
| `audit_sheets.jsonl` | 3 synthetic paired packets with plaintext, keys, branch mappings and glyph rows | [Stage 0 checks](STAGE0_CHECKS.json) |
| `calibration_sheets.jsonl` | 320 paired packets, of which only the branch-local side entered calibration | [Calibration](STAGE0.json) |
| `pilot_sheets.jsonl` | 160 paired packets and the 20 tree-preserving shuffle rows | [Pilot](STAGE1.json) |

Per-sheet outputs and tags are tracked in [CALIBRATION_SCORES.json](CALIBRATION_SCORES.json) and [PILOT_SCORES.json](PILOT_SCORES.json). The total sheet archive footprint is 10,906,050 bytes. Scratch stayed below 1 GiB.
