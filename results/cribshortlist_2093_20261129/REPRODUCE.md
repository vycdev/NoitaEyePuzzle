# Reproducing step 2093

Run from a separate checkout with the step 2089 ignored archive available. Use
the macOS Python 3.12 environment and the backend pinned in
`STAGE0_CORRECTNESS.json`. Put temporary files and caches in this step's ignored
`generated/` directory. Create a new clock receipt from the current UTC time and
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` before launching any stage.

```sh
~/eyeloop/venv/bin/python -B scripts/cs2093_run.py intake
~/eyeloop/venv/bin/python -B scripts/cs2093_census.py
~/eyeloop/venv/bin/python -B scripts/cs2093_run.py pilot
```

The intake copies both exact binaries from the step 2089 build and matches the
installed SAT backend to that same archive. The fresh round-trip seed and
synthetic inputs are retained in `generated/known_key_roundtrip.json`. Matching
replay artifacts are the input bytes, worker log and normalized decision bytes.
The CPU-limit signal, timings and sampled progress counters are OS- and
load-dependent. The capped replay exited via a different CPU-limit signal on
this run.

The census uses the 8,240 patterns in the saved step 2089 order. One edit
changes one shared opening group, keeping the space token and the rule for
splitting a repeated ordinary token into a singleton. A source may lose space
cells and can never add them. The assignment counts edits before the archived
renaming step. The graph counts a pair within the smaller legal distance in
either direction, and the retained rows also give the directional counts.
The eight partition filters and finite oracle use seed `2093`. The exact
neighbour graph and aligned count arrays are kept in
`generated/CENSUS_ROWS.json`. The row index is the index in
`SCREENED_PATTERNS.json` in step 2089.

The pilot uses the fixed input hashes in `PILOT_PLAN.json`. The first six
labels are taken from the step 2089 plan's book order. The near-miss selection
uses its 30-second journal before any full reads are launched. A saved job
receipt can be reused with the same input bytes and CPU cap. The archived
selector and reader use one 16-card move and no supplied key components or
letter names. This reproduction runs only synthetic packets.
