# Reproduce step 1648

The frozen decision is implemented in `scripts/ps1648_selector.py`.
[FREEZE.json](FREEZE.json) records its rule and the hashes of the compressed
English and Finnish count files. Use Python 3.12 with NumPy and one thread.
The model files in this directory are tracked and usable directly.

The pool API accepts an iterable of legal texts. Each text contains nine
lists of integers, with `a` through `z` represented by 0 through 25 and space
by 26. The supplied-letter mask has the same body lengths and uses `None`
where a letter was withheld. Use the same encoding, crop, pool-building
procedure and model for the query and reference nulls. The reference profile
contains the best score, median, 95th percentile, lift and lead. Use a
separate control pool for each reference. Exclude the whole paired case if
a control from the evaluation panel is the query. The caller must retain and
re-encrypt the selected legal key on every body.

```python
from ps1648_selector import load_model, select_pool

rule = frozen_receipt["rule"]
model = load_model(model_file)
references = [
    select_pool(null_pool, null_crib, model, [], rule)[1]
    for null_pool, null_crib in reference_pairs
]
reading, evidence, reason = select_pool(candidate_pool, crib, model, references, rule)
```

To regenerate the experiment, use an isolated checkout with the new scripts
and plan, the source paths and SHA-256 values in [SOURCES.json](SOURCES.json),
Apple Clang, the pinned step 1642 stock tables, and the legacy lane 1 practice
packet paths named in the archived receipt. Download the files with nonempty
`fetch_url` into their recorded paths. Keep the checked local step 1279 files.
Initialize a fresh `START.json` with current UTC, `CLOCK_UPTIME_RAW`, zero
`anchor_elapsed_seconds` and a 9,000-second cap. Place it in
`results/poolselect_1648_20261123/`. Run, in order,

```sh
mkdir -p generated/poolselect1648
printf '*\n' > generated/poolselect1648/.gitignore
export TMPDIR="$PWD/generated/poolselect1648"
export XDG_CACHE_HOME="$TMPDIR/cache"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
~/eyeloop/venv/bin/python -B scripts/ps1648_run.py development
~/eyeloop/venv/bin/python -B scripts/ps1648_run.py tune
~/eyeloop/venv/bin/python -B scripts/ps1648_run.py test
```

Match candidate stream hashes, score profiles, decisions, all-body replay
counts and accuracy. Timings, absolute paths and compiler builds can differ
across machines. The archived grade reads the published exact text digest
after the new archive decision is sealed.
