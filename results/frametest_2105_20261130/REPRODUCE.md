# Replay step 2105

From the repository root with Python 3.12, OR-Tools 9.15.6755 and python-sat available, set the temporary and cache paths inside the ignored task directory.

```sh
mkdir -p results/frametest_2105_20261130/generated/tmp
export TMPDIR="$PWD/results/frametest_2105_20261130/generated/tmp" XDG_CACHE_HOME="$PWD/results/frametest_2105_20261130/generated/tmp"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
"$HOME/eyeloop/venv/bin/python" scripts/ft2105_replay.py
```

The replay checks the amendment pin, regenerates the 60 pilot pairs and checks their bytes, move sizes, physical round trips, rank calls and cell counts. It recreates any missing pilot pair or effect fixture. The four exact public book editions are pinned in the freeze. The loader can copy them from their named original lane 3 locations if the local copies are absent. The clock guard for this synthetic replay is 180 seconds.

The original freeze is in commit `eb259ddf74fdf8be31acd73a8ab78441adb9e933`. It preserves the original generation rule and seeds. The replacement freeze is in the next task commit. The first 19 partially generated pairs remain in `generated/aborted_v1/`. They received no pilot grade.

Stage 0 checks both hashes without parsing either actual glyph file. Stage 1 reads the published certificates. Its sparse reset test establishes feasibility only for those partial constraints. The archived synthetic inputs use one named, read-only lane 3 practice sheet. Actual-glyph scoring stays behind the Stage 3 gate. [Intake](STAGE0.json) · [Certificates](STAGE1.json) · [Gate](STAGE3.json) · [Retained bytes](CLOSEOUT.json)
