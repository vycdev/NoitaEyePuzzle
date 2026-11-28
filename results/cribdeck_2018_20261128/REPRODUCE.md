# Reproduce step 2018

Run from the repository root on macOS arm64 with Apple clang, Python 3.12,
NumPy and python-sat with CaDiCaL 1.9.5. The tables and executable for intake
come from the local ignored step 2012 build. The only case inputs are the
six named step 2012 development plants and its Finnish W4 packet. The
control shuffle uses the English 2 plant. The runner verifies the archive
files against the step 2012 receipts. The historical native reader receives
a new awake deadline on the archived Finnish 1 packet.

Use a fresh output directory in a reproduction clone with the step 2012
artifacts available. To rebuild those inputs, follow the step 2012
reproduction instructions. No Eye message files are part of this replay.

```bash
export PYTHONDONTWRITEBYTECODE=1
mkdir -p results/cribdeck_2018_20261128/generated/tmp
export TMPDIR="$PWD/results/cribdeck_2018_20261128/generated/tmp"
python -B - <<'PY'
import subprocess
import sys
sys.path.insert(0, "scripts")
from ft1578_runtime import awake, free_disk, pin, read, ROOT, utc, verify, write

out = ROOT / "results/cribdeck_2018_20261128"
prior = ROOT / "results/deckready_2012_20261128"
start = dict(utc=utc(), start_awake=awake(), free_bytes=free_disk(),
             limit_awake_s=12600, maximum_workers=2, step=2018)
write(out / "START.json", start)
write(out / "STAGE0_START.json", dict(utc=utc(), awake_s=0, limit_s=1500))
frozen = read(prior / "FREEZE.json")
for item in [frozen["executable"], *frozen["models"].values(), frozen["source_pins"][0]]:
    verify(item)
archived = read(prior / "STAGE2_SEAL.json")["cases"]["fi1"]["input"]
wire = (ROOT / verify(archived)["path"]).read_text().splitlines()
header = wire[0].split()
header[-1] = str(start["start_awake"] + 1500)
wire[0] = " ".join(header)
work = out / "generated"
incoming = work / "co2012-fi1.in"
incoming.write_text("\n".join(wire) + "\n")
models = [str(ROOT / frozen["models"][lang]["path"]) for lang in ("en", "fi")]
with incoming.open() as inputs, (work / "co2012-fi1.out").open("w") as outputs, \
     (work / "co2012-fi1.log").open("w") as progress:
    subprocess.run([str(ROOT / frozen["executable"]["path"]), *models],
                   stdin=inputs, stdout=outputs, stderr=progress, check=True)
PY
python -B scripts/cd2018_run.py intake
python -B scripts/cd2018_audit.py
python -B scripts/cd2018_run.py pilot
```

The oracle supplies the true card only at coordinates with a unique
pre-space placement. The unit advance and the space reader at zero are
coordinate choices. The wire has nine glyph bodies, a shared opening
equality pattern, fixed card assignments, and up to 48 prelude layout
proposals sampled without the unfixed planted deck. The annealer completes
each proposed deck, mutates free cards or translates prelude fragments,
and searches the space move at sizes 2–35 with both 2012 language tables.
Post-space tests follow the disclosed space schedule inside the crib. A
candidate must satisfy every crib cell and replay all nine messages under
its own decoded space schedule to count as a legal witness. The pilot
uses step 2012's direct named agreement and true-size check. No tuning
used an answer from the running pilot.

Read [PILOT_PROTOCOL.json](PILOT_PROTOCOL.json) for the build hash, fixed
oracle order and seed domain. CPU-timed search trajectories can differ with
machine load. The corrected exhaustive toy audit uses the same frozen
relation code and checks full-message compatible keys. Its counts
supersede the initial toy check, whose move-legality helper indexed the
pull permutation incorrectly.
