# Step779 reproduction

Run from `/Users/vycdev/code/NoitaEyePuzzle-lane3` in a clean checkout with the
task's generated directory initially absent. Preserve existing historical bulk;
do not delete it to make a rerun work. All new files belong under this task's
`generated/` directory. Read-only prerequisites are the public books and pinned
constructor closure named by the759/766 code, the first saved synthetic759
source in lane2, the four pinned native libraries in lane1, and the775 saved
streams in lane1. Their input paths and hashes are in PINS and constructor
`generated/*/keys/pins.json`; no777/778 input is needed.

Set compiler TMPDIR to this task's `generated/tmp`, then compile:

```sh
mkdir -p results/site_lead_text_20261031/generated/tmp results/site_lead_text_20261031/generated/cache
TMPDIR="$PWD/results/site_lead_text_20261031/generated/tmp" clang++ -std=c++17 -O2 results/site_lead_text_20261031/watch779.cpp -o results/site_lead_text_20261031/generated/watch779
TMPDIR="$PWD/results/site_lead_text_20261031/generated/tmp" clang++ -std=c++17 -O2 -dynamiclib results/site_lead_text_20261031/verify779.cpp -o results/site_lead_text_20261031/generated/verify779.dylib
```

Every Python invocation uses this launcher pattern from a non-login shell,
through pipes. Substitute TAG, MODULE, FUNCTION and argument strings. The
watcher starts the child through unedited boot754.py with absolute Python and
`-I -S -B`. The outer launcher and every Python child begin with a marker and
faulthandler. Node begins with its marker/uncaught-exception handler and writes
its own CPU clock; its constructor uses `--single-threaded --v8-pool-size=1`.
The watcher adapter uses only child-written CPU heartbeats, with no ps/libproc.
There are at most two startup retries, with every stall preserved as an event.

```sh
/Users/vycdev/eyeloop/venv/bin/python -I -S -B -c "print('779_OUTER_BOOT',flush=True);import faulthandler;faulthandler.enable();import runpy,sys;sys.argv=['results/site_lead_text_20261031/outer779.py','TAG','0','results/site_lead_text_20261031/entry779.py','MODULE','FUNCTION'];runpy.run_path(sys.argv[0],run_name='__main__')"
```

Run these jobs serially, never two numerical workers together:

1. `controls779 preflight`
2. `pre779 stage12`
3. `validate779 precohort`
4. `cohort779 run pilot 256 64 0` (append these strings to `sys.argv`)
5. `supplement779 pilot_done`
6. If the instrument passed, `cohort779 main`; an unpowered gate still runs a census.
7. `cohort779 finish`
8. `validate779 run`
9. `audit779 run`, then `validate779 rebuild`
10. `supplement779 main`
11. `deliver779 report`

The recorded run fixes the start UTC in base779.py. A new authorized run must
use its own start and namespace rather than inheriting this historical clock;
the old code/receipts and this run's rows remain preserved. The exact recorded
scientific code is frozen in SCIENCE_FREEZE; reproduction of historical rows
uses its existing trial namespaces779100000+ (pilot),779200000+ (main), source
audit779020000+, and power seeds779030000+n+round(rate*1e6).

All reducer inputs and full histograms are in manifest-pinned ignored bulk.
The empty rebuild asserts row counts before reduction and compares canonical
JSON, every label/renderer fixture, the pilot instrument and seeded power.
The delivery adapter separately checks compact exports against the full tables.
All original packets physically emit and decode through the separate location
routine; nulls replay their parent-bound channel. The independent detector uses
a sliding bijection, rather than production's rebuild-at-each-start algorithm.

Stage only this task's files and the two named notes files. Run the unedited
`scripts/check_artifact_budget.py` via `deliver779 budget`; its private subprocess
adapter adds the four per-command Git resource options without changing the
shared checker or persistent configuration. Every direct Git command uses:

```sh
git -c pack.threads=1 -c index.threads=1 -c maintenance.auto=false -c gc.auto=0 ...
```

Commit only owned files, push origin main, and on a rejected push pull with
rebase using the same options and push again. Do not build or edit shared maps,
ledgers, README or AGENTS. No external post or Eye run follows this study.
