# Reproduce step 2092

Use the pinned Apple Clang 21 build and the Python 3.12 puzzle environment.
Set `results/secondmove_2092_20261129/START.json` for the new run with the UTC
start, measured `time.clock_gettime(time.CLOCK_UPTIME_RAW)` and a 12,600-second
awake limit. Keep the retained artifacts or prepare a separate reproduction
checkout. The generated directory contains all new native and evaluator files.

```sh
python -B scripts/sm2092_intake.py checks
python -B scripts/sm2092_intake.py p26
python -B scripts/sm2092_check.py
python -B scripts/sm2092_run.py freeze
```

The intake clones only the allowlisted public book dependencies and rebuilds
the exact archived tools before replaying the P-EN2 repair. The P26 control
uses the sealed step 2087 packet and the original 26-scout, three-repair
schedule. Its frozen 1,800-second allowance includes the wrapper's
two-second reserve and screening time. Timed repair counts can vary by run.

Commit and push the frozen build and protocol pins before running the pilot.

```sh
python -B scripts/sm2092_run.py stage1
```

The pilot draws from the `PROTOCOL.json` seed namespace and book tags. It first
checks every supplied true move. The search receives each move-withheld
packet on standard input. The size-matched random arm also receives the
planted support size. Each arm has a separate output bundle. The evaluator
pins all 24 bundles before it calculates recovery rates or move distances.
The native solver process receives only the solver-facing packet.
