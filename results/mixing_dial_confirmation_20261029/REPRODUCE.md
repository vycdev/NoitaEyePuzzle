# Reproduce mixing-dial confirmation

Dependencies: Python 3.12, numpy/scipy, Node. No network needed; the nine public
source paths and SHA256s are in PROTOCOL.json. One single-thread compute child.
All seeds/job arrays are in the committed protocol; namespace29million.

Production commands (from repository; Python path on owner Mac):

```
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py init
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py audit
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py freeze
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py packing
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py confirm
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_20261029.py second_order
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_closeout_20261029.py validate
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_closeout_20261029.py report
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_closeout_20261029.py manifests
/Users/vycdev/eyeloop/venv/bin/python scripts/build_research_map.py
node tests/test_research_map.cjs
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
```

Do not overwrite canonical receipts or rerun the ledger-writing report command.
The original timing anchor belongs to this run and cannot be reused for a later
timed campaign. `replay` below regenerates the same frozen packets into a unique
task-owned ignored directory with a fresh bounded replay deadline, leaving all
canonical outputs unchanged:

```
/Users/vycdev/eyeloop/venv/bin/python scripts/mixing_dial_confirmation_closeout_20261029.py replay
```

If old step75 generated packets are absent, Stage0's saved provenance cannot be
rechecked directly; regenerate only the exact step75stage1/sweep synthetic jobs
from its committed PROTOCOL with the frozen CJS worker, in isolated generated
destinations. Never invoke its `eye` mode or retired joint/stability studies.
The new replay needs no old generated files and no Eye arrays. All primary
statistics can be recomputed with features(packet,False) and the documented
inclusive rank formula. Each generated packet records trial,m,book,keyhash;
generated manifests record exact byte sizes and SHA256s. New transition/gap Eye
values and opening-onlyEW are unavailable, so no target-array replay is allowed.
