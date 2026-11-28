# Replay the guarded support census

The [freeze](FREEZE.json) records seeds, exact synthetic input pins, source
and executable hashes, the guard, and the eight-site visit order. The
[retention manifest](RETAINED.json) identifies the ignored replay artifacts.
Use the Mac Python 3.12 puzzle environment and Clang. Step 1963's checker and
handoff are read from the sibling lane 3 checkout. No Eye packet is needed.

To reconstruct the two guarded binaries from the frozen sources, run this
from the repository root. Compare the resulting binary hashes to `FREEZE.json`.

```sh
mkdir -p results/guardsupport_1989_20261128/generated
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from gs1989_build import build
from gs1989_run import OUT, WORK, awake, environment, read, verify

environment(WORK / 'cache')
pins = build(awake() + 900)
for expected, actual in zip(read(OUT / 'FREEZE.json')['binaries'], pins[:2], strict=True):
    verify(expected, actual['path'])
PY
```

Use a disposable checkout for a full replay, with the allowlisted ignored
practice data from step 1950 and the step 1982 and 1981 intake dependencies.
Preserve the archived receipts separately before replaying. The pilot command
checks that the supplied commit contains the frozen rule and is on origin
main. For a direct local comparison, replay a K24 pilot case with the committed
rule and a separate ignored output directory.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from gs1989_census import Census, grade_case, mask
from gs1989_plants import prepare_case
from gs1989_run import OUT, WORK, awake, environment, read

environment(WORK / 'cache')
seeds = read(OUT / 'FREEZE.json')['seeds']
packet, truth, support, _ = prepare_case('FI1', 'plant', 24, 'pattern', seeds)
run = Census(packet, WORK / 'replay' / 'FI1', awake() + 3600).run(blocks=2)
print(grade_case(run, truth, mask(support)))
PY
```

Compare the carried frontier hashes, root call counts, survivor counts and
witnesses. Timing-dependent root event hashes will normally differ. A frontier
row contains two bit masks `[required, possible]` in the space-zero gauge.
Bit `p` describes site `p`. A completed block reports its full survivor count
even when only the first 256 states can be retained.
