# Reproduce step 2089

The reader is `scripts/sb2005_worker.py` with the unchanged CaDiCaL backend and
macOS launcher pinned by step 2005. Its compatibility setting is one exact
16-card space move, as on Panel A of step 2020. The key round trip checks a
physical reset/advance/move, inverse trace and independent coordinate replay.

`PILOT_PLAN.json` gives the corrected public book split, source pins, seeds,
sampled plant widths and caps. The draw uses the existing step 2073/2034
source construction with step 2048 dictionary completion. Four replacement
public volumes are listed with the exact mirror URLs in `HOLDOUT.json`.
The other four are pinned local Gutenberg books from the step 2068 manifest.
The regenerated sheet must have the published exact forks, 1,027 glyphs,
glyph 66 at the start and zero adjacent equal glyphs.

On macOS, use the configured `~/eyeloop/venv/bin/python -B` and run these
commands from the repository in a fresh checkout. Copy any missing pinned
public book files from an exact local cache or the stated public mirror.
Keep all recreated inputs, books and caches under the task's ignored
`generated/` directory. Book path pins can point to the explicitly named
step 2068 cache for books already present in this lane. A reproduction gets
a fresh `CLOCK_UPTIME_RAW` origin in its local `START.json`, retaining the
12,600-second budget and original pilot plan. Use an isolated checkout when
regenerating these receipts. The first-pass timings include process startup,
and the reported Mac CPU totals can vary across reproductions.

```sh
mkdir -p results/cribdrag_2089_20261129/generated/build
~/eyeloop/venv/bin/python -B -c 'import sys; sys.path.insert(0,"scripts"); from cd2089_banks import OUT; from ft1578_runtime import awake, utc, write; write(OUT/"START.json", dict(utc=utc(), start_awake=awake(), limit_awake_seconds=12600))'
~/eyeloop/venv/bin/python -B scripts/cd2089_run.py --rebuild
~/eyeloop/venv/bin/python -B scripts/cd2089_banks.py
~/eyeloop/venv/bin/python -B scripts/cd2089_run.py
~/eyeloop/venv/bin/python -B scripts/cd2089_audit.py
```

Rebuild the launcher as `jl1966_limit` before renaming it to `js2005-v1`.
The Mach-O output name affects its hash. The build commands and all verified
binary hashes are in `STAGE0.json`. For a full fresh reproduction, build and
run the round-trip intake before reusing a historical `STAGE0.json` receipt.

The primary pilot uses 20 real step 980 patterns and 20 near misses for each
of eight synthetic sheets. A near miss changes 1–3 shared tree cells in the
existing pattern. The shuffle counterpart locks the first 30 glyphs per
body and preserves each body's histogram and lack of adjacent repeats. It
gets the same 41 patterns. Each worker sees a single opaque packet. Truth
labels are in the pilot manifest because this stage calibrates on practice
sheets. Exact input hashes govern the reuse of timing rows from the earlier
source split. A cap leaves the existence of a key unresolved.

`SCREENED_PATTERNS.json` lists the target queue by bank and pattern hash.
`cd2089_banks.py` reconstructs its full equality arrays in the ignored
`BANK_PATTERNS.json`. The step 1132 expansion is checked against the exact
SHA-256 and byte length of the historical full menu. The original ciphertext
is outside the input allowlist for all these commands.
