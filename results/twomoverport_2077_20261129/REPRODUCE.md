# Reproduce step 2077

Use Apple clang and Python 3.12 with the repository's practice dependencies. The
source generator is the unmodified `scripts/tm2073_sheets.py`. Its four books and
opening geometry are pinned through step 2068. The English and Finnish tables
are pinned in `ARCHIVE_REBUILD.json`. Every retained executable, wire packet and
output has a size and SHA-256 in `RETAINED.json`.

To rerun a retained search, build the new reader in the ignored step directory.

```sh
step=results/twomoverport_2077_20261129/generated
clang++ -O3 -std=c++20 -Wall -Wextra -Werror scripts/tm2077_v1.cpp -o "$step/tm2077-replay"
```

Pass the two pinned language tables as arguments. Feed a copy of the retained
`.in` packet on standard input after replacing the last field of its first
line with a future macOS `CLOCK_UPTIME_RAW` deadline. The search uses CPU seconds
for the budget and the seed embedded in the packet. Timed search trajectories
can differ even when executable and input hashes match.

In a separate development checkout with a fresh step output directory, create
`START.json` with these keys. Use the current UTC time for `utc` and the current
Python `time.clock_gettime(time.CLOCK_UPTIME_RAW)` reading for `start_awake`.
Set `hard_awake_s` to 12600 and `closeout_reserve_s` to 240. Make the earlier step's
retained synthetic fixtures and pinned books and language tables available at
their recorded paths.

```sh
python -B scripts/tm2077_run.py archive --case FI2-2
python -B scripts/tm2077_run.py archive --case EN2-1
python -B scripts/tm2077_run.py intake
python -B scripts/tm2077_run.py design
python -B scripts/tm2077_run.py development
```

If the two fresh development compatibility checks miss, run
`python -B scripts/tm2077_run.py compatibility` to check the unchanged reader on
the two archived single-mover fixtures. Keep the two groups separate in the
record. An eligible development result permits `python -B scripts/tm2077_run.py pilot`.

The pilot and development namespaces, input hashes and evaluator commitments are
in their receipts. Only an exact five-of-eight pilot qualifies for `freeze`.
P21 requires that the identical freeze is on origin main before any fresh draw.
The controller passes workers only glyphs, starting deck, advance, the search
seed and the two language tables. Answers stay in evaluator memory until the
worker outputs are sealed. The final record can be regenerated with
`python -B scripts/tm2077_close.py` in the run's own checkout.
