# Step946 engineering reconstruction

Use the committed final `scripts/a27_speed946*` implementations, Python3.12/numpy and Apple clang. Each script forces numerical libraries to one thread and stores caches and temporary files in its own ignored generated tree. This is a synthetic engineering replay, not a fresh owner gate. Preserve committed receipts; use a separately directed research checkout for reconstruction and re-price on its hardware. Do not run the one-time `a27_speed946_setup.py`: it is an authoring snapshot and now refuses to overwrite final packages.

With ignored inputs absent, first run the frozen public runtime provisioner (no gate preparation):

```
/Users/vycdev/eyeloop/venv/bin/python -B -c 'import sys;sys.path.insert(0,"scripts");from a27_speed946_runtime import ensure;from a27_speed946_common import read,R;ensure(read(R/"GATE_CONFIG_B2.json"))'
```

It rebuilds the exact T-only language table/lexicon from public PG11/84, copies the compact frozen calibration/opening plan, builds the owned engine/source sampler and provisions B2's pinned books. Changed normalized public bytes block instead of substituting a source. No historical ignored runtime, other clone, live job or Eye file is needed. The old923 first control per rule can be regenerated exactly from its published seeds when missing.

Engineering stage commands, executed sequentially with one numerical worker:

```
python -B scripts/a27_speed946_controls.py build
python -B scripts/a27_speed946_controls.py finite
python -B scripts/a27_speed946_historical.py regenerate
python -B scripts/a27_speed946_controls.py replay
python -B scripts/a27_speed946_historical.py compare
python -B scripts/a27_speed946_pilot.py books
python -B scripts/a27_speed946_pilot.py freeze
python -B scripts/a27_speed946_pilot.py generate
python -B scripts/a27_speed946_pilot.py solve
python -B scripts/a27_speed946_pilot.py grade
```

Compile the additional owned `scripts/a27_speed946_baseline939.cpp` to `results/a27_speed_20261102/generated/baseline939.dylib` with `clang++ -O3 -std=c++17 -dynamiclib`, charging the build. Then run `a27_speed946_timing.py plan`, `b2`, `rest`, `forecast` in that order. Respect SPEED_STOP.json before the remaining timing/package stages. All old seeds are exact historical replays; all fresh seeds lie in946000000..946999999. The original clock/accounting caps remain enforced; a newly directed replay must record its own start before execution, not falsify a historical start.

Package creation is `a27_speed946_package.py freeze`; it generates only configuration/protocol/draft files. `a27_speed946_runtimecheck.py`, `a27_speed946_resume_test.py`, and `a27_speed946_deliverycheck.py` perform engineering controls. Existing sealed resume fixtures must be preserved; a new independently directed test needs a new owned output directory. None calls gate-cohort preparation. The independent recount is `a27_speed946_recount.py`; `a27_speed946_package.py pins` authenticates final source edits, and `a27_speed946_close.py` writes the note/ledger/manifest after engineering completion. The full per-file bulk manifest is ignored, with its hash/size and grouped entry digests committed in GENERATED_MANIFEST.json.

The future gate executable is `a27_speed946_longjob.py --rule RULE --mode all --resume`; B2 retains its original supplied-two-symbol `--pilot` mode. These are future-only commands and were **not** run for any gate or pilot cohort here. Six separate full-width one-label interrupt/resume fixtures exercise all729keyword partitions and independent collection without owner-gate credit. Request drafts are inert; no live request path or Eye runner is written/submitted.
