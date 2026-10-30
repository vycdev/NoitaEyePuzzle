# Step669 legality audit reproduction

Do not overwrite this historical run. Copy `run669.py`, `probe669.cjs`,
`validate669.py`, `replay669.py` and `delivery669.py` into a fresh owned
`results/` directory in this repository. Change only `START` in the copied
`run669.py` to the new UTC start. Keep the three-hour cap,25-minute reserve,
seed domains, quotas, models and stop rule unchanged. Its derived `ROOT` must
remain the repository root.

Required dependencies: Python3.12 standard library, Node.js, Git and the47
explicit implementation files/nine public books listed in AUTHENTICATION.json.
No NumPy/SciPy, package install, target data, spent packets or internet access is
needed. Historical ignored public books are read from the exact completed632
paths in `/Users/vycdev/code/NoitaEyePuzzle/`; every byte is authenticated.
If relocating those books, adapt only ORIGIN to a mirror with the same layout
and hashes. Git must retain commits488f9e97 and de963cb0.

Use one worker and one numerical thread, absolute Python, inherited nice10 or
greater, and `PYTHONDONTWRITEBYTECODE=1`. The original inherited nice10 already
met the priority rule; its additional nice increment was sandbox-denied. Node
uses `--single-threaded --v8-pool-size=1`. All generated mirrors, public-book
copies, caches and replay data are under the fresh owned `generated/` directory.

Replace `OWNED` below with the fresh result directory; run sequentially:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/run669.py prepare
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/run669.py probe
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/validate669.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/replay669.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python OWNED/delivery669.py
```

Expected gate: STOPPED_ILLEGAL_CROSSING. Expected diagnostic census: nine
sources/four core draws/eight arm keys;72 admissions=36 matched-domain legal,
24 token-out-of-domain and12 off-law-dimension. Only36 legal diagnostic packets
are encoded,36,972 characters each direction. Original and replay source,
complete key, admission and packet files are byte-identical. Source edit
attempt/rejection plans and full base/core attempt vectors are in those files.
Scientific key hashes exclude trial/source metadata and cover all consumed
reader/action/deck/guard fields declared in PROTOCOL.json.

Main source/key seeds are frozen but never consumed. Do not continue with an
A30 extension of the English key law, a token remapping, separate bilingual
keys, a new main or a statistical variance estimate under this task. No full
instrument, main bootstrap or main scientific table exists to reproduce.

Generated size/SHA-256 receipts are in GENERATED_MANIFEST.json. The historical
CLOCK, START and environment/path-bearing receipts naturally differ in a fresh
run; scientific sources/keys/admissions/packets must match exactly.
