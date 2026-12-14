"""Recheck the receipts that rely on the shared C++ headers after refactoring."""
import json
from pathlib import Path
import subprocess
import sys
import time

# Read only the listed W750 receipts.
OUT=Path('results/work/W750')
JOBS={'orders':['orders'],'triangle':['matched0','matched1'],'shared_orders':['shared_orders']}


def payload(name):
    value=json.loads((OUT/(name+'.json')).read_text())
    for k in ('cpu','time','mini_cpu','native_cpu','peak_rss'):
        value.pop(k,None)
    if name=='shared_orders':
        value['stats']=value['stats'][:-2]
    return value


if __name__=='__main__':
    for job,names in JOBS.items():
        before=[payload(n) for n in names]
        subprocess.run([sys.executable,'-B',Path(__file__).with_name(job+'.py')],check=True)
        assert before==[payload(n) for n in names]
        print(job,'deterministic fields unchanged',flush=True)
