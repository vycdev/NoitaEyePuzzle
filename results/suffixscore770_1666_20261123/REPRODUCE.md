# Reproduce the shared suffix scorer

The input allowlist is the 1652 freeze and sealed practice manifests, the two
1660 step-A prefix keys, the corresponding retained one-row requests and
decisions, the 1664 source pins and toy recipes, and the two 1648 model tables.
Only the manifest's previously opened EN0 answer is eligible for grading, and
the pilot writes its decision seal first.

Use the repository's Python 3.12 environment and Apple clang. The exact
compiler flags and binary hash are in [PROTOCOL.json](PROTOCOL.json). Native
pool processes run sequentially. If reproducing the controller, use an isolated
copy with a new START receipt and empty step-1666 output directories. Existing
seals are checked and remain historical.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p generated/suffixscore770_1666/tmp generated/suffixscore770_1666/cache
export TMPDIR="$PWD/generated/suffixscore770_1666/tmp"
export XDG_CACHE_HOME="$PWD/generated/suffixscore770_1666/cache"
xcrun clang++ -std=c++17 -O3 -ffp-contract=off -Wall -Wextra -Werror -dynamiclib \
  scripts/ss1666_search.cpp -o generated/suffixscore770_1666/tmp/graph.dylib
~/eyeloop/venv/bin/python -B scripts/ss1666_run.py preflight
~/eyeloop/venv/bin/python -B scripts/ss1666_run.py exactness
~/eyeloop/venv/bin/python -B scripts/ss1666_run.py protocol
```

Commit the protocol and its pinned source and receipts before `pilot`.
Run `controls` only if the pilot passes, then `fallback` only if the controls
pass. The controller records UTC and measured awake time at stage boundaries.
For a single already retained request the worker takes a request path, an
output path and a CLOCK_UPTIME_RAW deadline. The worker's request contains
only the public practice framing, supplied letters, ciphertext and stock key.
The validation streams come from step 1664's materializing search on toy seeds
16661010 and 16661011. The other ten cases use literal enumeration.
For a fresh START receipt, take `start_awake` from Python's
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` at the recorded UTC start and use
`hard_awake_seconds=10800`.

Each completed graph path corresponds to one distinct tuple of nine readings
because equal-letter edges are unioned before interning. All remaining row
options at a terminal satisfy the observed crop and suffix trajectories.
Only the two leading distinct paths need keys. Their independently checked
certificates are retained in the ignored worker outputs. Score counts are
integer path counts. Floating-point envelopes accelerate traversal while
ambiguous comparisons use the frozen binary64 addition and division order.
The percentile interpolates the exact adjacent ranks with NumPy.
