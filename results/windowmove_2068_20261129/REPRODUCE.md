# Reproduce the step 2068 practice experiment

Use Apple clang 21.0.0 and the Python 3.12 puzzle venv with python-sat. Work in a checkout with no existing results for step 2068. Leave the historical lanes read-only. Build inputs are the archived Step 2062 headers and bilingual language tables in lane 3, the coordinate-only Step 2048 layout in lane 2 and the task's pinned public books from those lanes. The exact-score binaries are compared with lane 3. The repair is rebuilt against the hash committed at `00432cfdf`. [Input and build pins](INTAKE_BUILD.json)

Create a new awake clock in the reproduction checkout, then run the stages in order.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p results/windowmove_2068_20261129/generated/tmp
python -B - <<'PY'
import datetime, json, time
from pathlib import Path

p = Path("results/windowmove_2068_20261129/START.json")
with p.open("x") as stream:
    json.dump({"utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
               "uptime_s": time.clock_gettime(time.CLOCK_UPTIME_RAW),
               "hard_awake_s": 12600, "clock": "CLOCK_UPTIME_RAW"}, stream)
    stream.write("\n")
PY
python -B scripts/wm2068_build.py
python -B scripts/wm2068_sheets.py dev
python -B scripts/wm2068_run.py pilot
python -B scripts/wm2068_controls.py
```

The development seed namespace, book selection and width order are in `wm2068_sheets.py`. The 246 unique post-fork ties use the retained spans from the longer published windows. Cells are zero-based. Source generation preserves the recorded opening tree and tied letters with ordinary words from public English and Finnish books. Random sampled move widths, origins, wrong-card slots and choices derive from the named seed namespace. [Geometry](GEOMETRY.json)

The starter ranks candidates by exact tie count, exact whole-message score and transport votes. The beam visits at most six rows per width and widens or rewires each move through transpositions. One exact move step alternates with a 12-second slice of the frozen K24 deck repair. The highest 12 starts get round-robin turns until the CPU cap or a score-zero copy-consistent replay. The shifted pilot replaces all 246 ties with false ones and preserves the body pairs. The W4 distance is checked against the matched Separator donor and the independently rebuilt W4 space row. [Pilot settings](STAGE1_PLAN.json)

Use `python -B scripts/wm2068_edges.py` after a failed pilot to reproduce the conditional forcing diagnostic. This diagnostic receives the planted active slots and space clocks. At 16 errors the identities of the wrong cards remain unknown. The pilot search itself receives neither of these oracle inputs.

Search logs contain CPU fields. The exact length of capped kick-and-descend runs depends on timing and can change their terminal state. The retained file manifest identifies the original inputs, binaries, answer files, final moves and logs.
