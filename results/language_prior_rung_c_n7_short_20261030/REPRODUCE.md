# Step 525 reproduction

Run from the repository root, macOS Apple Silicon, one computational worker.
Python is `/Users/vycdev/eyeloop/venv/bin/python` (Python 3.12 with NumPy/SciPy);
clang++ builds the single-threaded C++17 enumerators. All numerical pools are
set to one by common.py. Temporary files and bulk artifacts stay in generated/.
No package or source download was required in the recorded run.

Do not regenerate this frozen campaign in place. Use a clean copy of the owned
code and preserve the historical receipts. Set a new START.json with that run's
UTC/monotonic start and a 12,600-second cap. The recorded conservative start is
2026-10-30 05:58:39 UTC; the original START.json preserves its monotonic value.

```sh
D=results/language_prior_rung_c_n7_short_20261030
P=/Users/vycdev/eyeloop/venv/bin/python
mkdir -p "$D/generated/tmp"
clang++ -O3 -std=c++17 "$D/enumerate525.cpp" -o "$D/generated/enumerate525"
clang++ -O3 -std=c++17 "$D/enumerate_n9_525.cpp" -o "$D/generated/enumerate_n9_525"
"$P" -B "$D/run525.py" sources
"$P" -B "$D/run525.py" freeze
"$P" -B "$D/run525.py" calibration
```

The freeze command pins all source code, model and word-shape dictionary before
calibration, rehearses every verdict through the actual finalizer, and reruns
exactly the first two original 518 tiny oracle fixtures (518900000–001). These
historical fixtures are smoke controls; every new experiment seed is 525000000+.
Stop FAILED_CONTROL on an oracle mismatch. No B2 score is evaluated during
calibration; its Source instance is not even constructed in A-only selection.

Read CALIBRATION.json. If selected_L is non-null, run:

```sh
"$P" -B "$D/run525.py" pilot
```

Only if PILOT.json status is PASS, run:

```sh
"$P" -B "$D/run525.py" rung
```

If calibration has no selected_L, do not run pilot or rung. Instead run the
one-packet, 1,200-second capped N9 timing pilot:

```sh
"$P" -B "$D/fallback525.py"
```

Then close out the actual branch:

```sh
"$P" -B "$D/audit525.py"
"$P" -B "$D/run525.py" finish
"$P" -B "$D/manifest525.py"
```

The native N7 enumerator, B2 scorer, exact uniform source likelihood, source
geometry and word detector are task-local copies from 518. COPY_PINS.json pins
the original source. SOURCE_REBUILD.json records the exact nine public book
paths and hashes, normalized identically to 448: first 60% for training, final
20% for book plants. The model is independently rebuilt, then its structure
and exact SHA-256 are checked against the frozen original model in the read-only
lane 3 path:
`/Users/vycdev/code/NoitaEyePuzzle-lane3/results/language_prior_rung_c_v2_n9_20261030/generated/language_model.json`.
No other clone is written. The exact original metadata is
`results/language_prior_rung_c_v2_n9_20261030/SOURCE_DESIGN.json` in this clone.

Calibration uses paired excluded seeds 525000000–031 at all five lengths,
16 EN and 16 FI per length. Each length regenerates the proper source geometry
rather than truncating a longer source. Pilot POS/NEG/REAL use 525100000–011,
525110000–011 and 525120000–011; pilot nulls use 525130000–011. The optional
fresh 32-case rung uses 525200000–031 and nulls 525210000–031. Conditional N9
fallback uses 525300000 and its key draw 525300001.

All complete output batches are closed and SHA-256 sealed before evaluator
answers are read for grading. This is procedural separation in one executor,
not an OS-enforced blind setup. The input-only selector reads no evaluator
answers. Integer coefficient counts, exact Fraction A comparisons, the six
naming alignments, and the material-tie gate are preserved in per-case receipts.
The Poisson-binomial tail uses rational arithmetic, with a strict exact
p < 1/100 test for TIEBREAK_PASS.

GENERATED_MANIFEST.json hashes all ignored generated artifacts, including
catalogues, plaintexts, source cache, model, detector dictionary, native tables,
executables and fixture reports. No bulk plaintext or catalogue is committed.
