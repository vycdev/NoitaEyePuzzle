# Step979 regeneration

Use Python3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, Apple clang++17
C++ mode and the repository's existing source. No new package is needed.
One numerical worker/thread is allowed while the shared job runs. All generated
writes belong under this directory's ignored `generated/` tree.

Inputs are the exact972 packets/answers/witnesses and977 order4 model binaries
listed in PINS.json. They are read-only. Do not execute a predecessor script
that writes those directories in this lane. Reconstruct missing prerequisites
in a separate authorized regeneration task, then verify the pinned bytes.
No Eye packet, private fixture,978 output, other clone or long-job copy is used.

The executed command sequence is:

```sh
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_setup.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_native.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_controls.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_pilot.py freeze
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_pilot.py 16384
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_pilot.py price
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_pilot.py 131072
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_pilot.py price
# The conditional524288 one-x pass runs only when its measured price and
# resident-memory bound fit the remaining110machine minutes.
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_coverage.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_request.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_phaseb_control.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_close.py recount
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_close.py fold
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_report.py
/Users/vycdev/eyeloop/venv/bin/python scripts/fnob979_close.py manifest
/Users/vycdev/eyeloop/venv/bin/python scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
```

The first pre-pilot control attempt did not reach its forced-event fault site;
SETUP_CORRECTIONS.json records its fixture correction and full successful rerun.
The production core was compiled once and did not change. The tiny-control seed
is979010001; production reuses972's original development packets and their seeds.
Per-call outputs are sealed before grading; the reused development answers are
observational diagnostics and do not make this a blind owner gate. Regenerated
runtime receipts naturally differ; the frozen decoder/models, leaf sets, legal
witnesses and original-input hash checks are the reproducibility targets.

A transient model/network interruption stopped the first wider worker. The locked
`fnob979_resume.py 131072` wrapper resumed missing calls only; completed outputs
were preserved. INTERRUPTION.json records the full-clock gap and conservative
64-second charge for an unsealed interrupted call. The wrapper inherits the
orchestrator priority; an optional own-process nice syscall was unavailable.

These are the historical executed settings and clock window. A future authorized
regeneration uses an isolated checkout and a newly declared clock window, while
preserving the original artifacts and the pinned decoder/model/input bytes.
Environmental interruption receipts are historical provenance, not repeatable
research outcomes.
