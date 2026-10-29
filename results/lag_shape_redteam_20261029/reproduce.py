"""Regenerate saved-data results into a fresh ignored directory, no Eye reread."""
import datetime as dt
import json
from pathlib import Path
import shutil
import sys
import time
import run as R

destination=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R.OUT/'generated/replay'
assert destination.is_relative_to(R.OUT/'generated')
destination.mkdir(parents=True,exist_ok=False)
original=R.OUT
for name in ('counter.py','run.py','EYE_PAIR_TABLE.json'):
    shutil.copyfile(original/name,destination/name)
now=dt.datetime.now(dt.timezone.utc).isoformat()
(destination/'START.json').write_text(json.dumps(dict(start_utc=now,monotonic_anchor=time.monotonic(),cap_seconds=10800)))
(destination/'generated').mkdir()
R.OUT=destination
# All calculations reuse published, committed pair counts. No raw Eye access.
for function in (R.freeze,R.stage0,R.prepare,R.stage1,R.pilot,R.main_ranks,R.deletions,R.saved_runs):
    function()
print('Reproduction complete:',destination)
