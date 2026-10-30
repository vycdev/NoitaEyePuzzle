"""Copy native stderr counters before frozen349 Python postprocessing.

This hook returns the original CompletedProcess unchanged. It intercepts only
the exact task-local executable, writes no other path and changes no arguments,
RNG, budget, branch, mass, source score, selection or stopping logic.
"""
import json
import os
from pathlib import Path
import subprocess

TASK_ROOT=Path(__file__).resolve().parent.parent
NATIVE=TASK_ROOT/'generated/search349'
original_run=subprocess.run

def observed_run(*args,**kwargs):
    result=original_run(*args,**kwargs)
    cmd=args[0] if args else kwargs.get('args')
    if isinstance(cmd,(list,tuple)) and len(cmd)==6 and Path(cmd[0])==NATIVE:
        target=Path(cmd[2])
        if target.parent==TASK_ROOT/'generated/solver' and result.returncode==0:
            value=json.loads(result.stderr)
            path=target.with_suffix('.native_stats.json')
            path.write_text(json.dumps(dict(stats=value,native_seed=int(cmd[4]),native_cap=float(cmd[3]),
                captured_stderr=result.stderr,observational_only=True),sort_keys=True,indent=2)+'\n')
    return result

subprocess.run=observed_run
