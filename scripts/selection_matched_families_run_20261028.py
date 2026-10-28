"""Sequential owned-child controller; <=two compute workers with running null."""
import os
import subprocess
import sys
import time
from selection_matched_families_20261028 import ROOT, OUT, GEN, LAWS, clock, put

def run():
    assert (OUT/'COMPLETE_P2_cycle83_swap1_100.json').exists()
    env=os.environ.copy()
    env.update(UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',
               MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
               TMPDIR=str(GEN/'tmp'),TMP=str(GEN/'tmp'),TEMP=str(GEN/'tmp'),
               XDG_CACHE_HOME=str(GEN/'cache'),PYTHONDONTWRITEBYTECODE='1')
    rows=[]
    for i,law in enumerate(LAWS[1:],1):
        c=clock('stage2 controller before '+law)
        assert c['remaining_s']>1800
        with (GEN/f'P2_{law}.log').open('x') as log:
            child=subprocess.Popen(['node','--v8-pool-size=1','scripts/selection_matched_families_plants_20261028.cjs',str(i)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
            try:
                result=child.wait(timeout=c['remaining_s']-1200)
            except subprocess.TimeoutExpired:
                child.terminate()
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill();child.wait()
                raise
            if result:
                raise RuntimeError(f'{law} exited {result}; see own log')
        rows.append(dict(law=law,returncode=result,checkpoint=clock('stage2 controller after '+law)))
    put(OUT/'CONTROLLER_COMPLETION.json',dict(rows=rows,all_owned_children_awaited=True))

if __name__=='__main__':
    run()
