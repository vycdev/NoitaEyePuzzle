#!/usr/bin/env python3
"""Reproduce frozen counts in empty ignored storage outside the original clock window."""
import json,runpy,shutil
import run432 as r
r.clock=lambda stage: 0.0
r.validate_frozen()
d=r.G/'independent_replay';shutil.rmtree(d,ignore_errors=True)
for stage in ('pilot','main'):
    r.execute(stage,d/stage)
    for name in ('export.json','measure/rows.json','summary.json','prose.txt'):
        assert (d/stage/name).read_bytes()==(r.G/'initial'/stage/name).read_bytes(),(stage,name)
runpy.run_path(str(r.O/'audit432.py'),run_name='__main__')
print('PASS: empty replay counts, inference, prose, and producer comparison')
