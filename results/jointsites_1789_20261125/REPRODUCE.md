# Replaying JOINTSITES 1789

Use Apple Silicon macOS, the pinned Clang toolchain and the loop’s Python 3.12 environment. The native bank library is pinned with its install path, so use the recorded checkout path for byte-for-byte verification. Keep the historical result in Git and run the commands in a disposable checkout. The scripts write their scratch only under `generated/jointsites_1789/`.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
mkdir -p generated/jointsites_1789/tmp
printf '*\n' > generated/jointsites_1789/.gitignore
export TMPDIR="$PWD/generated/jointsites_1789/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
python -B - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, free_disk, read, utc, write
path = Path("results/jointsites_1789_20261125/START.json")
start = read(path)
start.update(start_utc=utc(), start_awake=awake(), free_bytes=free_disk())
write(path, start)
PY
python -B scripts/js1789_replay.py
python -B scripts/js1789_run.py develop
python -B scripts/js1789_run.py block-control
git restore -- results/jointsites_1789_20261125/STAGE0.json \
  results/jointsites_1789_20261125/DEVELOPMENT.json \
  results/jointsites_1789_20261125/DEVELOPMENT_SHUFFLES.json
python -B scripts/js1789_run.py fit-holdouts replay
python -B scripts/js1789_run.py grade-holdouts
python -B scripts/js1789_diagnose.py
```

The replay reconstructs the archived, development and former holdout decks from the pinned public prose and seeds. The fresh holdout replay checks packet, answer and ranked-list hashes against the published seal. Clock fields and CPU timings vary on replay. The development and holdout reports list exact ranks separately from those certified by replaying the same nine ciphertexts with a legal reset and the planted move rows. Letter indices run from 0 for `a` through 25 for `z`, plus 26 for space. Reader sites and clocks are zero-based.

## Cascade and certificate replay

Run `python -B scripts/js1789_cascade.py` after regenerating the bank lists and grading Stage 1. The production reader uses its published nineteen proposal starts and 1,500-CPU-second reader budget after a bank passes root. Root rejection uses a 60-CPU-second limit. The cascade shares one worker across cases in round-robin bank order.

The compact certificate contains sites, reset, move rows and a plaintext hash. To check it without rerunning the cascade, regenerate the named practice packets with the Stage 0 builder and the sealed draw seeds. Then use the following from the checkout root.

```sh
python -B - <<'PY'
import sys
sys.path.insert(0, "scripts")
from fm1577_common import decrypt
from ft1578_runtime import read
from lr1776_data import physical
from sc1409_replay_io import text_hash
from js1789_replay import OUT, setup, stage
from js1789_run import packet_for, prep_holdouts, unseal

setup()
stage("CERTIFICATE_REPLAY")
draws, _ = prep_holdouts()
assert draws == read(OUT / "HOLDOUT_SEALS.json")["draws"]
for tag, certificate in read(OUT / "CERTIFICATES.json").items():
    packet = unseal(tag, draws[tag])["packet"] if tag in draws else packet_for(tag)
    sites, reset, rows = (certificate[k] for k in ("sites", "q", "T"))
    text = decrypt(packet["ciphertext"], reset, rows, sites)
    assert text_hash(text) == certificate["text_sha256"]
    assert physical(packet | {"sites": sites}, dict(q=reset, T=rows, plaintext=text), "L1249")["decoded"]
PY
```
