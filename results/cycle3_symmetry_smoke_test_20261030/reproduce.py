#!/usr/bin/env python3
"""Create a disposable repository-local replay. Never overwrite historical receipts."""
import os, sys, datetime
from pathlib import Path
root=Path(__file__).resolve().parent
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
base=root/'generated'/('reproduction_'+stamp)/'results'
owned=base/root.name;owned.mkdir(parents=True)
for name in ('experiment.py','baseline_274.py','physical_audit.py','DESIGN.md',
             'finalize_pilot.py','verify_completion.py'):
    (owned/name).write_bytes((root/name).read_bytes())
old=base/'cycle3_r1_cnf_second_encoding_20261029';old.mkdir()
(old/'experiment.py').write_bytes((root/'baseline_274.py').read_bytes())
gen=owned/'generated';gen.mkdir()
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(gen),TMP=str(gen),TEMP=str(gen))
print('Disposable replay directory: '+str(owned),flush=True)
code='''import datetime
import experiment as E
E.START=datetime.datetime.now(datetime.timezone.utc)
E.clock('fresh replay start')
E.barrier()
E.route_controls()
E.freeze()
try:
    E.pilot()
except ValueError as exc:
    if str(exc)!='semantic CNF count mismatch':raise
import finalize_pilot
finalize_pilot.main()
E.main()
import verify_completion
verify_completion.main()
'''
os.chdir(owned)
os.execve(sys.executable,[sys.executable,'-c',code],env)
