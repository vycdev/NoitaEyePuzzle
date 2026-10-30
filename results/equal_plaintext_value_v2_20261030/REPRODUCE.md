# Regenerate in a new path

Use the absolute interpreter `/Users/vycdev/eyeloop/venv/bin/python`, Apple clang++ with C++17, and the package versions in DEPENDENCIES.json. One computational worker at a time; all numerical pools are one. There are no downloads or corpora. The old step391 tracked framing and diagnostic remain read-only. HAND_POSITIVE_PLANT.json is a byte-identical copy of the exposed old positive hand fixture, so its ignored historical generated directory is not needed.

Create a new directory directly beneath `results/`, copy the task's `.py` files, `sampler.cpp` and `HAND_POSITIVE_PLANT.json` there, and compile the executable into that directory's `generated/`. Never replay over the preserved first-pass path. For example:

```sh
mkdir -p results/equal_plaintext_value_v2_replay/generated/tmp
cp results/equal_plaintext_value_v2_20261030/*.py results/equal_plaintext_value_v2_replay/
cp results/equal_plaintext_value_v2_20261030/sampler.cpp results/equal_plaintext_value_v2_replay/
cp results/equal_plaintext_value_v2_20261030/HAND_POSITIVE_PLANT.json results/equal_plaintext_value_v2_replay/
clang++ -O3 -std=c++17 results/equal_plaintext_value_v2_replay/sampler.cpp -o results/equal_plaintext_value_v2_replay/generated/sampler
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import datetime, sys
sys.path.insert(0, 'results/equal_plaintext_value_v2_replay')
import run as r
r.START=datetime.datetime.now(datetime.timezone.utc)
r.END=r.START+datetime.timedelta(hours=4)
r.stage0()
r.validation()
r.rehearsal()
r.pilot()
# Current source already has the correct global budget; the historical
# amendment function also corrects the provisional selected-key cost term.
p=r.apply_budget_amendment()
print('Pilot:',p['verdict'],p['forecast_s_at_2x'],p['available_s'])
# Do not automatically run a main based on a historical saved pass.
# A newly authorized main must use its own fresh pre-data freeze and budgets.
PY
```

The exact counts, key/source p values and planted ciphertexts reproduce on the same C++ standard library. Platform-specific standard random-distribution implementations can change seed realizations on another platform. Timing and runtime-gate outcomes depend on host load. The historical source-counter times were 114.148280 seconds for K0 and 122.917895 seconds for LF4 at N6/A3. The stored pilot uses a maximum-cost operation proxy, a four-times per-fibre extrapolation allowance and a further two-times overall safety factor. Its 900-second delivery reserve was declared before pilot grading.

The final report is a pure disk rebuild: `deliver.py` authenticates and rechecks all 16 rehearsal/pilot routes and the pilot output seal, computes compact tables, serializes its report input and uses the same Markdown/final-prose renderer exercised before the pilot. Running it in the preserved first-pass directory rewrites only identical task-owned summaries/rows and their manifest; it draws no source and invokes no solver. Its current receipt assertions intentionally expect this stopped first-pass design, so do not use it to mislabel a replay whose timing gate differs.

For the independent full-word audit, run `generated/sampler audit N A MODE` for N4/A2, N4/A3 and N5/A2, both K0 and LF4. Compare the entire integer output with the corresponding `weights_N*_A*_*` file. This uses the card-location scatter engine, replays each full useful word from reset, and directly traverses compatible three-body tuples without the inclusion/exclusion table. Suffix/deck multiplicities remain algebraically factored, as proved in SAMPLER_THEORY.md. FULL_WORD_REPLAY_AUDIT.json records all six exact matches.

Random namespaces: validation 408010000+, development rehearsal 408205000/408205100 and 408206000/408206100 (three plants each), power pilot 408300000/408300100 (two each), bootstrap 408310000+, report-calibration hand tests 408399990+. The unused main namespace was 408400000+. Prior seeds391999000 and391900502 are explicitly exposed hand fixtures, not fresh plants. Replayed validation draws are the same 120,000 draws, not additional independent experiments.

PILOT_INITIAL_BUDGET.json and `generated/pilot_initial_driver.py` preserve the provisional inherited 90-minute cap and erroneous all-key draw-cost factor. PILOT_BUDGET_AMENDMENT.json records the cap correction before calibration; PILOT_FORECAST_CORRECTION.json records the dimensional correction. PILOT.json is the corrected planning result. No main data were generated or viewed, no main law freeze was written, and no coefficient or Eye bit range was computed.
