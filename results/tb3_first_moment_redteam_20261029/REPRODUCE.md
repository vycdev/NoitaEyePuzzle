# Reproduction

Run from repository root with the named external read-only clones and all pinned inputs available. Do not run on Eye inputs. This recreates only the frozen synthetic step160 arrays in this lane's ignored generated directory and overwrites those local arrays and local receipts. Set numerical pools to one (the script sets them before NumPy import); no cross-clone module imports or caches are used.

```
/Users/vycdev/eyeloop/venv/bin/python results/tb3_first_moment_redteam_20261029/step160.py finite
/Users/vycdev/eyeloop/venv/bin/python results/tb3_first_moment_redteam_20261029/step160.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/tb3_first_moment_redteam_20261029/step160.py main
```

Proceed in this order only if finite passes, followed by a successful pilot/capability check. Main requires that both checks passed; the CLI does not enforce prior invocation. Compare generated array hashes against GENERATED_MANIFEST.json, as well as all values in FINITE.json, PILOT.json, CAPABILITY.json and MAIN.json; stage timing fields naturally change. Exact capability sums the binomial distribution, equivalent to the expected fraction of 1,000 trials, rather than running a Monte Carlo experiment. The post-run TABLE and WITNESS are readable summaries of the already frozen calculations and are not inputs to the experiment. No source-clone file is written.
