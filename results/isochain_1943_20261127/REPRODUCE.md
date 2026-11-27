# Replaying the Separator16 copy-window pilot

The programs read synthetic inputs from step 1942’s retained workspace and write their own ignored files in `results/isochain_1943_20261127/generated/`. `STAGE0.json` identifies the retained packets, answers, seed derivation and rebuilt generator. The public-domain book editions and the source audit are pinned in step 1942’s pushed `SOURCES.json`. Their previously opened D1 and D2 answers are read for the oracle pilot. The four previous T answers use sealed metadata only, and their contents stay locked.

For a fresh replay, use a writable checkout with the retained step 1942 workspace and the repository’s Python 3.12 executable and Apple clang++. In the replay checkout, keep the published receipts separate and set a fresh awake baseline before starting the scripts. The original experiment measured from the recorded UTC launch before intake preparation.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
study_dir="$PWD/results/isochain_1943_20261127"
export TMPDIR="$study_dir/generated/tmp"
mkdir -p "$TMPDIR" "$study_dir/generated/original-clocks"
mv "$study_dir/START.json" "$study_dir/STAGE0_START.json" "$study_dir/STAGE1_START.json" \
    "$study_dir/generated/original-clocks/"
python -B - <<'PY'
import datetime, json, time
from pathlib import Path
out = Path('results/isochain_1943_20261127')
(out / 'START.json').write_text(json.dumps(dict(
    start_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    awake_start=time.clock_gettime(time.CLOCK_UPTIME_RAW),
    hard_cap_awake_seconds=14400), indent=2) + '\n')
PY
python -B scripts/ic1943_inputs.py
python -B scripts/ic1943_pilot.py
```

The pilot consumes observed glyph pairs after oracle classification. The `space-move word` label in the L1249 anatomy denotes a mixed word with L1249 letter moves. The classification identifies the power of a physical 83-cycle in a candidate frame, which can differ between the reset frame and a later one. Maximum counts describe exact propagation in the tested frames, with same-stride block completion wherever that representation applies. They measure the copy-window route under these source and key draws.

Retained at closeout were the compiled upstream generator, six local shifted ciphertext packets, eight changed-partner packet manifests, two opened shifted answers and the committed pilot source. Original step 1942 inputs and answers remain at their original paths. The pilot gate stopped the creation of an ic1943-v1 reader binary or freeze.
