# Step 727 reproduction

Run one scientific process at a time. Dependencies are the existing Python 3.12 venv with NumPy/SciPy, Node and the exact completed lane13 paths in AUTHENTICATION.json. No download, private fixture, Eye input, installation or running lane output is needed. Public corpus bytes and every retained factory file are SHA-256 pinned. Only the editedSource export is added; an identical file alias accommodates a legacy relative require. FACTORY_CLOSURE.json restricts the mirror to the actual runtime closure.

The credited allocation is the final ALLOCATION.json: 2,048 paired blocks with both nulls on 512 of them, excluded pilot base 727180000 and main base 727400000, global source namespace 727000000. The original 32-block pilot and 207 completed partial-main blocks are preserved under generated/superseded_before_consumer_fix and are uncredited. They were stopped because the first passage-floor fault fixture did not invoke the actual literal discovery consumer. The actual consumer faults, all affected controls, full allocation instruments and a disjoint fresh pilot were completed before the credited main. CONSUMER_WIRING_RESTART.json and the *_BEFORE_CONSUMER_FIX receipts preserve this history. A second completed 2,048-block cohort was rejected because whole book metadata, including window starts, had created singleton bootstrap strata. Its pilot, source packets and reports are preserved under generated/superseded_before_book_identity_fix and are uncredited. Stable book-ID controls now require 9 pilot/18 main strata, vary window metadata in every instrument block and reject degenerate planted-effect intervals before the final fresh pilot/main. BOOK_IDENTITY_RESTART.json records this correction. The four-hour clock was never restarted.

For quantitative regeneration without overwriting historical receipts, copy the task-owned executable sources and closure specification into a new initially empty ignored directory. From the lane5 repository root:

```sh
set -e
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export WF727_REPLAY_START_UTC="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
/Users/vycdev/eyeloop/venv/bin/python - <<'PY'
from pathlib import Path
import shutil
src=Path('results/wf_fresh_run_confinement_20261030')
dst=src/'generated/reproduction'
assert not dst.exists()
dst.mkdir()
for p in src.iterdir():
    if p.suffix in ('.py','.cjs') and p.name!='deliver727.py' or p.name=='FACTORY_CLOSURE.json':
        shutil.copyfile(p,dst/p.name)
(dst/'generated/tmp').mkdir(parents=True)
(dst/'generated/cache').mkdir()
PY
WF727_REPRO=results/wf_fresh_run_confinement_20261030/generated/reproduction
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/prepare727.py"
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/protocol727.py"
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/controls727.py"
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/instruments727.py"
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/freeze727.py"
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/stages727.py" pilot
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/stages727.py" generate
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/stages727.py" score
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/stages727.py" validate
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/return_rebuild727.py"
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/stages727.py" report
/Users/vycdev/eyeloop/venv/bin/python "$WF727_REPRO/final_qa727.py"
```

The only replay override changes the runtime start clock; the source/key/null laws, all inputs, allocations, 4-hour cap, 25-minute delivery reserve and release rule remain fixed. Packet JSONL, scientific JSON and Markdown are deterministic under these seeds and pinned dependencies. Timings, absolute provenance paths and timestamps are expected to differ. Compare generated/main_packets.jsonl, generated/main_rows.jsonl and SUMMARY.json with GENERATED_MANIFEST.json and the committed report. The fresh pilot must pass the same forecast rule; do not shrink the allocation if it does not.

Production delivery was `python deliver727.py` after all scientific stages passed. That script writes the owned report and pending rows, checks matched counts against the independently reconstructed contrasts, verifies presentation cells and streams a SHA-256/size manifest over this task's generated files only. It is not a scientific reducer and is not needed to regenerate the quantitative results. No shared ledger/map build is run in lane5.
