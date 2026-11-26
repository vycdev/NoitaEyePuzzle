# Replay the practice scores

Use this checkout, Python 3.12 and NumPy 2.5.4. `SOURCES.json` pins the four public downloads. The command restores any missing books under this step's ignored directory, checks their bytes, and regenerates all 160 arm scores against the saved receipts.

```sh
PYTHONPATH=scripts VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -B - <<'PY'
from hashlib import sha256
from urllib.request import Request, urlopen

from fo1826_run import CELLS, COUNT, N, OUT, MODES, draw, read, source_data
from fo1826_score import ranks, scalar_oracle
from ft1578_runtime import ROOT

for book in read(OUT / "SOURCES.json")["books"].values():
    spec = book["raw"]
    target = ROOT / spec["path"]
    if not target.exists():
        request = Request(book["download"], headers={"User-Agent": "Noita puzzle prose research"})
        with urlopen(request, timeout=30) as response:
            payload = response.read(spec["bytes"] + 1)
        assert len(payload) == spec["bytes"]
        assert sha256(payload).hexdigest() == spec["sha256"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)

protocol = read(OUT / "FREEZE.json")
count = 0
for phase in ("PILOT", "VARIANT"):
    saved = read(OUT / f"{phase}.json")
    sources, practice = source_data(phase)
    rows = {(r["law"], r["language"], r["ordinal"], r["arm"]): r for r in saved["rows"]}
    for law, language in CELLS:
        for ordinal in range(COUNT):
            outputs, _, _, _ = draw(sources, practice, phase, law, language, ordinal)
            for arm, cipher in outputs.items():
                row = rows[law, language, ordinal, arm]
                ranked = ranks(cipher, protocol["opening_cuts"], N, MODES[saved["mode"]])
                assert scalar_oracle(ranked) == (row["numerator"], row["denominator"])
                count += 1
assert count == 160
print(f"Reproduced {count} practice scores")
PY
```
