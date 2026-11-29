# Reproduce step 2072

Use the Apple clang toolchain and the Python 3.12 puzzle environment with NumPy
and python-sat. In a reproduction checkout, create a fresh
`results/supportclock_2072_20261129/START.json` with `utc`, `uptime_s` from
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` and `hard_awake_s` of 12600.
Keep the original receipts and use a clean step 2072 output directory for
regeneration. Copy `LEDGER_CHECK.json` into that directory. The gate refuses
to overwrite its output seal.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
python -B scripts/sp2072_build.py
python -B scripts/sp2072_gate.py design
python -B scripts/sp2072_gate.py run
python -B scripts/sp2072_dose.py
```

The build reads the five solver pins from step 2071, the two step 2071 design
packets and the exact rung-B packet index from step 2068. Its frozen dependencies
use the named historical step 2062 and step 2064 files from lane 3. The eight-error
report uses step 2068's coordinate-only layout, seed construction and public
books. The plans identify the sources, inputs and seeds. The report-only generator
can fall back to a different pinned book in the same language if lexical draws
exhaust. [Build and replays](STAGE0.json) · [Gate S plan](STAGE1_PLAN.json) ·
[Eight-error plan](E8_PLAN.json)

An individual clock estimate takes fields `glyphs`, `deck`, `space`, `support`
and `errors` from a retained `.in.json` packet. It uses the beam and settings
from the committed Gate S plan. Use `--prior-only` for the matching prior arm.

```sh
python -B scripts/sp2072_est.py PACKET OUTPUT
```

The two seals precede grading. Original per-sheet logs, packets and builds are
retained under the ignored `generated/` directory. Their paths, sizes and
SHA-256 hashes are in the manifest. CPU timings and the absolute time field in
the known-key replay input can vary. The fresh P16 test was gated, so there are
no P16 packets to reproduce. [Gate S seal](STAGE1_SEAL.json) ·
[Eight-error seal](E8_SEAL.json) · [Manifest](RETAINED.json)
