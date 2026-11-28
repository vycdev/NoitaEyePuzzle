# Reproduce step 2028

Use macOS, Python 3.12 from the research venv, Apple Clang, and the already
retained practice inputs and builds. In a scratch checkout inside the authorized
workspace, preserve the original receipts and create a new
`results/windowtie_2028_20261128/START.json` recording UTC and
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `uptime_seconds`. Set the cap to
12,600 seconds. Each command checks the awake clock and invokes at most one
native child at a time. The controller sets repository-local temp and cache
paths.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/wt2028_run.py 0
python -B scripts/wt2028_run.py freeze
python -B scripts/wt2028_run.py 1
```

The [intake](STAGE0.json) pins the eight `price-en1` through `price-en4` and
`price-fi1` through `price-fi4` sheets from step 2027, their two cut receipts
and the repaired tie file. The pilot uses the held-out rank cohort and
the cut lengths recorded in stage 3. The earlier stage 1 receipt supplies the
historical cut definition and context. Ciphertext prefixes on these sheets
share the packet's own opening depths.

Step 2025's `STAGE0.json` pins the original step 2021 bank executable and its
two build includes, the historical width adapter, and the step 2025
move-withheld binary. The step 2021 build and prior are read from lane 1.
The intake copies the verified binaries here and rebuilds the five-card
versions from existing sources. The new chart build uses
`clang++ -O3 -std=c++20 -Wall -Wextra -Werror scripts/wt2028_ties.cpp`.
The exhaustive oracle uses seed 20281128. Window shifts use seeds
2028112800 through 2028112807 in sheet order. Eight-decision alternatives
reuse the step 2025 exponential-race sampler, with this cohort's labels.

The [freeze](FREEZE.json) pins the exact plans and probe implementations before
the pilot. Regenerated clock values, CPU timings and compiler metadata can vary.
Compare decisions, cut indices, and rejection counts. The stage 2 checkpoint is
the gate disposition. The arm that would recover decks would need a passing
schedule result first. Neither arm cleared the frozen gate here.
