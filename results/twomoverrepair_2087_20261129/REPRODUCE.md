# Reproduce step 2087

Use Apple clang 21.0.0 and the local Python 3.12 puzzle environment. Create a fresh
run directory in a clean checkout and set `START.json` for that run with the UTC
start, `awake_start` from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`, and
`hard_awake_s` set to 12,600. Keep stdout, temporary files and the generated
book copies under this task's ignored directory.

The builder checks exact source paths from the step 2046, 2061 and 2075 receipts.
It looks for unavailable generated inputs at those same paths in the other
clones and copies matching bytes into this task's directory. Public book pins
come from step 2068 and the October 25 replication. These files are inputs to
the committed step 2073 generator. The practice geometry contains coordinates.

```sh
python -B -c 'import sys; sys.path.insert(0, "scripts"); import tr2087_build as b; b.build(b.begin("STAGE0"))'
python -B scripts/tr2087_checks.py
python -B scripts/tr2087_run.py freeze
```

Commit and push the exact protocol, checks, build sources and receipt before
running `python -B scripts/tr2087_run.py stage1`. The Stage 1 true-deck check
runs before the repair and matched one-mover arms. If Stage 1 passes, freeze
and push `sweep_protocol` before `stage2`. Freeze and push `gate_protocol`
before `stage3`. The gate uses both supplied sites if Stage 2 misses either
bar. Keep the original outcome if the gate fails.

This run used the same gate with a staggered start. After seven Stage 2 cases
finished, `python -B scripts/tr2087_schedule.py freeze` sealed and graded those
seven. Their counts alone met both bars. Once the resulting protocol was
pushed, `python -B scripts/tr2087_schedule.py gate` ran with one worker until
the eighth pilot case finished. The late pilot retained its original budget.
The gate drawing, search, and grading rules were the same as the sequential run.

A stage can resume with the same runner and intact ignored directory. Completed
native trial receipts are verified before use. The runner samples no truth
during execution, passes only its input wire to each native process, and
hashes each output before opening the evaluator sheets for grading. Measured
CPU determines the cutoff, so rerunning a timed search may produce another
terminal deck. The run's retention manifest identifies the native bytes,
committed source dependencies and sealed solver/evaluator objects.
