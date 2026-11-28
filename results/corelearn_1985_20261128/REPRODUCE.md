# Replay step 1985

Use the repository's Python 3.12 environment and Apple Clang 21.0.0
(clang-2100.3.34.2). All inputs are synthetic. [The pilot freeze](PILOT_FREEZE.json)
lists the archived step 1950 practice packet and answer hashes. The runner
reads those exact files from the current checkout or, if missing, the sibling
lane 2 checkout. It also checks the archived intake wires and witness streams
in lane 2. Step 1950's archive and step 1981's
[replay instructions](../movesupport_1981_20261128/REPRODUCE.md) document the
historical inputs.

Run intake in a disposable checkout because it writes new clock and intake
receipts. The path in step 1983's freeze must contain the pinned macOS limit
launcher. The launcher source is `scripts/jl1966_limit.c`.

```sh
py=~/eyeloop/venv/bin/python
"$py" -B scripts/cl1985_run.py "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
```

To run the published pilot with a fresh deadline, restore the tracked
`STAGE0.json` after rebuilding its executables, keep the fresh `START.json`
and remove `STAGE1_START.json` in the disposable checkout. Then run
`"$py" -B scripts/cl1985_pilot.py run`. It fetches origin to confirm the
frozen protocol was pushed. CPU-capped deletion tests can vary by machine
and load. The explicit rules themselves can be checked independently of the
deletion timings.

To recheck one recorded rule, choose its cohort and tag and run the following
in a checkout containing the pinned native binary and limit launcher.

```sh
PYTHONPATH=scripts "$py" -B - <<'PY'
from cl1985_pilot import NativeDeck, VERIFY_CAP, deck, refuted
from cl1985_run import OUT, WORK
from ft1578_runtime import awake, environment, read
from su1981_run import case_paths

label, tag = "EN1", "near1-01"
environment(WORK / "cache")
receipt = read(OUT / "STAGE1.json")["cohorts"][label]
row = next(row for row in receipt["cases"] if row["tag"] == tag)
packet, _, _, _ = deck(label)
check = NativeDeck(packet, WORK / "independent-replay" / label, awake() + 60)
paths = case_paths(check.folder / tag)
result = check.check(row["core"], VERIFY_CAP, paths)
assert refuted(result)
print(result["status"], result["nodes"], result["cpu_seconds"])
PY
```

## Replay the learned search

The search uses python-sat 1.9.dev17 with Minisat22. Rebuild its shared native
library and regenerate the ladder inputs in a disposable checkout. The
rung packets contain only glyphs, equality patterns and the stated in-card
disclosure. Put a pinned copy of the native limit launcher in `generated/`.

```sh
work=results/corelearn_1985_20261128/generated
mkdir -p "$work/cache"
export TMPDIR="$PWD/$work/cache"
"$work/cl1985-limit" 5368709120 120 "$(command -v clang++)" -std=c++20 -O3 \
  -Wall -Wextra -Werror -dynamiclib scripts/cl1985_native.cpp -o "$work/cl1985-native.dylib"
PYTHONPATH=scripts "$py" -B - <<'PY'
from cl1985_pilot import deck
from cl1985_search import FREEZE, disclosure, job
from ft1578_runtime import read, verify

plan = read(FREEZE)
verify(plan["native"])
for panel in plan["rung_sequence"]:
    for case in panel["cases"]:
        label = case["tag"].split("-")[0]
        rebuilt = job(case["tag"], deck(label)[0], disclosure(label, panel["s"]), case["cap"])
        assert rebuilt == case
PY
```

With a fresh `START.json` and no `STAGE2_START.json` in the disposable
checkout, run `"$py" -B scripts/cl1985_search.py run`. The retained rule
streams record the original full support, the independently verified core
and the digest of its reconstructed native packet. Proposal counts can
change at CPU limits.
