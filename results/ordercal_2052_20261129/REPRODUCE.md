# Reproduce the step 2052 practice inputs and scores

Run from this repository's root. Use the existing Python 3.12.15 environment,
Node 24.22.2 and Apple clang 21.0.0 on arm64. The two public source files are
named and pinned in [CAL_FREEZE.json](CAL_FREEZE.json). The original,
unmodified step 2049 optimizer is pinned in both freezes.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
work="$PWD/results/ordercal_2052_20261129/generated"
mkdir -p "$work/tmp"
export TMPDIR="$work/tmp" XDG_CACHE_HOME="$work/tmp"
clang++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/os2049_native.cpp \
  -o "$work/os2049_native"
python scripts/oc2052_verify.py --reproduce --restore-sheets
```

The verifier restores absent ignored synthetic sheets, checks their exact
byte hashes, recounts every pilot directed pair multiset, and replays selected
fits at their recorded proposal counts. Proposal replay removes the variation
in where the 1.25 CPU-second search ends. It only reads the aggregate Stage 3
receipt. The Stage 3 command belongs to the original single-access run.

The original synthetic stage entry points were
`python scripts/oc2052_calibration.py freeze`, then
`python scripts/oc2052_calibration.py run`, followed by
`python scripts/oc2052_pairs.py freeze` and
`python scripts/oc2052_pairs.py run`. These clocked commands belong to the
original run. The reproduction command above supplies its own deadline and
preserves the committed receipts. [Clock](CLOCK.jsonl)

The [calibration manifest](CAL_INPUTS.json) pins the paired prose and each
encoder's full practice-sheet file. The [pilot manifest](PAIR_SCORES.json)
pins each parent and its ten independently seeded references. Practice files
include public-book source offsets, synthetic glyphs and key hashes. The
binary is kept locally to preserve the exact scorer. The compact scalar
receipts, manifests and regeneration code are committed. Generated sheets,
compiled executable and working logs remain ignored.
