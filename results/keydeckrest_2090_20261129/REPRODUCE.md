# Reproduce step 2090

Use Python 3.12 and clang++ on Apple Silicon. The new code uses at most two
background scoring threads. The seven local constructor inputs are generated
from the exact public and repository pins already listed in
[step 2088's build](../keydeckfull_2088_20261129/MENU_BUILD.json). No downloads
were needed. The recipe files are inputs such as spellings and declarations,
not a materialized pool of full rank orders.

## Rebuild the pool without opening the Eyes

From the repository root, run:

```sh
export PYTHONPATH=scripts PYTHONDONTWRITEBYTECODE=1
~/eyeloop/venv/bin/python -B - <<'PY'
from kr2090_pool import WORK, prepare, history
history.environment(WORK/'tmp')
for spec in prepare(history.awake()+2700):
    print(spec)
PY
step2090_work=results/keydeckrest_2090_20261129/generated
export TMPDIR="$PWD/$step2090_work/tmp"
clang++ -O3 -std=c++17 -ffp-contract=off -Wno-deprecated-declarations \
  scripts/kr2090_pool.cpp -o "$step2090_work/pool"
"$step2090_work/pool" "$step2090_work/recipes" "$step2090_work/rebuilt-menu.bin" \
  > "$step2090_work/pool.csv"
~/eyeloop/venv/bin/python -B - <<'PY'
from kr2090_precheck import OUT, WORK, tally, verify_rebuilt
from kf2088_run import read
actual = tally(WORK/'pool.csv')
saved = read(OUT/'POOL.json')
for field in ('totals', 'shards', 'differences'):
    assert actual[field] == saved[field]
assert verify_rebuilt(WORK/'rebuilt-menu.bin') == saved['rebuilt_menu']
print('All source shards, exact counts, and both archived menu hashes matched')
PY
```

The representative of an exact deck is its earliest declaration in the
2088 source order. The in-memory fingerprint table compares reconstructed
83-byte ranks before discarding a duplicate. SHA-256 covers concatenated
rank bytes in that order, separately before and after excluding the 2086
sample and the rebuilt 2088 capped menu. The only emitted rank file above is
the 19,723-deck menu replay witness with its source identifiers.

## Audit scores

The new scorer's complete setting-table parity uses ten synthetic sheets,
200 decks, 82 advances, and two global labelings. Call
`kr2090_scan.build()` and `kr2090_precheck.compare(awake()+90)` to independently
rerun the synthetic comparisons. The historical menu replay is a separate
command, `python -B scripts/kr2090_replay.py`, and opens the published
Eye glyph input only for the previously scored menu. Its local input hashes
are pinned in [2088's protocol](../keydeckfull_2088_20261129/PROTOCOL.json).

[The power protocol](POWER_PROTOCOL.json) declares the book slices, seed
namespaces, nested samples and extrapolation. [The sheets](SHEETS.json) carry
the deck indices and declaration IDs, advance, source offsets, label and
input digests, per-size null maxima and both observed scores where completed.
The same permuted control labels give the matched keyed null through the
exact reset bijection. A synthetic sheet regenerates via
`kr2090_power.Case(pool, ordinal, limit)`. The run limits and partial schedule
are part of the reported outcome. The Eye pass requires the full six-cell
power gate.
